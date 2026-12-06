"""Offline CI runner checks; no provider credential or browser needed."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("healer_runner", Path(__file__).resolve().parents[1] / "run_ci.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

XML = """<testsuites><testsuite><testcase classname="test_ui" name="test_save[private-id]">
<failure message="password=private123">Bearer abcdef user@domain.com</failure>
<system-out>SECRET_RAW_LOG</system-out></testcase>
<testcase classname="test_ui" name="test_control"/></testsuite></testsuites>"""
PASSES = '<testsuite><testcase classname="test_ui" name="test_control"/></testsuite>'


class CI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.results = self.root / "healer-ci-results"
        self.stack = patch.multiple(runner, ROOT=self.root, RESULTS=self.results)
        self.stack.start()
        self.addCleanup(self.stack.stop)
        self.cfg = runner.load_config()
        self.cfg["approved_context_files"] = []

    def fake_run(self, code, xml):
        def simulate(command, **kwargs):
            self.assertIn("--ignore=Universal_AI_Test_Healer", command)
            self.assertNotIn("HEALER_API_KEY", kwargs["env"])
            out = next(x.split("=",1)[1] for x in command if x.startswith("--junitxml="))
            if xml is not None:
                Path(out).write_text(xml)
            return subprocess.CompletedProcess(command, code)
        return simulate

    def test_failure_preserved_and_redacted(self):
        with patch.object(runner.subprocess, "run", side_effect=self.fake_run(1, XML)):
            self.assertEqual(runner.run_tests(self.cfg, True), 1)
        summary = json.loads((self.results/"summary.json").read_text())
        self.assertEqual(summary["exit_code"], 1)
        self.assertEqual(summary["counts"]["failed"], 1)
        content = (self.results/"summary.json").read_text() + (self.results/"junit.xml").read_text()
        for secret in ("private123", "abcdef", "private-id", "SECRET_RAW_LOG", "user@domain.com"):
            self.assertNotIn(secret, content)
        with patch.object(runner.request, "build_opener") as opener:
            self.assertEqual(runner.analyze(self.cfg, False), 0)
            opener.assert_not_called()

    def test_green_and_missing_evidence(self):
        with patch.object(runner.subprocess, "run", side_effect=self.fake_run(0, PASSES)):
            self.assertEqual(runner.run_tests(self.cfg, True), 0)
        with patch.object(runner.subprocess, "run", side_effect=self.fake_run(0, None)):
            self.assertEqual(runner.run_tests(self.cfg, True), 3)
        self.assertFalse((self.results/"junit.xml").exists())

    def test_unconfirmed_and_no_tests(self):
        with patch.object(runner.subprocess, "run") as execute:
            self.assertEqual(runner.run_tests(self.cfg, False), 3)
            execute.assert_not_called()
        with patch.object(runner.subprocess, "run", side_effect=self.fake_run(5, None)):
            self.assertEqual(runner.run_tests(self.cfg, True), 5)
        with patch.object(runner.request, "build_opener") as opener:
            self.assertEqual(runner.analyze(self.cfg, True), 0)
            opener.assert_not_called()

    def test_details_opt_in_and_context(self):
        self.cfg["share_failure_details"] = True
        with patch.object(runner.subprocess, "run", side_effect=self.fake_run(1, XML)):
            runner.run_tests(self.cfg, True)
        data = json.loads((self.results/"summary.json").read_text())
        self.assertIn("[REDACTED]", data["failures"][0]["detail"])
        self.assertNotIn("private123", json.dumps(data))
        (self.root/"test_ui.py").write_text("password=private123")
        self.cfg["approved_context_files"] = ["test_ui.py"]
        self.assertNotIn("private123", runner.context_files(self.cfg)["test_ui.py"])
        self.cfg["approved_context_files"] = ["../outside.py"]
        with self.assertRaises(ValueError):
            runner.context_files(self.cfg)

    def test_provider_payloads_and_parsers(self):
        samples = {
            "openai": {"output":[{"type":"message","content":[{"type":"output_text","text":"Proposal"}]}]},
            "anthropic": {"content":[{"type":"text","text":"Proposal"}]},
            "gemini": {"candidates":[{"content":{"parts":[{"text":"Proposal"}]}}]},
        }
        for provider, response in samples.items():
            with self.subTest(provider=provider):
                req = runner.provider_request(provider,"model-1","fake-key","rules",{"test":"failure"})
                self.assertEqual(req.method, "POST")
                payload = json.loads(req.data)
                self.assertNotIn("tools", payload)
                self.assertNotIn("fake-key", req.full_url)
                self.assertEqual(runner.extract_text(provider,response),"Proposal")

    def test_analysis_proposal_never_changes_result(self):
        with patch.object(runner.subprocess, "run", side_effect=self.fake_run(1, XML)):
            runner.run_tests(self.cfg, True)
        from unittest.mock import MagicMock
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(
            {"output":[{"type":"message","content":[{"type":"output_text","text":"Review locator."}]}]}
        ).encode()
        opener = MagicMock()
        opener.open.return_value = response
        with patch.dict(os.environ, {"HEALER_PROVIDER":"openai","HEALER_MODEL":"model-1","HEALER_API_KEY":"fake-key"}):
            with patch.object(runner.request, "build_opener", return_value=opener):
                self.assertEqual(runner.analyze(self.cfg, True), 0)
        self.assertIn("Review locator.", (self.results/"healing-report.md").read_text())
        self.assertEqual(json.loads((self.results/"summary.json").read_text())["exit_code"], 1)


if __name__ == "__main__":
    unittest.main()
