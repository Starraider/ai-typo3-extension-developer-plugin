#!/usr/bin/env python3
"""Offline contract tests. Mock DDEV transport and use only temporary synthetic data."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
LAUNCH = runpy.run_path(str(SCRIPTS / "ddev-audit.py"))["main"]
WORKER = runpy.run_path(str(SCRIPTS / "web.py"))
REPORT = "# Test\n\n## Summary\nSynthetic ✓\n".encode()


class Helpers(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / ".ddev").mkdir()
        (self.root / ".ddev/config.yaml").write_text("name: fixture\n")
        env = patch.dict(os.environ, {
            "DDEV_APPROOT": str(self.root), "DDEV_DOCROOT": "public",
            "DDEV_SITENAME": "fixture", "IS_DDEV_PROJECT": "true",
            "DDEV_PRIMARY_URL": "https://fixture.ddev.site",
            "TYPO3_CONTEXT": "Development/Local",
        }, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.out = StringIO()
        for redirect in (redirect_stdout(self.out), redirect_stderr(StringIO())):
            redirect.__enter__()
            self.addCleanup(redirect.__exit__, None, None, None)

    def launch(self, info, *args):
        with patch.object(Path, "cwd", return_value=self.root), patch.object(sys, "argv", ["audit", *args]), \
                patch.object(subprocess, "run") as run:
            self.dispatch = run
            run.return_value = subprocess.CompletedProcess([], 0, stdout=json.dumps({"raw": info}))
            return LAUNCH()

    def test_exact_running_project_required(self):
        with patch.dict(os.environ, {"DOCKER_HOST": "ssh://example.invalid"}):
            with self.assertRaises(SystemExit):
                self.launch({}, "check")
            self.dispatch.assert_not_called()
        for status, root in [("stopped", self.root), ("running", self.root.parent)]:
            with self.assertRaises(SystemExit):
                self.launch({"status": status, "approot": str(root)}, "check")
            self.assertEqual(self.dispatch.call_count, 1)
        (self.root / ".ddev/config.yaml").unlink()
        with self.assertRaises(SystemExit):
            self.launch({}, "check")
        self.dispatch.assert_not_called()

    def test_raw_web_dispatch_and_absolute_destination(self):
        info = {"status": "running", "approot": str(self.root), "name": "fixture"}
        self.assertEqual(self.launch(info, "save", "site"), 0)
        self.assertIsNone(json.loads(self.dispatch.call_args.args[0][-1])["output"])
        self.assertEqual(self.launch(info, "save", "site", "--output", "."), 0)
        self.assertEqual(json.loads(self.dispatch.call_args.args[0][-1])["output"], ".")
        self.assertEqual(self.launch(info, "save", "site", "--output", str(self.root / "My Reports")), 0)
        first, second = [call.args[0] for call in self.dispatch.call_args_list]
        self.assertEqual(first, ["ddev", "--skip-hooks", "describe", "-j"])
        self.assertEqual(second[:10], ["ddev", "--skip-hooks", "exec", "--service", "web",
                                       "--raw", "--", "/usr/bin/python3", "-IS", "-c"])
        self.assertEqual(second[10], (SCRIPTS / "web.py").read_text())
        self.assertEqual(second[11], "fixture")
        self.assertEqual(json.loads(second[12])["output"], "My Reports")
        with self.assertRaises(SystemExit):
            self.launch(info, "save", "site", "--output", str(self.root.parent))
        self.assertEqual(self.dispatch.call_count, 1)

    def test_environment_gate_precedes_every_operation(self):
        for key, value in [("IS_DDEV_PROJECT", "false"), ("DDEV_SITENAME", "other"),
                           ("TYPO3_CONTEXT", "Production/Live"), ("DDEV_APPROOT", "")]:
            with patch.dict(os.environ, {key: value}):
                for action in ("check", "list", "read", "test", "request", "save"):
                    with self.assertRaises(ValueError):
                        WORKER["main"]("fixture", {"action": action})
        WORKER["main"]("fixture", {"action": "check"})
        self.assertEqual(json.loads(self.out.getvalue())["root"], str(self.root))

    @patch("http.client.HTTPConnection")
    def test_request_pins_loopback_and_does_not_follow_redirects(self, http):
        response = http.return_value.getresponse.return_value
        response.status = 302
        response.getheader.side_effect = lambda name, default=None: {
            "Location": "https://staging.invalid/", "Set-Cookie": "private"
        }.get(name, default)
        with patch.dict(os.environ, {"HTTP_PROXY": "http://proxy.invalid"}):
            WORKER["main"]("fixture", {"action": "request", "path": "/test", "contains": None})
        http.assert_called_once_with("127.0.0.1", 80, timeout=10)
        http.return_value.request.assert_called_once_with(
            "GET", "/test", headers={"Host": "fixture.ddev.site", "Accept-Encoding": "identity"})
        self.assertTrue(json.loads(self.out.getvalue())["redirect"])
        self.assertNotIn("staging", self.out.getvalue())
        self.assertNotIn("private", self.out.getvalue())
        http.return_value.close.assert_called_once()

    @patch("http.client.HTTPConnection")
    def test_request_rejects_urls_before_connecting(self, http):
        for path in ("https://staging.invalid/page", "//example.invalid", "/\\example.invalid",
                     "/\r\nHost: elsewhere", "/a#b", "missing-slash"):
            with self.assertRaises(ValueError):
                WORKER["local_request"](path, None)
        with patch.dict(os.environ, {"DDEV_PRIMARY_URL": ""}), self.assertRaises(ValueError):
            WORKER["local_request"]("/", None)
        http.assert_not_called()

    @patch("http.client.HTTPConnection")
    def test_marker_check_keeps_response_private(self, http):
        response = http.return_value.getresponse.return_value
        response.status = 200
        response.getheader.side_effect = lambda name, default=None: default
        response.read.return_value = b"private body with marker"
        WORKER["local_request"]("/test", "marker")
        self.assertTrue(json.loads(self.out.getvalue())["contains"])
        self.assertNotIn("private", self.out.getvalue())

    @patch("subprocess.run")
    def test_selected_runners_propagate_failure(self, run):
        run.return_value.returncode = 1
        (self.root / "phpunit.xml").touch()
        (self.root / "node_modules/.bin").mkdir(parents=True)
        for runner, path in (("phpunit", "UnitTest.php"), ("node", "unit.test.mjs"),
                             ("jest", "unit.test.js"), ("vitest", "unit.spec.ts")):
            (self.root / path).touch()
            if runner in {"jest", "vitest"}:
                (self.root / "node_modules/.bin" / runner).touch()
            args = {"action": "test", "runner": runner, "path": path,
                    "config": "phpunit.xml" if runner == "phpunit" else None}
            self.assertEqual(WORKER["main"]("fixture", args), 1)
            self.assertEqual(run.call_args.args[0][-1], str(self.root / path))
            self.assertEqual(run.call_args.kwargs["cwd"], self.root)
            self.assertFalse(run.call_args.kwargs.get("shell"))
            self.assertEqual(run.call_args.kwargs["timeout"], 120)
        self.assertEqual(run.call_count, 4)

    @patch("subprocess.run")
    def test_runner_rejects_unscoped_commands(self, run):
        (self.root / "index.php").touch()
        (self.root / "unit.test.js").touch()
        for runner, path in (("phpunit", "index.php"), ("node", "../unit.test.js"),
                             ("shell", "unit.test.js")):
            with self.assertRaises(ValueError):
                WORKER["run_test"](self.root, runner, path, None)
        run.assert_not_called()

    def test_scope_and_pagination(self):
        folder = self.root / "packages/site"
        folder.mkdir(parents=True)
        (folder / "main.js").write_text("first\nsecond\nthird\n")
        (folder / "Resources/Public/vendor").mkdir(parents=True)
        (folder / "Resources/Public/vendor/ui.js").touch()
        (folder / "link").symlink_to(self.root)
        (folder / "node_modules").mkdir()
        (folder / "node_modules/unused").touch()
        WORKER["main"]("fixture", {"action": "list", "path": "packages/site"})
        files = [json.loads(line) for line in self.out.getvalue().splitlines()]
        self.assertEqual([x["path"] for x in files if not x["excluded"]],
                         ["packages/site/main.js", "packages/site/Resources/Public/vendor/ui.js"])
        self.assertEqual(len(files), 4)
        WORKER["main"]("fixture", {"action": "read", "path": "packages/site/main.js", "start": 2, "lines": 1})
        self.assertEqual(self.out.getvalue().splitlines()[-1], "2\tsecond")

    def save(self, output=None):
        self.out.seek(0)
        self.out.truncate()
        WORKER["save_report"](self.root, "site", output, REPORT)
        result = json.loads(self.out.getvalue())
        self.assertEqual(result["git_verified"], (self.root / ".git").exists())
        path = self.root / result["verified"]
        self.assertEqual(path.read_bytes(), REPORT)
        return path

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True).returncode

    def test_default_ignores_entire_directory_once(self):
        self.assertEqual(self.git("init", "-q"), 0)
        first = self.save()
        second = self.save()
        self.assertEqual(first.parent, self.root / "security-audits")
        self.assertRegex(first.name, r"^typo3-security-audit-site-\d{4}-\d{2}-\d{2}\.md$")
        self.assertEqual(second.name, first.stem + "-2.md")
        self.assertEqual((self.root / ".gitignore").read_text(), "/security-audits/\n")
        self.assertEqual(self.git("check-ignore", "-q", "security-audits/another.md"), 0)
        self.assertEqual(self.git("check-ignore", "-q", "other/security-audits/another.md"), 1)

    def test_custom_destinations_ignore_only_literal_report(self):
        self.assertEqual(self.git("init", "-q"), 0)
        ignore = self.root / ".gitignore"
        ignore.write_bytes(b"# existing\r\n/cache/")
        for output in (".", "reviews/Q1", "My Reports/site[1]*?.md", "security-audits/custom.md"):
            path = self.save(output)
            self.assertEqual(path if output.endswith(".md") else path.parent, self.root / output)
            self.assertEqual(self.git("check-ignore", "-q", str(path)), 0)
            self.assertEqual(self.git("check-ignore", "-q", str(path.parent / "other.md")), 1)
        self.assertEqual(self.git("check-ignore", "-q", "My Reports/site1xyz.md"), 1)
        self.assertTrue(ignore.read_bytes().startswith(b"# existing\r\n/cache/\r\n/"))
        self.assertNotIn("/security-audits/", ignore.read_text().splitlines())
        repeat = self.save("reviews/Q1")
        self.assertTrue(repeat.name.endswith("-2.md"))
        self.assertIn("/" + repeat.relative_to(self.root).as_posix(), ignore.read_text().splitlines())

    def test_exact_filename_collision_does_not_change_ignore_rules(self):
        path = self.save("My Reports/site.md")
        with self.assertRaises(FileExistsError):
            WORKER["save_report"](self.root, "site", "My Reports/site.md", REPORT + b"changed")
        self.assertEqual(path.read_bytes(), REPORT)
        self.assertEqual((self.root / ".gitignore").read_text(), "/My Reports/site.md\n")

    def test_invalid_ignore_file_blocks_report(self):
        ignore = self.root / ".gitignore"
        ignore.symlink_to(self.root / ".ddev/config.yaml")
        with self.assertRaises(ValueError):
            WORKER["save_report"](self.root, "site", "review.md", REPORT)
        self.assertFalse((self.root / "review.md").exists())
        self.assertEqual(ignore.read_text(), "name: fixture\n")

    def test_overriding_nested_rule_blocks_unprotected_report(self):
        self.assertEqual(self.git("init", "-q"), 0)
        (self.root / "custom").mkdir()
        (self.root / "custom/.gitignore").write_text("!report.md\n")
        with self.assertRaises(ValueError):
            WORKER["save_report"](self.root, "site", "custom/report.md", REPORT)
        self.assertFalse((self.root / "custom/report.md").exists())

    def test_refuse_unsafe_paths_and_invalid_reports(self):
        (self.root / "alias").symlink_to(self.root.parent)
        for output in ("../escape", "/outside", "alias/report.md", "public", "Public/reviews/a.md"):
            with self.assertRaises(ValueError):
                WORKER["save_report"](self.root, "site", output, REPORT)
        with self.assertRaises(ValueError):
            WORKER["save_report"](self.root, "site", "empty.md", b"")
        with patch.dict(os.environ, {"DDEV_DOCROOT": "."}), self.assertRaises(ValueError):
            WORKER["save_report"](self.root, "site", ".", REPORT)
        self.assertFalse((self.root / "empty.md").exists())


if __name__ == "__main__":
    unittest.main()
