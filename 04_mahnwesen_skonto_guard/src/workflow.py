"""Workflow 04: Mahnwesen- und Skonto-Guard.

Erkennt Skontofristen und erzeugt Mahnvorschläge. Immer DRAFT_ONLY,
DISPUTE_LOCK bei Reklamation, kein automatischer Versand oder SEPA.
"""
import argparse
import json
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.adapters import get_accounting_adapter
from shared.audit_log import AuditLogger
from shared.config_loader import load_client_config, safe_filename, write_artifact
from shared.schema_gate import validate_payload
from shared.security import canonical_sha256, detect_injection

WORKFLOW_ID = "04_mahnwesen_skonto_guard"


def run_workflow(payload: Dict[str, Any], config: Dict[str, Any], schema_path: Path) -> Dict[str, Any]:
    input_hash = canonical_sha256(payload)
    audit = AuditLogger(Path(config["storage"]["audit_log_path"]), config["tenant_id"])

    if config.get("safe_mode"):
        result = {"workflow_id": WORKFLOW_ID, "status": "SAFE_MODE_BLOCKED", "reason": "Mandant befindet sich im SAFE_MODE"}
        audit.append(WORKFLOW_ID, "safe_mode_check", result["status"], input_hash, result)
        return result

    if payload.get("tenant_id") != config["tenant_id"]:
        result = {"workflow_id": WORKFLOW_ID, "status": "QUARANTINE", "reasons": ["TENANT_MISMATCH"]}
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

    eval_date = date.fromisoformat(payload["evaluation_date"])
    min_skonto = Decimal(str(config["thresholds"]["min_skonto_saving_eur"]))
    max_dunning_level = int(config["thresholds"]["max_dunning_level_draft"])
    adapter = get_accounting_adapter(payload["target_system"], config.get("rate_limits", {}))

    decisions: List[Dict[str, Any]] = []
    for item in payload["open_items"]:
        gross = Decimal(str(item["gross_amount"]))
        paid = Decimal(str(item["paid_amount"]))
        open_amount = gross - paid
        due_date = date.fromisoformat(item["due_date"])

        if open_amount <= Decimal("0.00") or item["status_code"] in {"paid", "paidoff", "1000"}:
            decisions.append({"document_number": item["document_number"], "action": "SKIP_SETTLED", "status": "OK"})
            continue

        if item.get("has_open_dispute"):
            decisions.append({
                "document_number": item["document_number"],
                "direction": item["direction"],
                "action": "DISPUTE_LOCK",
                "status": "LOCKED",
                "reason": item.get("dispute_reason", "Offene Reklamation"),
            })
            continue

        if item["direction"] == "PAYABLE" and item.get("skonto_deadline") and item.get("skonto_percent"):
            skonto_dl = date.fromisoformat(item["skonto_deadline"])
            skonto_pct = Decimal(str(item["skonto_percent"]))
            saving = ((open_amount * skonto_pct) / Decimal("100")).quantize(Decimal("0.01"))
            days_left = (skonto_dl - eval_date).days
            if 0 <= days_left <= 3 and saving >= min_skonto:
                decisions.append({
                    "document_number": item["document_number"],
                    "direction": "PAYABLE",
                    "action": "SKONTO_PAYMENT_PROPOSAL",
                    "status": "DRAFT_ONLY",
                    "days_left": days_left,
                    "skonto_saving_eur": format(saving, "f"),
                    "recommended_pay_eur": format(open_amount - saving, "f"),
                })
            else:
                decisions.append({
                    "document_number": item["document_number"],
                    "direction": "PAYABLE",
                    "action": "NO_SKONTO_ACTION",
                    "status": "OK",
                    "days_left": days_left,
                })
        elif item["direction"] == "RECEIVABLE":
            overdue_days = (eval_date - due_date).days
            next_level = int(item.get("current_dunning_level", 0)) + 1
            if overdue_days >= 7 and next_level <= max_dunning_level:
                dunning_draft = adapter.create_draft_dunning(
                    {
                        "document_number": item["document_number"],
                        "counterparty_name": item["counterparty_name"],
                        "open_amount_eur": format(open_amount, "f"),
                        "overdue_days": overdue_days,
                        "proposed_dunning_level": next_level,
                    },
                    dry_run=bool(config.get("dry_run", True)),
                )
                decisions.append({
                    "document_number": item["document_number"],
                    "direction": "RECEIVABLE",
                    "action": "CREATE_DUNNING_DRAFT",
                    "status": "DRAFT_ONLY",
                    "overdue_days": overdue_days,
                    "proposed_dunning_level": next_level,
                    "adapter_result": dunning_draft,
                })
            else:
                decisions.append({
                    "document_number": item["document_number"],
                    "direction": "RECEIVABLE",
                    "action": "HOLD_OR_ESCALATE_MANUALLY",
                    "status": "APPROVAL_REQUIRED" if overdue_days >= 7 else "OK",
                    "overdue_days": overdue_days,
                })

    summary = {
        "workflow_id": WORKFLOW_ID,
        "status": "DRAFT_ONLY",
        "evaluation_date": payload["evaluation_date"],
        "decisions": decisions,
    }
    out_file = write_artifact(
        Path(config["storage"]["draft_outbox_dir"]),
        f"w04_{safe_filename(payload['evaluation_date'])}_{input_hash[:8]}.json",
        summary,
    )
    audit.append(WORKFLOW_ID, "evaluate_dunning_and_skonto", "DRAFT_ONLY", input_hash,
                 {"artifact": str(out_file), "item_count": len(decisions)})
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Workflow 04: Mahnwesen- und Skonto-Guard")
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
