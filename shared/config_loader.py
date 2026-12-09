"""Lädt die Mandanten-Konfiguration mit sicheren Standardwerten."""
import json
import re
from pathlib import Path
from typing import Any, Dict, Optional

DEFAULT_CONFIG: Dict[str, Any] = {
    "tenant_id": "demo_tenant",
    "company_name": "Demo KMU GmbH",
    "country": "DE",
    "currency": "EUR",
    "safe_mode": False,
    "accounting_adapter": "lexware",
    "industry_adapter": "hero",
    "dry_run": True,
    "thresholds": {
        "amount_jump_multiplier": "2.00",
        "max_auto_draft_eur": "15000.00",
        "match_tolerance_percent": "2.00",
        "match_tolerance_abs_eur": "25.00",
        "min_skonto_saving_eur": "15.00",
        "max_dunning_level_draft": 2,
    },
    "rate_limits": {
        "lexware_rps": 2,
        "sevdesk_rps": 5,
        "hero_rps": 5,
    },
    "known_suppliers": {},
    "storage": {
        "audit_log_path": "var/audit/audit_log.jsonl",
        "state_db_path": "var/state/idempotency_store.json",
        "quarantine_dir": "var/quarantine",
        "draft_outbox_dir": "var/drafts",
    },
}


def load_client_config(config_path: Optional[Path] = None) -> Dict[str, Any]:
    """Lädt JSON-Konfiguration und verschmilzt sie eine Ebene tief mit Defaults."""
    merged = json.loads(json.dumps(DEFAULT_CONFIG))
    if config_path and config_path.exists():
        user_cfg = json.loads(config_path.read_text(encoding="utf-8"))
        for key, val in user_cfg.items():
            if isinstance(val, dict) and isinstance(merged.get(key), dict):
                merged[key].update(val)
            else:
                merged[key] = val
    return merged


def safe_filename(value: str) -> str:
    """Bereinigt Belegnummern für Dateinamen (keine Pfadtrenner, keine Sonderzeichen)."""
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", str(value or "")).strip("._")
    return cleaned[:80] or "artifact"


def write_artifact(directory: Path, filename: str, content: Dict[str, Any]) -> Path:
    """Schreibt ein Ergebnisartefakt atomar in das Zielverzeichnis."""
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / filename
    tmp_path = target.with_suffix(target.suffix + ".tmp")
    tmp_path.write_text(json.dumps(content, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp_path.replace(target)
    return target
