"""Workflow 02: Buchhaltungs- und Branchen-Sync.

Normalisiert HERO-, pds-SHK- oder orderbird-Belege und legt sie idempotent
als Entwurf in Lexware Office oder sevdesk ab. Niemals finalize/enshrine.
"""
import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.adapters import IndustryAdapter, get_accounting_adapter
from shared.audit_log import AuditLogger, IdempotencyStore
from shared.config_loader import load_client_config, safe_filename, write_artifact
from shared.schema_gate import validate_payload
from shared.security import canonical_sha256, detect_injection

WORKFLOW_ID = "02_buchhaltung_branchen_sync"
LEXWARE_ALLOWED_TAX_RATES = {"0", "5", "7", "16", "19"}


def run_workflow(payload: Dict[str, Any], config: Dict[str, Any], schema_path: Path) -> Dict[str, Any]:
    input_hash = canonical_sha256(payload)
    audit = AuditLogger(Path(config["storage"]["audit_log_path"]), config["tenant_id"])
    store = IdempotencyStore(Path(config["storage"]["state_db_path"]))

    if config.get("safe_mode"):
        result = {"workflow_id": WORKFLOW_ID, "status": "SAFE_MODE_BLOCKED", "reason": "Mandant befindet sich im SAFE_MODE"}
        audit.append(WORKFLOW_ID, "safe_mode_check", result["status"], input_hash, result)
        return result

    if payload.get("tenant_id") != config["tenant_id"]:
        result = {"workflow_id": WORKFLOW_ID, "status": "QUARANTINE", "reasons": ["CROSS_TENANT_VIOLATION"]}
        audit.append(WORKFLOW_ID, "tenant_check", "QUARANTINE", input_hash, result)
        return result

    schema_res = validate_payload(payload, schema_path)
    if not schema_res["valid"]:
        result = {"workflow_id": WORKFLOW_ID, "status": "QUARANTINE", "reasons": ["SCHEMA_INVALID"], "errors": schema_res["errors"]}
        audit.append(WORKFLOW_ID, "schema_gate", "QUARANTINE", input_hash, result)
        return result

    injections = detect_injection(payload)
    if injections:
        result = {"workflow_id": WORKFLOW_ID, "status": "QUARANTINE", "reasons": ["PAYLOAD_INJECTION_DETECTED"], "findings": injections}
        audit.append(WORKFLOW_ID, "injection_guard", "QUARANTINE", input_hash, result)
        return result

    if payload["currency"] != "EUR":
        result = {"workflow_id": WORKFLOW_ID, "status": "QUARANTINE", "reasons": ["UNSUPPORTED_CURRENCY_FOR_DACH_ADAPTER"]}
        audit.append(WORKFLOW_ID, "currency_check", "QUARANTINE", input_hash, result)
        return result

    bad_rates: List[str] = []
    for item in payload["line_items"]:
        rate = str(item["tax_rate"])
        if payload["target_system"] == "lexware" and rate not in LEXWARE_ALLOWED_TAX_RATES:
            bad_rates.append(rate)
        if Decimal(str(item["net_amount"])) + Decimal(str(item["tax_amount"])) != Decimal(str(item["gross_amount"])):
            result = {"workflow_id": WORKFLOW_ID, "status": "QUARANTINE", "reasons": ["LINE_TAX_ARITHMETIC_ERROR"]}
            audit.append(WORKFLOW_ID, "tax_arithmetic", "QUARANTINE", input_hash, result)
            return result

    if bad_rates:
        result = {"workflow_id": WORKFLOW_ID, "status": "QUARANTINE", "reasons": [f"INVALID_LEXWARE_TAX_RATES:{bad_rates}"]}
        audit.append(WORKFLOW_ID, "tax_rate_guard", "QUARANTINE", input_hash, result)
        return result

    if payload.get("finalize_requested") and not payload.get("approval_token"):
        result = {
            "workflow_id": WORKFLOW_ID,
            "status": "APPROVAL_REQUIRED",
            "reason": "FINALIZE_BLOCKED_WITHOUT_APPROVAL_TOKEN",
            "document_number": payload["document_number"],
        }
        audit.append(WORKFLOW_ID, "finalize_guard", "APPROVAL_REQUIRED", input_hash, result)
        return result

    industry = IndustryAdapter(payload["source_system"])
    canonical_doc = industry.normalize_record(payload)
    idem_key = f"w02:{payload['source_system']}:{payload['external_id']}:{payload['target_system']}"
    canonical_doc["idempotency_key"] = canonical_sha256(canonical_doc)

    existing = store.get(config["tenant_id"], idem_key)
    if existing and existing.get("canonical_hash") == canonical_doc["idempotency_key"]:
        result = {
            "workflow_id": WORKFLOW_ID,
            "status": "IDEMPOTENT_SKIP",
            "reason": "ALREADY_SYNCED_UNCHANGED",
            "existing_record": existing,
        }
        audit.append(WORKFLOW_ID, "idempotent_upsert", "IDEMPOTENT_SKIP", input_hash, result)
        return result

    accounting = get_accounting_adapter(payload["target_system"], config.get("rate_limits", {}))
    sync_response = accounting.create_draft_voucher(canonical_doc, dry_run=bool(config.get("dry_run", True)))

    artifact = {
        "workflow_id": WORKFLOW_ID,
        "status": "DRAFT_ONLY",
        "tenant_id": config["tenant_id"],
        "source_system": payload["source_system"],
        "target_system": payload["target_system"],
        "canonical_hash": canonical_doc["idempotency_key"],
        "sync_response": sync_response,
    }
    out_file = write_artifact(
        Path(config["storage"]["draft_outbox_dir"]),
        f"w02_{safe_filename(payload['document_number'])}_{input_hash[:8]}.json",
        artifact,
    )
    store.put(config["tenant_id"], idem_key,
              {"canonical_hash": canonical_doc["idempotency_key"], "artifact": str(out_file), "status": "DRAFT_ONLY"})
    audit.append(WORKFLOW_ID, "sync_draft_upsert", "DRAFT_ONLY", input_hash,
                 {"artifact": str(out_file), "target": payload["target_system"]})
    return artifact


def main() -> None:
    parser = argparse.ArgumentParser(description="Workflow 02: Buchhaltungs- und Branchen-Sync")
    parser.add_argument("--input", type=Path,
                        default=Path(__file__).resolve().parents[1] / "fixtures" / "sample_input.json")
    parser.add_argument("--config", type=Path, default=ROOT_DIR / "configs" / "client.example.json")
    args = parser.parse_args()

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    config = load_client_config(args.config)
    schema_path = Path(__file__).resolve().parents[1] / "schemas" / "input_schema.json"
    result = run_workflow(payload, config, schema_path)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
