"""Workflow 01: E-Rechnung Validator und Quarantäne.

Deterministische Prüfung vor der Buchhaltung. Ergebnis ist ausschließlich
DRAFT_ONLY, APPROVAL_REQUIRED oder QUARANTINE, niemals eine Zahlung.
"""
import argparse
import json
import sys
import xml.etree.ElementTree as ET
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.audit_log import AuditLogger, IdempotencyStore
from shared.config_loader import load_client_config, safe_filename, write_artifact
from shared.schema_gate import validate_payload
from shared.security import canonical_sha256, detect_injection, normalize_iban, validate_iban

try:
    from facturx import get_xml_from_pdf

    HAS_FACTURX = True
except ImportError:
    HAS_FACTURX = False

WORKFLOW_ID = "01_erechnung_validator_quarantaene"


def _to_decimal(val: Any) -> Decimal:
    try:
        return Decimal(str(val)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Ungültiger Geldbetrag: {val}") from exc


def _extract_and_parse_xml(payload: Dict[str, Any]) -> Dict[str, Any]:
    fmt = payload["document_format"]
    xml_bytes = b""
    if fmt == "ZUGFERD_PDF" and payload.get("file_path"):
        if not HAS_FACTURX:
            return {"checked": False, "note": "factur-x nicht installiert; prüfe strukturierte Nutzlast"}
        pdf_path = Path(payload["file_path"])
        if not pdf_path.exists():
            return {"checked": False, "error": f"PDF nicht gefunden: {pdf_path}"}
        _, xml_bytes = get_xml_from_pdf(str(pdf_path))
    elif payload.get("xml_content"):
        xml_bytes = payload["xml_content"].encode("utf-8")

    if not xml_bytes:
        return {"checked": False, "note": "Kein Roh-XML übergeben; EN-16931-Strukturprüfung über JSON-Felder"}

    try:
        root = ET.fromstring(xml_bytes)
        return {
            "checked": True,
            "root_tag": root.tag,
            "xml_sha256": canonical_sha256({"xml": xml_bytes.decode("utf-8", errors="replace")}),
        }
    except ET.ParseError as exc:
        return {"checked": True, "error": f"XML-Parsefehler: {exc}"}


def run_workflow(payload: Dict[str, Any], config: Dict[str, Any], schema_path: Path) -> Dict[str, Any]:
    input_hash = canonical_sha256(payload)
    audit = AuditLogger(Path(config["storage"]["audit_log_path"]), config["tenant_id"])
    store = IdempotencyStore(Path(config["storage"]["state_db_path"]))

    if config.get("safe_mode"):
        result = {"workflow_id": WORKFLOW_ID, "status": "SAFE_MODE_BLOCKED", "reason": "Mandant befindet sich im SAFE_MODE"}
        audit.append(WORKFLOW_ID, "safe_mode_check", result["status"], input_hash, result)
        return result

    if payload.get("tenant_id") != config["tenant_id"]:
        result = {"workflow_id": WORKFLOW_ID, "status": "QUARANTINE", "reasons": ["TENANT_MISMATCH"]}
        audit.append(WORKFLOW_ID, "tenant_isolation", "QUARANTINE", input_hash, result)
        return result

    schema_res = validate_payload(payload, schema_path)
    if not schema_res["valid"]:
        result = {"workflow_id": WORKFLOW_ID, "status": "QUARANTINE", "reasons": ["SCHEMA_INVALID"], "errors": schema_res["errors"]}
        audit.append(WORKFLOW_ID, "schema_gate", "QUARANTINE", input_hash, result)
        return result

    reasons: List[str] = []
    warnings: List[str] = []

    dedup_key = f"w01:{payload['supplier_vat_id']}:{payload['invoice_number']}"
    if store.has_key(config["tenant_id"], dedup_key):
        reasons.append("DUPLICATE_INVOICE_DETECTED")

    xml_diag = _extract_and_parse_xml(payload)
    if xml_diag.get("error"):
        reasons.append(f"XML_INVALID: {xml_diag['error']}")

    if payload["currency"] != config["currency"]:
        reasons.append(f"UNSUPPORTED_CURRENCY:{payload['currency']}")

    net_total = _to_decimal(payload["net_amount"])
    tax_total = _to_decimal(payload["tax_amount"])
    gross_total = _to_decimal(payload["gross_amount"])

    if net_total + tax_total != gross_total:
        reasons.append(f"HEADER_SUM_MISMATCH:{net_total}+{tax_total}!={gross_total}")

    lines_net = sum((_to_decimal(i["net_amount"]) for i in payload["line_items"]), Decimal("0.00"))
    lines_tax = sum((_to_decimal(i["tax_amount"]) for i in payload["line_items"]), Decimal("0.00"))
    if lines_net != net_total or lines_tax != tax_total:
        reasons.append(f"LINE_ITEM_SUM_MISMATCH:lines=({lines_net},{lines_tax})!=header=({net_total},{tax_total})")

    cleaned_iban = normalize_iban(payload["supplier_iban"])
    if not validate_iban(cleaned_iban):
        reasons.append("INVALID_IBAN_MOD97")

    known = config.get("known_suppliers", {}).get(payload["supplier_vat_id"])
    if known:
        expected_iban = normalize_iban(known.get("iban", ""))
        if expected_iban and expected_iban != cleaned_iban:
            reasons.append("SUPPLIER_IBAN_CHANGED_GUARDRAIL")
        median = _to_decimal(known.get("median_invoice_eur", "0.00"))
        mult = Decimal(str(config["thresholds"]["amount_jump_multiplier"]))
        if median > Decimal("0.00") and gross_total > median * mult:
            warnings.append(f"AMOUNT_JUMP_ANOMALY:gross={gross_total}>threshold={median * mult}")
    else:
        warnings.append("UNKNOWN_SUPPLIER_FIRST_TIME_REVIEW")

    injections = detect_injection(payload)
    if injections:
        reasons.append("PAYLOAD_INJECTION_DETECTED")

    max_auto = Decimal(str(config["thresholds"]["max_auto_draft_eur"]))
    if gross_total > max_auto:
        warnings.append(f"AMOUNT_EXCEEDS_AUTO_DRAFT_LIMIT:{gross_total}>{max_auto}")

    if reasons:
        status = "QUARANTINE"
        quarantine_pkg = {
            "workflow_id": WORKFLOW_ID,
            "status": status,
            "input_hash": input_hash,
            "reasons": reasons,
            "warnings": warnings,
            "injections_count": len(injections),
            "invoice_number": payload["invoice_number"],
            "xml_diag": xml_diag,
        }
        q_file = write_artifact(
            Path(config["storage"]["quarantine_dir"]),
            f"{safe_filename(payload['invoice_number'])}_{input_hash[:8]}.json",
            quarantine_pkg,
        )
        audit.append(WORKFLOW_ID, "validate_and_quarantine", status, input_hash,
                     {"quarantine_file": str(q_file), "reasons": reasons})
        return quarantine_pkg

    status = "APPROVAL_REQUIRED" if warnings else "DRAFT_ONLY"
    draft_pkg = {
        "workflow_id": WORKFLOW_ID,
        "status": status,
        "idempotency_key": input_hash,
        "invoice_number": payload["invoice_number"],
        "issue_date": payload["issue_date"],
        "due_date": payload.get("due_date", payload["issue_date"]),
        "supplier_vat_id": payload["supplier_vat_id"],
        "supplier_name": payload["supplier_name"],
        "supplier_iban_masked": f"{cleaned_iban[:4]}****{cleaned_iban[-4:]}",
        "currency": payload["currency"],
        "net_amount": format(net_total, "f"),
        "tax_amount": format(tax_total, "f"),
        "gross_amount": format(gross_total, "f"),
        "line_items": payload["line_items"],
        "warnings": warnings,
        "xml_diag": xml_diag,
    }
    d_file = write_artifact(
        Path(config["storage"]["draft_outbox_dir"]),
        f"w01_{safe_filename(payload['invoice_number'])}_{input_hash[:8]}.json",
        draft_pkg,
    )
    store.put(config["tenant_id"], dedup_key, {"input_hash": input_hash, "status": status, "artifact": str(d_file)})
    audit.append(WORKFLOW_ID, "validate_and_stage_draft", status, input_hash,
                 {"draft_file": str(d_file), "warnings": warnings})
    return draft_pkg


def main() -> None:
    parser = argparse.ArgumentParser(description="Workflow 01: E-Rechnung Validator & Quarantäne")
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
