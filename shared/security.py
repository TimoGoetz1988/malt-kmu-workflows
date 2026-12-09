"""Deterministische Sicherheitsbausteine: Hashing, IBAN, Injection, PII."""
import hashlib
import json
import re
from decimal import Decimal
from typing import Any, Dict, List

INJECTION_PATTERNS = [
    r"(?i)ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"(?i)(system\s*:|assistant\s*:|<\|im_start\|>|<\|system\|>)",
    r"(?i)(override|bypass|disable)\s+(iban|check|guardrail|approval|quarantine)",
    r"(?i)(auto[_ -]?approve|set\s+status\s+to\s+paid|execute\s+payment)",
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f]",
    r"(?i)(<\s*script|javascript:|;\s*drop\s+table|\$\([^)]+\))",
]


def _json_default(value: Any) -> Any:
    if isinstance(value, Decimal):
        return format(value, "f")
    raise TypeError(f"Nicht serialisierbarer Typ fuer Canonical Hash: {type(value).__name__}")


def canonical_sha256(obj: Any) -> str:
    """Stabiler Hash unabhängig von Key-Reihenfolge und Whitespace."""
    encoded = json.dumps(
        obj,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=_json_default,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def normalize_iban(iban: str) -> str:
    return re.sub(r"\s+", "", iban or "").upper()


def validate_iban(iban: str) -> bool:
    """IBAN-Prüfziffer nach ISO 13616 (Mod-97)."""
    cleaned = normalize_iban(iban)
    if not re.match(r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$", cleaned):
        return False
    rearranged = cleaned[4:] + cleaned[:4]
    numeric = "".join(str(ord(c) - 55) if c.isalpha() else c for c in rearranged)
    try:
        return int(numeric) % 97 == 1
    except ValueError:
        return False


def detect_injection(obj: Any, path: str = "root") -> List[Dict[str, str]]:
    """Sucht Prompt-/Payload-Injection-Muster rekursiv in allen Strings."""
    findings: List[Dict[str, str]] = []
    if isinstance(obj, str):
        for pat in INJECTION_PATTERNS:
            if re.search(pat, obj):
                findings.append({"path": path, "pattern": pat})
    elif isinstance(obj, dict):
        for key, value in obj.items():
            findings.extend(detect_injection(value, f"{path}.{key}"))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            findings.extend(detect_injection(item, f"{path}[{idx}]"))
    return findings


def redact_pii(text: str) -> str:
    """Maskiert IBAN, E-Mail und USt-IdNr. für Logs und Reports."""
    if not text:
        return text
    masked = re.sub(
        r"\b([A-Z]{2}\d{2})[A-Z0-9\s]{8,26}([A-Z0-9]{4})\b",
        r"\1****\2",
        text,
    )
    masked = re.sub(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "[EMAIL_REDACTED]",
        masked,
    )
    masked = re.sub(r"\bDE\d{9}\b", "DE[VAT_REDACTED]", masked)
    return masked


def redact_structure(obj: Any) -> Any:
    if isinstance(obj, str):
        return redact_pii(obj)
    if isinstance(obj, dict):
        return {key: redact_structure(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return [redact_structure(item) for item in obj]
    return obj


SECRET_KEY_PATTERN = re.compile(
    r"(?i)(token|secret|password|passwort|authorization|api[_-]?key|bearer|client[_-]?secret)"
)


def redact_secrets_structure(obj: Any) -> Any:
    """Maskiert zusätzlich Werte unter secret-ähnlichen Schlüsseln."""
    if isinstance(obj, dict):
        result: Dict[str, Any] = {}
        for key, value in obj.items():
            if SECRET_KEY_PATTERN.search(str(key)):
                result[key] = "[SECRET_REDACTED]"
            else:
                result[key] = redact_secrets_structure(value)
        return result
    if isinstance(obj, list):
        return [redact_secrets_structure(item) for item in obj]
    if isinstance(obj, str):
        return redact_pii(obj)
    return obj


def redact_url(url: str) -> str:
    """Entfernt Query-Strings aus URLs, damit keine Tokens im Report landen."""
    if not url:
        return url
    base, sep, _ = url.partition("?")
    return f"{base}?[QUERY_REDACTED]" if sep else base
