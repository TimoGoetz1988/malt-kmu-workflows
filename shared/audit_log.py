"""Verkettetes JSONL-Audit-Protokoll plus atomarer Idempotenzspeicher."""
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from shared.security import canonical_sha256, redact_structure


class AuditLogger:
    def __init__(self, log_path: Path, tenant_id: str) -> None:
        self.log_path = log_path
        self.tenant_id = tenant_id
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def _last_hash(self) -> str:
        if not self.log_path.exists():
            return "GENESIS"
        last_line = ""
        with self.log_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                stripped = line.strip()
                if stripped:
                    last_line = stripped
        if not last_line:
            return "GENESIS"
        record = json.loads(last_line)
        return str(record.get("entry_hash", "GENESIS"))

    def append(
        self,
        workflow_id: str,
        action: str,
        status: str,
        input_hash: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        prev_hash = self._last_hash()
        core_entry = {
            "event_id": str(uuid.uuid4()),
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "tenant_id": self.tenant_id,
            "workflow_id": workflow_id,
            "action": action,
            "status": status,
            "input_hash": input_hash,
            "prev_hash": prev_hash,
            "details": redact_structure(details or {}),
        }
        entry_hash = canonical_sha256(core_entry)
        full_entry = dict(core_entry)
        full_entry["entry_hash"] = entry_hash
        with self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(full_entry, ensure_ascii=False) + "\n")
        return full_entry


def verify_audit_chain(log_path: Path) -> Dict[str, Any]:
    if not log_path.exists():
        return {"valid": True, "entries": 0, "broken_at_line": None, "reason": "NO_LOG_YET"}
    expected_prev = "GENESIS"
    count = 0
    with log_path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, start=1):
            stripped = raw.strip()
            if not stripped:
                continue
            count += 1
            try:
                entry = json.loads(stripped)
            except json.JSONDecodeError:
                return {"valid": False, "entries": count, "broken_at_line": line_no, "reason": "INVALID_JSON"}
            if entry.get("prev_hash") != expected_prev:
                return {"valid": False, "entries": count, "broken_at_line": line_no, "reason": "PREV_HASH_MISMATCH"}
            recorded_hash = entry.get("entry_hash")
            core = {key: value for key, value in entry.items() if key != "entry_hash"}
            recalculated = canonical_sha256(core)
            if recorded_hash != recalculated:
                return {"valid": False, "entries": count, "broken_at_line": line_no, "reason": "ENTRY_HASH_TAMPERED"}
            expected_prev = str(recorded_hash)
    return {"valid": True, "entries": count, "broken_at_line": None, "reason": "CHAIN_INTACT"}


class IdempotencyStore:
    def __init__(self, store_path: Path) -> None:
        self.store_path = store_path
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.store_path.exists():
            self.store_path.write_text("{}", encoding="utf-8")

    def load(self) -> Dict[str, Any]:
        return json.loads(self.store_path.read_text(encoding="utf-8"))

    def has_key(self, tenant_id: str, key: str) -> bool:
        return f"{tenant_id}:{key}" in self.load()

    def get(self, tenant_id: str, key: str) -> Optional[Dict[str, Any]]:
        return self.load().get(f"{tenant_id}:{key}")

    def put(self, tenant_id: str, key: str, record: Dict[str, Any]) -> None:
        data = self.load()
        data[f"{tenant_id}:{key}"] = record
        tmp_path = self.store_path.with_suffix(".tmp")
        tmp_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp_path.replace(self.store_path)
