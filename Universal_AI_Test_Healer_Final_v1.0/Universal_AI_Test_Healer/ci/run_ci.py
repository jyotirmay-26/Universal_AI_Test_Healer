"""Portable CI test runner and read-only AI diagnosis. Python 3.9+; stdlib only."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib import error, request
import xml.etree.ElementTree as ET

PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parent
RESULTS = ROOT / "healer-ci-results"
CONFIG = PACKAGE / "config" / "ci.json"

KEYWORDS = re.compile(r"(?i)(key|token|password|secret|credential|authorization|cookie)")
SECRET_PATTERN = re.compile(
    r'(?i)(\b(?:password|passwd|secret|api[_ -]?key|access[_ -]?token|'
    r'refresh[_ -]?token|authorization|cookie|set-cookie|client_secret)\b'
    r'["\']?\s*[:=]\s*)(?:["\'][^"\'\n]*["\']|[^\r\n,;]+)'
)
BEARER = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PROVIDER_KEYS = {
    "openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY",
    "gemini": "GEMINI_API_KEY",
}


def redact(value):
    text = str(value or "")
    # Best-effort only: opt in to sending failure details after data review.
    secrets = sorted({v for k, v in os.environ.items()
                      if KEYWORDS.search(k) and len(v) >= 4}, key=len, reverse=True)
    for secret in secrets:
        text = text.replace(secret, "[REDACTED]")
    text = SECRET_PATTERN.sub(r"\1[REDACTED]", text)
    text = BEARER.sub("Bearer [REDACTED]", text)
    text = EMAIL.sub("[EMAIL]", text)
    return text


def load_config():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    defaults = {
        "pytest_args": ["-q"], "test_timeout_seconds": 900,
        "analysis_timeout_seconds": 90, "max_failed_tests": 12,
        "max_failure_chars": 1500, "share_failure_details": False,
        "approved_context_files": [],
    }
    if not isinstance(config, dict) or set(config) - set(defaults):
        raise ValueError("Invalid CI config keys")
    cfg = {**defaults, **config}
    for name in ("pytest_args", "approved_context_files"):
        if not isinstance(cfg[name], list) or not all(
            isinstance(item, str) and item for item in cfg[name]
        ):
            raise ValueError(f"{name} must be a list of strings")
    if any(item.startswith("--junit") for item in cfg["pytest_args"]):
        raise ValueError("The wrapper owns JUnit output")
    for name, low, high in (
        ("test_timeout_seconds", 1, 7200),
        ("analysis_timeout_seconds", 1, 300),
        ("max_failed_tests", 1, 50),
        ("max_failure_chars", 50, 5000),
    ):
        if type(cfg[name]) is not int or not low <= cfg[name] <= high:
            raise ValueError(f"Invalid {name}")
    if type(cfg["share_failure_details"]) is not bool:
        raise ValueError("share_failure_details must be boolean")
    return cfg


def ensure_results():
    if RESULTS.is_symlink():
        raise ValueError("Output directory must not be a symlink")
    RESULTS.mkdir(parents=True, exist_ok=True)
    for name in ("summary.json", "junit.xml", "healing-report.md"):
        if (RESULTS / name).is_symlink():
            raise ValueError("Output file must not be a symlink")


def write_text(name, content):
    ensure_results()
    (RESULTS / name).write_text(content, encoding="utf-8")


def write_summary(summary):
    write_text("summary.json", json.dumps(summary, indent=2, ensure_ascii=False) + "\n")


def local_report(summary, note="AI analysis not requested."):
    lines = [
        "# CI healing report — original test outcome preserved",
        "", f"- Pytest exit code: {summary['exit_code']}",
        f"- Status: {summary['status']}",
        f"- Tests parsed: {summary['counts']['total']}",
        f"- Failures/errors: {summary['counts']['failed']}/{summary['counts']['errors']}",
        f"- Skipped: {summary['counts']['skipped']}",
        "- Healer source modifications: none",
        "- Verification reruns: none",
        "", note, "", "## Selected failing test identifiers",
    ]
    for failure in summary["failures"]:
        lines.append(f"- {failure['id']} ({failure['kind']})")
    lines.extend(["", "Review a proposed fix with a human before applying it in a separate branch or local coding session. The original build is not converted to a pass."])
    return "\n".join(lines) + "\n"


def parse_junit(path, cfg):
    counts = {"total": 0, "failed": 0, "errors": 0, "skipped": 0}
    failures = []
    clean = ET.Element("testsuite", {"name": "healer-ci"})
    if not path.is_file() or path.stat().st_size > 20_000_000:
        return counts, failures, None
    tree = ET.parse(path)
    for node in tree.getroot().iter("testcase"):
        counts["total"] += 1
        # Test parameter IDs can contain secrets; drop parameter values by default.
        name = re.sub(r"\[.*\]", "[parameters omitted]", node.get("name", "unknown"))
        classname = node.get("classname", "unknown")
        name, classname = redact(name)[:250], redact(classname)[:250]
        test_id = f"{classname}::{name}"
        case = ET.SubElement(clean, "testcase", {"name": name, "classname": classname})
        bad = [(kind, node.find(kind)) for kind in ("failure", "error")]
        first = next(((k, v) for k, v in bad if v is not None), None)
        if first:
            kind, element = first
            counts["failed" if kind == "failure" else "errors"] += 1
            ET.SubElement(case, kind, {"message": "Original test failure; review restricted evidence."})
            if len(failures) < cfg["max_failed_tests"]:
                item = {"id": test_id, "kind": kind}
                if cfg["share_failure_details"]:
                    # No stdout/stderr, attachments, cookies/headers or raw response dumps by default.
                    detail = (element.get("message", "") + "\n" + (element.text or ""))
                    item["detail"] = redact(detail)[:cfg["max_failure_chars"]]
                failures.append(item)
        elif node.find("skipped") is not None:
            counts["skipped"] += 1
            ET.SubElement(case, "skipped", {"message": "Skipped by original runner"})
    clean.attrib.update(
        tests=str(counts["total"]), failures=str(counts["failed"]),
        errors=str(counts["errors"]), skipped=str(counts["skipped"]),
    )
    return counts, failures, ET.tostring(clean, encoding="unicode")


def run_tests(cfg, confirmed):
    ensure_results()
    # Reset only our generated artifacts; avoid stale evidence on reused workers.
    for name in ("summary.json", "junit.xml", "healing-report.md"):
        path = RESULTS / name
        if path.exists():
            path.unlink()
    summary = {"exit_code": 3, "status": "BLOCKED",
               "counts": {"total": 0, "failed": 0, "errors": 0, "skipped": 0},
               "failures": []}
    write_summary(summary)
    write_text("healing-report.md", local_report(summary, "Test run not yet completed."))
    if not confirmed:
        write_text("healing-report.md", local_report(summary, "Test environment not confirmed; no tests executed."))
        return 3
    with tempfile.TemporaryDirectory(prefix="healer-ci-") as tmp:
        raw = Path(tmp) / "raw.xml"
        command = [sys.executable, "-m", "pytest", *cfg["pytest_args"], "--ignore=Universal_AI_Test_Healer", f"--junitxml={raw}"]
        # Provider credentials belong only to the separate analysis stage.
        env = dict(os.environ)
        env.pop("HEALER_API_KEY", None)
        # No raw console/test output archived or printed. Use the existing restricted
        # project test logs for human debugging when necessary.
        try:
            result = subprocess.run(command, cwd=ROOT, env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    timeout=cfg["test_timeout_seconds"], check=False)
            code = result.returncode if result.returncode >= 0 else 3
        except subprocess.TimeoutExpired:
            code = 124
        except OSError:
            code = 3
        summary["exit_code"] = code
        summary["status"] = {0: "PASS", 1: "TEST_FAILED", 2: "INTERRUPTED_OR_COLLECTION_ERROR",
                             3: "INTERNAL_ERROR", 4: "USAGE_ERROR",
                             5: "NO_TESTS_COLLECTED", 124: "TIMEOUT"}.get(code, "RUNNER_ERROR")
        try:
            counts, failures, xml = parse_junit(raw, cfg)
            summary["counts"], summary["failures"] = counts, failures
            if xml is not None:
                write_text("junit.xml", xml)
        except (OSError, ET.ParseError):
            summary["evidence_error"] = "JUnit unavailable or invalid"
        # An absent report cannot establish a green result.
        if code == 0 and (summary["counts"]["total"] == summary["counts"]["skipped"] or
                          not (RESULTS / "junit.xml").is_file()):
            summary["exit_code"], summary["status"] = 3, "MISSING_OR_NO_EXECUTED_TEST_EVIDENCE"
    write_summary(summary)
    write_text("healing-report.md", local_report(summary))
    print(f"Healer CI: {summary['status']} (exit {summary['exit_code']}); see healer-ci-results.")
    return summary["exit_code"]


def context_files(cfg):
    files = {}
    total = 0
    # Explicit opt-in only, not a recursive repository scan.
    for entry in cfg["approved_context_files"][:12]:
        relative = Path(entry)
        path = ROOT / relative
        if relative.is_absolute() or ".." in relative.parts or not path.is_file():
            raise ValueError("Context path must be a file inside this project")
        if (not path.resolve().is_relative_to(ROOT.resolve()) or
                any((ROOT / Path(*relative.parts[:i])).is_symlink()
                    for i in range(1, len(relative.parts) + 1))):
            raise ValueError("Symlink context paths are prohibited")
        if (path.suffix.lower() not in {".py", ".md", ".txt", ".json", ".yml", ".yaml"} or
                any(part.startswith(".") or KEYWORDS.search(part) for part in relative.parts)):
            raise ValueError("Context file is not allowed; exclude secrets and hidden files")
        if path.stat().st_size > 80_000:
            raise ValueError("Context file too large; provide a reviewed excerpt")
        text = redact(path.read_text(encoding="utf-8"))[:6000]
        total += len(text)
        if total > 16000:
            break
        files[relative.as_posix()] = text
    return files


def provider_request(provider, model, key, prompt, evidence):
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,120}", model):
        raise ValueError("Invalid model identifier")
    payload = json.dumps(evidence, ensure_ascii=False)
    headers = {"Content-Type": "application/json"}
    if provider == "openai":
        url = "https://api.openai.com/v1/responses"
        headers["Authorization"] = f"Bearer {key}"
        body = {"model": model, "instructions": prompt, "input": payload,
                "max_output_tokens": 2200, "store": False}
    elif provider == "anthropic":
        url = "https://api.anthropic.com/v1/messages"
        headers.update({"x-api-key": key, "anthropic-version": "2023-06-01"})
        body = {"model": model, "system": prompt, "max_tokens": 2200,
                "messages": [{"role": "user", "content": payload}]}
    elif provider == "gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        headers["x-goog-api-key"] = key
        body = {"systemInstruction": {"parts": [{"text": prompt}]},
                "contents": [{"role": "user", "parts": [{"text": payload}]}],
                "generationConfig": {"maxOutputTokens": 2200}}
    else:
        raise ValueError("Choose openai, anthropic or gemini")
    return request.Request(url, json.dumps(body).encode("utf-8"), headers, method="POST")


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never send a credential to a redirected host.
        return None


def extract_text(provider, data):
    if provider == "openai":
        parts = [c.get("text", "") for item in data.get("output", [])
                 if item.get("type") == "message"
                 for c in item.get("content", []) if c.get("type") == "output_text"]
    elif provider == "anthropic":
        parts = [c.get("text", "") for c in data.get("content", [])
                 if c.get("type") == "text"]
    else:
        candidates = data.get("candidates", [])
        parts = [p.get("text", "") for c in candidates[:1]
                 for p in c.get("content", {}).get("parts", []) if not p.get("thought")]
    text = "\n".join(part for part in parts if isinstance(part, str)).strip()
    if not text:
        raise ValueError("No textual diagnosis returned")
    return redact(text)[:24000]


def analyze(cfg, consent):
    ensure_results()
    summary = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))
    if summary["exit_code"] != 1:
        print("No eligible pytest failure; AI analysis skipped.")
        return 0
    if not consent:
        write_text("healing-report.md", local_report(summary, "External AI analysis not authorized."))
        return 0
    if not summary["failures"]:
        write_text("healing-report.md", local_report(summary, "No usable failed-test evidence; AI analysis skipped."))
        return 0
    provider = os.environ.get("HEALER_PROVIDER", "").lower()
    model = os.environ.get("HEALER_MODEL", "")
    key = os.environ.get("HEALER_API_KEY", "") or os.environ.get(PROVIDER_KEYS.get(provider, ""), "")
    if provider not in PROVIDER_KEYS or not model or not key:
        write_text("healing-report.md", local_report(summary, "AI configuration incomplete (provider, model or credential)."))
        return 2
    try:
        prompt = (PACKAGE / "ci" / "ci_prompt.md").read_text(encoding="utf-8")
        # Shared agent policy/playbooks are local package instructions, not repo data.
        policy = (PACKAGE / "docs" / "SKILL.md").read_text(encoding="utf-8")
        prompt += "\n\nShared healer rules (CI restrictions take precedence):\n" + policy
        for f in ("FAILURE_CLASSIFICATION.md", "frameworks/SELENIUM.md",
                  "frameworks/PLAYWRIGHT.md", "frameworks/PYTEST.md", "frameworks/API_REQUESTS.md"):
            prompt += "\n\n" + (PACKAGE / "docs" / f).read_text(encoding="utf-8")
        # CI-specific policy is reiterated at the end so interactive rules cannot authorize writes.
        prompt += "\n\nCI remains report-only: no tools, filesystem edits or execution."
        evidence = {"test_summary": summary, "approved_source_excerpts": context_files(cfg),
                    "mode": "CI_REPORT_ONLY", "source_modifications": False}
        req = provider_request(provider, model, key, prompt, evidence)
        with request.build_opener(NoRedirect()).open(req, timeout=cfg["analysis_timeout_seconds"]) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("Response size limit exceeded")
        data = json.loads(raw)
        diagnosis = extract_text(provider, data)
        report = local_report(summary, "AI diagnosis below is a proposal only; never execute it automatically.")
        report += "\n## Unverified AI recommendations\n\n" + diagnosis + "\n"
        write_text("healing-report.md", report)
        print("AI recommendation saved; original test outcome unchanged.")
        return 0
    except error.HTTPError as exc:
        reason = f"Provider HTTP status {exc.code}"
    except (error.URLError, TimeoutError, OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        reason = f"Analysis unavailable ({type(exc).__name__})"
    write_text("healing-report.md", local_report(summary, reason))
    print("AI analysis unavailable; original test outcome unchanged.")
    return 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    test = sub.add_parser("test")
    test.add_argument("--confirm-test-env", action="store_true")
    ai = sub.add_parser("analyze")
    ai.add_argument("--authorize-external-ai", action="store_true")
    args = parser.parse_args(argv)
    try:
        cfg = load_config()
        if args.command == "test":
            return run_tests(cfg, args.confirm_test_env)
        return analyze(cfg, args.authorize_external_ai)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        # Do not expose arbitrary exception content in CI logs.
        print(f"Healer CI configuration/evidence error: {type(exc).__name__}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
