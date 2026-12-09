"""Verhindert den Start mit unaufgelösten op://-Strings."""
import os
from typing import Dict, List


class SecretResolutionError(RuntimeError):
    """Wird ausgelöst, wenn ein Secret fehlt oder nicht durch op run aufgelöst wurde."""


def get_secret(env_var: str, required: bool = False, dry_run: bool = True) -> str:
    value = os.environ.get(env_var, "").strip()
    if value.startswith("op://"):
        raise SecretResolutionError(
            f"Umgebungsvariable {env_var} enthält noch eine unaufgelöste 1Password-Referenz. "
            "Bitte über 'op run --env-file=.env.1password -- python3 <workflow>/src/workflow.py' starten."
        )
    if not value:
        if required and not dry_run:
            raise SecretResolutionError(f"Pflicht-Secret {env_var} fehlt in der Laufzeitumgebung.")
        return ""
    return value


def verify_required_secrets(env_vars: List[str], dry_run: bool = True) -> Dict[str, str]:
    """Meldet nur Vorhandensein und Länge, niemals den Secret-Wert."""
    status: Dict[str, str] = {}
    for var in env_vars:
        val = get_secret(var, required=not dry_run, dry_run=dry_run)
        if not val:
            status[var] = "UNSET_DRY_RUN"
        else:
            status[var] = f"SET(len={len(val)})"
    return status
