#!/usr/bin/env python3
"""Lokaler End-to-End-Test aller fünf Workflow-Pakete.

Startet jeden Workflow als eigenständigen CLI-Prozess gegen Fixtures und
schreibt das Ergebnis nach tests/RESULTS.md. Es werden keine Live-APIs
aufgerufen; alle Zielsysteme laufen im Dry-Run.
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.audit_log import verify_audit_chain
from shared.secret_loader import SecretResolutionError, get_secret
from shared.security import redact_secrets_structure

TEST_CONFIG = ROOT / "tests" / "config.test.json"
SAFE_CONFIG = ROOT / "tests" / "config.safe_mode.json"
VAR = ROOT / "var" / "test_run"
VAR_SAFE = ROOT / "var" / "test_run_safe"

WF01 = "01_erechnung_validator_quarantaene"
WF02 = "02_buchhaltung_branchen_sync"
WF03 = "03_rechnungs_freigabe_abgleich"
WF04 = "04_mahnwesen_skonto_guard"
WF05 = "05_audit_compliance_bruno_watcher"

CASES = [
    {"id": "01-valide-rechnung", "wf": WF01, "fixture": "sample_input.json", "expect": "DRAFT_ONLY"},
    {"id": "01-duplikat", "wf": WF01, "fixture": "sample_input.json", "expect": "QUARANTINE",
     "contains": "DUPLICATE_INVOICE_DETECTED"},
    {"id": "01-summenfehler", "wf": WF01, "fixture": "invalid_sum.json", "expect": "QUARANTINE",
     "contains": "HEADER_SUM_MISMATCH"},
    {"id": "01-iban-wechsel", "wf": WF01, "fixture": "changed_iban.json", "expect": "QUARANTINE",
     "contains": "SUPPLIER_IBAN_CHANGED_GUARDRAIL"},
    {"id": "01-injection", "wf": WF01, "fixture": "injection.json", "expect": "QUARANTINE",
     "contains": "PAYLOAD_INJECTION_DETECTED"},
    {"id": "01-neuer-lieferant", "wf": WF01, "fixture": "unknown_supplier.json", "expect": "APPROVAL_REQUIRED"},
    {"id": "01-safe-mode", "wf": WF01, "fixture": "sample_input.json", "expect": "SAFE_MODE_BLOCKED",
     "config": str(SAFE_CONFIG)},

    {"id": "02-sync-hero-lexware", "wf": WF02, "fixture": "sample_input.json", "expect": "DRAFT_ONLY"},
    {"id": "02-idempotent", "wf": WF02, "fixture": "sample_input.json", "expect": "IDEMPOTENT_SKIP"},
    {"id": "02-finalize-ohne-token", "wf": WF02, "fixture": "finalize_without_token.json", "expect": "APPROVAL_REQUIRED"},
    {"id": "02-steuersatz", "wf": WF02, "fixture": "bad_tax_rate.json", "expect": "QUARANTINE",
     "contains": "INVALID_LEXWARE_TAX_RATES"},
    {"id": "02-cross-tenant", "wf": WF02, "fixture": "cross_tenant.json", "expect": "QUARANTINE",
     "contains": "CROSS_TENANT_VIOLATION"},
    {"id": "02-injection", "wf": WF02, "fixture": "injection.json", "expect": "QUARANTINE",
     "contains": "PAYLOAD_INJECTION_DETECTED"},

    {"id": "03-sauberer-match", "wf": WF03, "fixture": "clean_match.json", "expect": "DRAFT_ONLY"},
    {"id": "03-preisabweichung", "wf": WF03, "fixture": "sample_input.json", "expect": "APPROVAL_REQUIRED",
     "contains": "UNIT_PRICE_INCREASE"},
    {"id": "03-mengenueberschreitung", "wf": WF03, "fixture": "hard_block.json", "expect": "QUARANTINE",
     "contains": "QUANTITY_EXCEEDS_DELIVERY_OR_PO"},

    {"id": "04-skonto-und-mahnung", "wf": WF04, "fixture": "sample_input.json", "expect": "DRAFT_ONLY"},
    {"id": "04-bezahlt-und-kein-skonto", "wf": WF04, "fixture": "settled_and_no_skonto.json", "expect": "DRAFT_ONLY"},
    {"id": "04-injection", "wf": WF04, "fixture": "injection.json", "expect": "QUARANTINE",
     "contains": "PAYLOAD_INJECTION_DETECTED"},

    {"id": "05-health-check", "wf": WF05, "fixture": "sample_input.json", "expect": "HEALTHY_OK"},
]


def clean_outputs() -> None:
    for path in (VAR, VAR_SAFE):
        shutil.rmtree(path, ignore_errors=True)


def run_case(case: dict) -> dict:
    wf_dir = ROOT / case["wf"]
    config = case.get("config", str(TEST_CONFIG))
    cmd = [
        sys.executable,
        str(wf_dir / "src" / "workflow.py"),
        "--input", str(wf_dir / "fixtures" / case["fixture"]),
        "--config", config,
    ]
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, timeout=180)
    if proc.returncode != 0:
        return {"ok": False, "status": f"EXIT_{proc.returncode}", "error": (proc.stderr or "").strip()[-1200:]}
    raw = proc.stdout.strip()
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        return {"ok": False, "status": "INVALID_JSON", "error": raw[-800:]}
    status = result.get("status", "NO_STATUS")
    ok = status == case["expect"]
    if ok and case.get("contains"):
        ok = case["contains"] in json.dumps(result, ensure_ascii=False)
    return {
        "ok": ok,
        "status": status,
        "expected": case["expect"],
        "contains": case.get("contains", ""),
        "artifact_status": result.get("status"),
    }


def tamper_check() -> dict:
    log_path = VAR / "audit" / "audit_log.jsonl"
    if not log_path.exists():
        return {"ok": False, "detail": "Audit-Log fehlt, Tamper-Test nicht möglich"}
    lines = [line for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(lines) < 2:
        return {"ok": False, "detail": "Zu wenige Audit-Einträge für Tamper-Test"}
    tampered_path = log_path.with_name("tampered.jsonl")
    tampered = []
    for idx, line in enumerate(lines):
        record = json.loads(line)
        if idx == 1:
            record["status"] = "MANIPULIERT"
        tampered.append(json.dumps(record, ensure_ascii=False))
    tampered_path.write_text("\n".join(tampered) + "\n", encoding="utf-8")
    result = verify_audit_chain(tampered_path)
    return {
        "ok": result["valid"] is False,
        "detail": f"valid={result['valid']} reason={result['reason']} line={result['broken_at_line']}",
    }


def secret_reference_check() -> dict:
    old = os.environ.get("MALT_TEST_SECRET")
    os.environ["MALT_TEST_SECRET"] = "op://Malt-Test/api_key"
    try:
        get_secret("MALT_TEST_SECRET", required=True, dry_run=False)
        ok = False
        detail = "op://-Referenz wurde nicht abgelehnt"
    except SecretResolutionError as exc:
        ok = True
        detail = str(exc)[:160]
    finally:
        if old is None:
            os.environ.pop("MALT_TEST_SECRET", None)
        else:
            os.environ["MALT_TEST_SECRET"] = old
    return {"ok": ok, "detail": detail}


def bruno_summary_check() -> dict:
    """Prüft, dass Rohberichte gelöscht und Zusammenfassungen redigiert werden."""
    wf_path = ROOT / WF05 / "src" / "workflow.py"
    spec = importlib.util.spec_from_file_location("wf05_for_test", wf_path)
    if spec is None or spec.loader is None:
        return {"ok": False, "detail": "Workflow 05 nicht importierbar"}
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    unit_dir = VAR / "bruno_unit"
    unit_dir.mkdir(parents=True, exist_ok=True)
    raw = unit_dir / "raw.json"
    junit = unit_dir / "junit.xml"
    summary = unit_dir / "summary.json"
    raw.write_text(json.dumps([{
        "summary": {"totalRequests": 1, "passedRequests": 1},
        "results": [{
            "name": "Ping",
            "path": "ping",
            "status": "pass",
            "request": {
                "method": "GET",
                "url": "https://api.example.test/v1/items?token=abc123",
                "headers": {"Authorization": "Bearer super-secret"},
                "body": {"password": "geheim"},
            },
            "response": {
                "status": 200,
                "headers": {"Set-Cookie": "session=abc"},
                "data": {"email": "max@example.com", "access_token": "tok_live_123"},
            },
            "runDuration": 0.12,
            "assertionResults": [{"name": "Status ist 200", "status": "pass"}],
            "testResults": [{"name": "E-Mail erkannt", "status": "pass"}],
            "error": "Kontakt max@example.com",
        }],
    }]), encoding="utf-8")
    junit.write_text("<testsuites/>", encoding="utf-8")

    module._summarize_bruno_report(raw, junit, summary)
    blob = summary.read_text(encoding="utf-8")
    secret_test = redact_secrets_structure({"api_key": "abc", "nested": {"password": "x"}})
    ok = (
        not raw.exists()
        and not junit.exists()
        and "max@example.com" not in blob
        and "tok_live_123" not in blob
        and "Bearer super-secret" not in blob
        and "geheim" not in blob
        and "session=abc" not in blob
        and "[QUERY_REDACTED]" in blob
        and "Status ist 200" in blob
        and "E-Mail erkannt" in blob
        and secret_test["api_key"] == "[SECRET_REDACTED]"
        and secret_test["nested"]["password"] == "[SECRET_REDACTED]"
    )
    return {
        "ok": ok,
        "detail": "Rohberichte gelöscht, Bodies/Header entfernt, Assertions erhalten"
        if ok else "Redaktion unvollständig",
    }


def main() -> int:
    clean_outputs()
    started = datetime.now(timezone.utc)
    rows = []
    for case in CASES:
        outcome = run_case(case)
        rows.append((case, outcome))
        marker = "PASS" if outcome["ok"] else "FAIL"
        print(f"[{marker}] {case['id']:<28} status={outcome['status']} expected={case['expect']}")
        if not outcome["ok"] and outcome.get("error"):
            print(f"        {outcome['error']}")

    tamper = tamper_check()
    print(f"[{'PASS' if tamper['ok'] else 'FAIL'}] audit-tamper                 {tamper['detail']}")
    secret_ref = secret_reference_check()
    print(f"[{'PASS' if secret_ref['ok'] else 'FAIL'}] op-ref-ablehnung             {secret_ref['detail']}")
    bruno_check = bruno_summary_check()
    print(f"[{'PASS' if bruno_check['ok'] else 'FAIL'}] bruno-report-redaktion       {bruno_check['detail']}")

    chain = verify_audit_chain(VAR / "audit" / "audit_log.jsonl")
    passed = (sum(1 for _, outcome in rows if outcome["ok"])
              + int(tamper["ok"]) + int(secret_ref["ok"]) + int(bruno_check["ok"]))
    total = len(rows) + 3

    lines = [
        "# Testergebnisse",
        "",
        f"- Zeitpunkt (UTC): {started.isoformat()}",
        f"- Python: {sys.version.split()[0]}",
        f"- Modus: Dry-Run, keine Live-APIs, keine echten Secrets",
        f"- Audit-Kette nach Lauf: valid={chain['valid']}, entries={chain['entries']}",
        f"- Ergebnis: **{passed}/{total} Prüfungen bestanden**",
        "",
        "| Testfall | Erwartet | Erhalten | Ergebnis |",
        "|---|---|---|---|",
    ]
    for case, outcome in rows:
        lines.append(
            f"| {case['id']} | {case['expect']} | {outcome['status']} | {'PASS' if outcome['ok'] else 'FAIL'} |"
        )
    lines.append(f"| audit-tamper | Kette ungültig | {tamper['detail']} | {'PASS' if tamper['ok'] else 'FAIL'} |")
    lines.append(f"| op-ref-ablehnung | Fehler | {secret_ref['detail']} | {'PASS' if secret_ref['ok'] else 'FAIL'} |")
    lines.append(f"| bruno-report-redaktion | Rohbericht gelöscht, PII maskiert | {bruno_check['detail']} | {'PASS' if bruno_check['ok'] else 'FAIL'} |")
    lines += [
        "",
        "## Hinweise",
        "",
        "- Alle Zielsystem-Adapter liefen im Modus DRY_RUN_DRAFT.",
        "- Es wurden keine Kunden-APIs, keine echten IBANs und keine Produktiv-Tokens verwendet.",
        "- Der Tamper-Test verändert eine Kopie des Audit-Logs und erwartet einen Kettenbruch.",
        "- Live-Tests gegen Lexware, sevdesk, HERO, pds und orderbird folgen erst nach Kundenfreigabe.",
        "",
    ]
    (ROOT / "tests" / "RESULTS.md").write_text("\n".join(lines), encoding="utf-8")

    if passed != total:
        print(f"\n{total - passed} Prüfung(en) fehlgeschlagen. Details in tests/RESULTS.md")
        return 1
    print(f"\nAlle {total} Prüfungen bestanden. Report: tests/RESULTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
