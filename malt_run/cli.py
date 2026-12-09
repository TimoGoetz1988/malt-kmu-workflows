"""Startet einen Workflow über sein JSON-Manifest und steuert Exit-Codes für Monitoring."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]

BUSINESS_STATUSES = frozenset(
    {
        "DRAFT_ONLY",
        "APPROVAL_REQUIRED",
        "QUARANTINE",
        "SAFE_MODE_BLOCKED",
        "IDEMPOTENT_SKIP",
        "HEALTHY_OK",
        "SAFE_MODE_TRIGGERED",
    }
)


def _load_manifest(manifest_arg: Path) -> dict:
    manifest_path = manifest_arg
    if not manifest_path.is_absolute():
        manifest_path = ROOT_DIR / manifest_path
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest nicht gefunden: {manifest_path}")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def _parse_result(stdout: str) -> dict | None:
    text = stdout.strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                return None
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Malt Workflow Runner (Manifest-basiert)")
    parser.add_argument(
        "--manifest",
        type=Path,
        required=True,
        help="Pfad zum Workflow-Manifest, z. B. 01_erechnung_validator_quarantaene.json",
    )
    parser.add_argument("--input", type=Path, required=True, help="Eingabe-JSON")
    parser.add_argument(
        "--config",
        type=Path,
        default=ROOT_DIR / "configs" / "client.example.json",
        help="Mandanten-Konfiguration",
    )
    parser.add_argument(
        "--fail-on-quarantine",
        action="store_true",
        help="Exit 2 bei QUARANTINE oder SAFE_MODE_* (sonst 0 für erwartete Business-Status)",
    )
    args = parser.parse_args()

    manifest = _load_manifest(args.manifest)
    entry = manifest.get("entrypoint")
    if not entry:
        print("Manifest ohne entrypoint", file=sys.stderr)
        raise SystemExit(3)

    entry_path = ROOT_DIR / entry
    if not entry_path.exists():
        print(f"Entrypoint fehlt: {entry_path}", file=sys.stderr)
        raise SystemExit(4)

    input_path = args.input if args.input.is_absolute() else ROOT_DIR / args.input
    config_path = args.config if args.config.is_absolute() else ROOT_DIR / args.config

    cmd = [
        sys.executable,
        str(entry_path),
        "--input",
        str(input_path),
        "--config",
        str(config_path),
    ]
    proc = subprocess.run(cmd, cwd=str(ROOT_DIR), capture_output=True, text=True)
    if proc.stdout:
        print(proc.stdout, end="" if proc.stdout.endswith("\n") else "\n")
    if proc.stderr:
        print(proc.stderr, file=sys.stderr, end="" if proc.stderr.endswith("\n") else "\n")

    if proc.returncode != 0:
        raise SystemExit(proc.returncode)

    parsed = _parse_result(proc.stdout)
    if not parsed:
        raise SystemExit(5)

    status = parsed.get("status")
    if status in BUSINESS_STATUSES:
        if args.fail_on_quarantine and status in {"QUARANTINE", "SAFE_MODE_BLOCKED", "SAFE_MODE_TRIGGERED"}:
            raise SystemExit(2)
        raise SystemExit(0)

    print(f"Unbekannter Status: {status!r}", file=sys.stderr)
    raise SystemExit(6)


if __name__ == "__main__":
    main()