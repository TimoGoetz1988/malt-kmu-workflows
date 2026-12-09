"""Workflow 05: Audit-, Compliance- und Bruno-Watcher.

Prüft die Hash-Kette des Audit-Logs, den Secret-Status und führt optional
Bruno-Collections im Safe-Sandbox-Modus ohne Header- und Body-Reporting aus.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.audit_log import AuditLogger, verify_audit_chain
from shared.config_loader import load_client_config, write_artifact
from shared.schema_gate import validate_payload
from shared.secret_loader import verify_required_secrets
from shared.security import canonical_sha256, redact_secrets_structure, redact_url

WORKFLOW_ID = "05_audit_compliance_bruno_watcher"

BRUNO_EXIT_CODE_MEANINGS = {
    0: "ALL_PASSED",
    1: "ASSERTION_OR_REQUEST_FAILED",
    4: "INVOKED_OUTSIDE_COLLECTION_ROOT",
    6: "ENVIRONMENT_FILE_NOT_FOUND",
    12: "GLOBAL_ENV_WITHOUT_WORKSPACE_PATH",
    137: "OOM_KILLED",
}


def _safe_check_results(items: Any) -> List[Dict[str, Any]]:
    """Behält Prüf-Namen und Status, entfernt aber alles, was Antwortdaten tragen kann."""
    kept: List[Dict[str, Any]] = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        kept.append({
            "name": item.get("name") or item.get("description") or "check",
            "status": item.get("status"),
            "error": item.get("error"),
        })
    return redact_secrets_structure(kept)


def _summarize_bruno_report(raw_json: Path, junit_xml: Path, summary_path: Path) -> Path:
    """Ersetzt Rohberichte durch eine redigierte Zusammenfassung.

    Bru 2.15.1 kann Header unterdrücken, aber keine Antwort-Bodies. Darum wird
    der JSON-Rohbericht nur als Zwischendatei benutzt: Assertions, Status und
    Laufzeiten bleiben erhalten, Header, Request-Bodies und response.data werden
    verworfen. Danach werden Rohbericht und JUnit-Datei gelöscht.
    """
    data = json.loads(raw_json.read_text(encoding="utf-8"))
    totals: Dict[str, int] = {}
    requests: List[Dict[str, Any]] = []
    iterations = data if isinstance(data, list) else [data]
    for iteration in iterations:
        for key, value in (iteration.get("summary") or {}).items():
            if isinstance(value, int) and not isinstance(value, bool):
                totals[key] = totals.get(key, 0) + value
        for result in iteration.get("results") or []:
            request = result.get("request") or {}
            response = result.get("response") or {}
            requests.append({
                "name": result.get("name"),
                "path": result.get("path"),
                "status": result.get("status"),
                "request_method": request.get("method"),
                "request_url": redact_url(str(request.get("url", ""))),
                "response_status": response.get("status"),
                "run_duration": result.get("runDuration"),
                "error": result.get("error"),
                "assertions": _safe_check_results(result.get("assertionResults")),
                "tests": _safe_check_results(result.get("testResults")),
            })
    summary = redact_secrets_structure({"totals": totals, "requests": requests})
    write_artifact(summary_path.parent, summary_path.name, summary)
    raw_json.unlink(missing_ok=True)
    junit_xml.unlink(missing_ok=True)
    return summary_path


def _run_bruno_collection(collection_dir: Path, bruno_env: str, report_dir: Path, execute_live: bool) -> Dict[str, Any]:
    command = [
        "bru", "run",
        "--env", bruno_env,
        "--sandbox", "safe",
        "--reporter-skip-all-headers",
        "--reporter-json", str(report_dir / "bruno-results.json"),
        "--reporter-junit", str(report_dir / "bruno-junit.xml"),
    ]
    if not execute_live:
        return {
            "mode": "SIMULATED_DRY_RUN",
            "exit_code": 0,
            "meaning": "SIMULATED_OK",
            "command": command,
        }

    bru_bin = shutil.which("bru")
    if not bru_bin:
        return {"mode": "CLI_MISSING", "exit_code": 127, "meaning": "BRU_CLI_NOT_INSTALLED"}
    if not collection_dir.exists():
        return {"mode": "DIR_MISSING", "exit_code": 4, "meaning": "COLLECTION_DIR_NOT_FOUND"}

    report_dir.mkdir(parents=True, exist_ok=True)
    summary_path = report_dir / "bruno-summary.json"
    result: Dict[str, Any] = {
        "mode": "LIVE_BRU_CLI",
        "exit_code": None,
        "meaning": None,
        "raw_reports_deleted": False,
    }
    # Rohberichte entstehen bewusst nur im temporären Verzeichnis. Sie landen
    # damit auch bei einem Absturz nie im dauerhaften Outbox-Ordner.
    with tempfile.TemporaryDirectory(prefix="bruno_raw_") as tmp:
        raw_json = Path(tmp) / "bruno-results.json"
        junit_xml = Path(tmp) / "bruno-junit.xml"
        cmd: List[str] = [
            bru_bin, "run",
            "--env", bruno_env,
            "--sandbox", "safe",
            "--reporter-skip-all-headers",
            "--reporter-json", str(raw_json),
            "--reporter-junit", str(junit_xml),
        ]
        proc = subprocess.run(cmd, cwd=str(collection_dir), capture_output=True, text=True, timeout=120)
        result["exit_code"] = proc.returncode
        result["meaning"] = BRUNO_EXIT_CODE_MEANINGS.get(proc.returncode, f"UNKNOWN_EXIT_{proc.returncode}")
        if raw_json.exists():
            _summarize_bruno_report(raw_json, junit_xml, summary_path)
            result["summary_report"] = str(summary_path)
            result["raw_reports_deleted"] = True
        else:
            result["stderr_tail"] = (proc.stderr or "").strip()[-400:]
    return result


def run_workflow(payload: Dict[str, Any], config: Dict[str, Any], schema_path: Path) -> Dict[str, Any]:
    input_hash = canonical_sha256(payload)
    audit_path = Path(config["storage"]["audit_log_path"])
    audit = AuditLogger(audit_path, config["tenant_id"])

    if payload.get("tenant_id") != config["tenant_id"]:
        return {"workflow_id": WORKFLOW_ID, "status": "SAFE_MODE_TRIGGERED", "reason": "TENANT_MISMATCH"}

    schema_res = validate_payload(payload, schema_path)
    if not schema_res["valid"]:
        return {"workflow_id": WORKFLOW_ID, "status": "SAFE_MODE_TRIGGERED", "reason": "SCHEMA_INVALID",
                "errors": schema_res["errors"]}

    chain_status = verify_audit_chain(audit_path)
    secrets_status = verify_required_secrets(
        ["LEXWARE_API_TOKEN", "SEVDESK_API_TOKEN", "HERO_API_TOKEN"],
        dry_run=bool(config.get("dry_run", True)),
    )
    bruno_res = _run_bruno_collection(
        Path(payload["bruno_collection_dir"]),
        payload["bruno_env"],
        Path(config["storage"]["draft_outbox_dir"]) / "bruno_reports",
        bool(payload.get("execute_live_cli", False)),
    )

    trigger_safe_mode = (not chain_status["valid"]) or (bruno_res["exit_code"] != 0)
    status = "SAFE_MODE_TRIGGERED" if trigger_safe_mode else "HEALTHY_OK"

    report = {
        "workflow_id": WORKFLOW_ID,
        "status": status,
        "safe_mode_recommended": trigger_safe_mode,
        "audit_chain": chain_status,
        "secrets_presence": secrets_status,
        "bruno_health": bruno_res,
    }
    out_file = write_artifact(
        Path(config["storage"]["draft_outbox_dir"]),
        f"w05_health_{input_hash[:8]}.json",
        report,
    )
    audit.append(WORKFLOW_ID, "compliance_and_bruno_watch", status, input_hash,
                 {"artifact": str(out_file), "safe_mode": trigger_safe_mode})
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Workflow 05: Audit-, Compliance- und Bruno-Watcher")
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
