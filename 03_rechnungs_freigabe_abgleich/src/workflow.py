"""Workflow 03: Rechnungs-Freigabe und 3-Wege-Abgleich.

Vergleicht Eingangsrechnung, Bestellung und Lieferschein deterministisch.
Erzeugt ein Freigabepaket, niemals eine automatische Zahlung.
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

from shared.audit_log import AuditLogger
from shared.config_loader import load_client_config, safe_filename, write_artifact
from shared.schema_gate import validate_payload
from shared.security import canonical_sha256, detect_injection

WORKFLOW_ID = "03_rechnungs_freigabe_abgleich"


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

    inv = payload["invoice"]
    po = payload["purchase_order"]
    dn = payload["delivery_note"]

    anomalies: List[str] = []
    hard_blocks: List[str] = []

    if inv["supplier_vat_id"] != po["supplier_vat_id"]:
        hard_blocks.append("SUPPLIER_VAT_MISMATCH_BETWEEN_INVOICE_AND_PO")

    inv_date = date.fromisoformat(inv["issue_date"])
    deliv_date = date.fromisoformat(dn["delivery_date"])
    if inv_date < deliv_date:
        anomalies.append(f"INVOICE_DATE_BEFORE_DELIVERY:{inv_date}<{deliv_date}")

    po_lines = {line["sku"]: line for line in po["lines"]}
    dn_lines = {line["sku"]: line for line in dn["lines"]}

    for line in inv["lines"]:
        sku = line["sku"]
        inv_qty = Decimal(str(line["quantity"]))
        inv_unit = Decimal(str(line["unit_price_net"]))
        inv_net = Decimal(str(line["net_amount"]))
        if inv_qty * inv_unit != inv_net:
            hard_blocks.append(f"LINE_MATH_ERROR:{sku}")
        if sku not in po_lines:
            hard_blocks.append(f"UNORDERED_SKU:{sku}")
            continue
        if sku not in dn_lines:
            hard_blocks.append(f"UNDELIVERED_SKU:{sku}")
            continue
        po_qty = Decimal(str(po_lines[sku]["quantity"]))
        deliv_qty = Decimal(str(dn_lines[sku]["delivered_quantity"]))
        if inv_qty > deliv_qty or inv_qty > po_qty:
            hard_blocks.append(f"QUANTITY_EXCEEDS_DELIVERY_OR_PO:{sku}")
        po_unit = Decimal(str(po_lines[sku]["unit_price_net"]))
        if inv_unit > po_unit:
            diff_pct = ((inv_unit - po_unit) / po_unit) * Decimal("100")
            anomalies.append(f"UNIT_PRICE_INCREASE:{sku}:+{diff_pct.quantize(Decimal('0.01'))}%")

    inv_net_total = Decimal(str(inv["net_amount"]))
    po_net_total = Decimal(str(po["net_amount"]))
    delta_eur = inv_net_total - po_net_total
    if delta_eur < Decimal("0.00"):
        anomalies.append(f"INVOICE_BELOW_PO_NET:{delta_eur}")

    tol_pct = Decimal(str(config["thresholds"]["match_tolerance_percent"]))
    tol_abs = Decimal(str(config["thresholds"]["match_tolerance_abs_eur"]))
    allowed_delta = min((po_net_total * tol_pct) / Decimal("100"), tol_abs)

    within_tolerance = Decimal("0.00") <= delta_eur <= allowed_delta

    if hard_blocks:
        status = "QUARANTINE"
    elif anomalies or not within_tolerance:
        status = "APPROVAL_REQUIRED"
    else:
        status = "DRAFT_ONLY"

    package = {
        "workflow_id": WORKFLOW_ID,
        "status": status,
        "input_hash": input_hash,
        "invoice_number": inv["invoice_number"],
        "po_number": po["po_number"],
        "delivery_note_number": dn["delivery_note_number"],
        "po_net_eur": format(po_net_total, "f"),
        "invoice_net_eur": format(inv_net_total, "f"),
        "delta_net_eur": format(delta_eur, "f"),
        "allowed_tolerance_eur": format(allowed_delta.quantize(Decimal("0.01")), "f"),
        "within_tolerance": within_tolerance,
        "hard_blocks": hard_blocks,
        "anomalies": anomalies,
        "recommended_action": "MENSCHLICHE_FREIGABE_ERFORDERLICH" if status != "QUARANTINE" else "INVOICE_SPERREN_UND_KLAREN",
    }

    target_dir = Path(config["storage"]["quarantine_dir"]) if status == "QUARANTINE" else Path(config["storage"]["draft_outbox_dir"])
    out_file = write_artifact(
        target_dir,
        f"w03_{safe_filename(inv['invoice_number'])}_{input_hash[:8]}.json",
        package,
    )
    audit.append(WORKFLOW_ID, "three_way_match", status, input_hash,
                 {"artifact": str(out_file), "delta_net_eur": package["delta_net_eur"]})
    return package


def main() -> None:
    parser = argparse.ArgumentParser(description="Workflow 03: Rechnungsfreigabe- und 3-Wege-Abgleich")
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
