"""Zielsystem-Adapter. Produktivaufrufe nur bei dry_run=False und nach Bruno-Abnahme.

Unverifizierte Feldnamen sind bewusst mit [ZU_PRÜFEN_IN_BRUNO_SANDBOX] markiert.
"""
import json
import time
import urllib.error
import urllib.request
from typing import Any, Dict

from shared.secret_loader import get_secret


class RateLimiter:
    def __init__(self, max_per_second: int) -> None:
        self.min_interval = 1.0 / max(1, max_per_second)
        self.last_call = 0.0

    def wait(self) -> None:
        now = time.monotonic()
        elapsed = now - self.last_call
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_call = time.monotonic()


class AccountingAdapterBase:
    name = "base"

    def create_draft_voucher(self, canonical_doc: Dict[str, Any], dry_run: bool = True) -> Dict[str, Any]:
        raise NotImplementedError

    def create_draft_dunning(self, dunning_payload: Dict[str, Any], dry_run: bool = True) -> Dict[str, Any]:
        raise NotImplementedError


class LexwareAdapter(AccountingAdapterBase):
    name = "lexware"
    base_url = "https://api.lexware.io/v1"

    def __init__(self, rps: int = 2) -> None:
        self.limiter = RateLimiter(rps)

    def create_draft_voucher(self, canonical_doc: Dict[str, Any], dry_run: bool = True) -> Dict[str, Any]:
        # Lexware akzeptiert EUR sowie Steuersätze 0, 5, 7, 16, 19 und gruppiert voucherItems.
        grouped_items: Dict[str, Dict[str, Any]] = {}
        for item in canonical_doc.get("line_items", []):
            tax_rate = str(item.get("tax_rate", "19"))
            cat = str(item.get("category_id", "[ZU_PRÜFEN_IN_BRUNO_SANDBOX:categoryId]"))
            key = f"{cat}:{tax_rate}"
            if key not in grouped_items:
                grouped_items[key] = {
                    "amount": 0.0,
                    "taxAmount": 0.0,
                    "taxRatePercent": float(tax_rate),
                    "categoryId": cat,
                }
            grouped_items[key]["amount"] = round(grouped_items[key]["amount"] + float(item["net_amount"]), 2)
            grouped_items[key]["taxAmount"] = round(grouped_items[key]["taxAmount"] + float(item["tax_amount"]), 2)

        payload_template = {
            "_schema_verification": "[PLACEHOLDER_SCHEMA: Voucher-Property-Namen gegen Bruno Collection lexoffice verifizieren]",
            "type": "[ZU_PRÜFEN_IN_BRUNO_SANDBOX:voucher_type]",
            "voucherStatus": "open",
            "voucherNumber": canonical_doc["invoice_number"],
            "voucherDate": canonical_doc["issue_date"],
            "dueDate": canonical_doc.get("due_date"),
            "totalGrossAmount": float(canonical_doc["gross_amount"]),
            "totalTaxAmount": float(canonical_doc["tax_amount"]),
            "taxType": "[ZU_PRÜFEN_IN_BRUNO_SANDBOX:net_vs_gross]",
            "voucherItems": list(grouped_items.values()),
            "remark": f"DRAFT_ONLY via Malt Stack | Hash: {canonical_doc['idempotency_key'][:12]}",
        }
        if dry_run:
            return {
                "adapter": self.name,
                "mode": "DRY_RUN_DRAFT",
                "endpoint": f"{self.base_url}/vouchers",
                "method": "POST",
                "status": "DRAFT_ONLY",
                "payload": payload_template,
            }
        token = get_secret("LEXWARE_API_TOKEN", required=True, dry_run=False)
        self.limiter.wait()
        req = urllib.request.Request(
            url=f"{self.base_url}/vouchers",
            data=json.dumps(payload_template).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return {"adapter": self.name, "status": "DRAFT_ONLY", "http_status": resp.status,
                        "response": json.loads(resp.read().decode("utf-8"))}
        except urllib.error.HTTPError as exc:
            return {"adapter": self.name, "status": "API_ERROR", "http_status": exc.code, "error": exc.reason}

    def create_draft_dunning(self, dunning_payload: Dict[str, Any], dry_run: bool = True) -> Dict[str, Any]:
        if dry_run:
            return {
                "adapter": self.name,
                "mode": "DRY_RUN_DRAFT",
                "endpoint": f"{self.base_url}/dunnings",
                "method": "POST",
                "status": "DRAFT_ONLY",
                "schema_note": "[ZU_PRÜFEN_IN_BRUNO_SANDBOX: precedingSalesVoucherId & Dunning-Payload]",
                "payload": dunning_payload,
            }
        return {
            "adapter": self.name,
            "mode": "SANDBOX_GUARDED",
            "endpoint": f"{self.base_url}/dunnings",
            "status": "APPROVAL_REQUIRED",
            "note": "[ZU_PRÜFEN_IN_BRUNO_SANDBOX] Finaler Dunning-Post erst nach manuellem Freigabe-Token",
            "payload": dunning_payload,
        }


class SevdeskAdapter(AccountingAdapterBase):
    name = "sevdesk"
    base_url = "https://my.sevdesk.de/api/v1"

    def create_draft_voucher(self, canonical_doc: Dict[str, Any], dry_run: bool = True) -> Dict[str, Any]:
        # sevdesk Status 50 = Draft. Niemals 100/1000 oder /enshrine ohne Freigabe.
        payload_template = {
            "_schema_verification": "[PLACEHOLDER_SCHEMA: Voucher-/VoucherPos-Felder und taxRule-ID verifizieren]",
            "endpoint_candidate": "[ZU_PRÜFEN_IN_BRUNO_SANDBOX:/Voucher]",
            "voucher": {
                "objectName": "Voucher",
                "voucherDate": canonical_doc["issue_date"],
                "supplierName": canonical_doc["supplier_name"],
                "description": canonical_doc["invoice_number"],
                "status": 50,
                "taxRule": {"id": "[ZU_PRÜFEN_IN_BRUNO_SANDBOX:taxRuleId]", "objectName": "TaxRule"},
            },
            "positions": [
                {
                    "sumNet": float(item["net_amount"]),
                    "sumGross": float(item["gross_amount"]),
                    "taxRate": float(item["tax_rate"]),
                    "accountingType": {"id": "[ZU_PRÜFEN_IN_BRUNO_SANDBOX:accountingTypeId]",
                                       "objectName": "AccountingType"},
                    "comment": item.get("description", ""),
                }
                for item in canonical_doc.get("line_items", [])
            ],
        }
        if dry_run:
            return {
                "adapter": self.name,
                "mode": "DRY_RUN_DRAFT",
                "endpoint": f"{self.base_url}/Voucher",
                "method": "POST",
                "status": "DRAFT_ONLY",
                "payload": payload_template,
            }
        token = get_secret("SEVDESK_API_TOKEN", required=True, dry_run=False)
        req = urllib.request.Request(
            url=f"{self.base_url}/Voucher",
            data=json.dumps(payload_template["voucher"]).encode("utf-8"),
            headers={"Authorization": token, "Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return {"adapter": self.name, "status": "DRAFT_ONLY", "http_status": resp.status,
                        "response": json.loads(resp.read().decode("utf-8"))}
        except urllib.error.HTTPError as exc:
            return {"adapter": self.name, "status": "API_ERROR", "http_status": exc.code, "error": exc.reason}

    def create_draft_dunning(self, dunning_payload: Dict[str, Any], dry_run: bool = True) -> Dict[str, Any]:
        return {
            "adapter": self.name,
            "mode": "DRY_RUN_DRAFT" if dry_run else "APPROVAL_REQUIRED",
            "endpoint": f"{self.base_url}/Invoice",
            "status": "DRAFT_ONLY",
            "note": "[ZU_PRÜFEN_IN_BRUNO_SANDBOX] sevdesk Mahnlauf nur nach manueller Freigabe",
            "payload": dunning_payload,
        }


class IndustryAdapter:
    def __init__(self, adapter_name: str) -> None:
        self.adapter_name = adapter_name

    def normalize_record(self, raw_record: Dict[str, Any]) -> Dict[str, Any]:
        base = {
            "source_system": self.adapter_name,
            "external_id": str(raw_record["external_id"]),
            "project_nr": raw_record.get("project_nr", ""),
            "invoice_number": raw_record["document_number"],
            "issue_date": raw_record["issue_date"],
            "due_date": raw_record.get("due_date", raw_record["issue_date"]),
            "supplier_name": raw_record["party_name"],
            "currency": raw_record.get("currency", "EUR"),
            "net_amount": raw_record["net_amount"],
            "tax_amount": raw_record["tax_amount"],
            "gross_amount": raw_record["gross_amount"],
            "line_items": raw_record.get("line_items", []),
        }
        if self.adapter_name == "hero":
            return {"endpoint": "https://login.hero-software.de/api/external/v7/graphql",
                    "document_type": raw_record.get("document_type", "customer_documents"), **base}
        if self.adapter_name == "pds_shk":
            return {"endpoint": "[ZU_PRÜFEN_IN_BRUNO_SANDBOX:pds_rest_api_url]",
                    "document_type": "[PLACEHOLDER_SCHEMA:pds_beleg_typ]", **base}
        if self.adapter_name == "orderbird":
            return {"endpoint": "[ZU_PRÜFEN_IN_BRUNO_SANDBOX:orderbird_partner_api_url]",
                    "document_type": "[PLACEHOLDER_SCHEMA:tse_tagesabschluss_z_bon]",
                    "project_nr": raw_record.get("pos_register_id", "KASSE_01"), **base}
        raise ValueError(f"Unbekannter Branchen-Adapter: {self.adapter_name}")


def get_accounting_adapter(name: str, rate_limits: Dict[str, Any]) -> AccountingAdapterBase:
    if name == "lexware":
        return LexwareAdapter(rps=int(rate_limits.get("lexware_rps", 2)))
    if name == "sevdesk":
        return SevdeskAdapter()
    raise ValueError(f"Nicht unterstützter Buchhaltungs-Adapter: {name}")
