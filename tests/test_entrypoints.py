import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.validate_publication import tree_hash


INSPECTOR = Path(__file__).resolve().parents[1] / "skills/stream-deck-plugin-development/scripts/inspect_project.py"


class PublicationTests(unittest.TestCase):
    def test_hash_uses_case_sensitive_path_order_on_every_platform(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            expected = hashlib.sha256()
            for name in ("SKILL.md", "references/help.md"):
                path = root / name
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b"test")
                expected.update(name.encode() + b"\0" + hashlib.sha256(b"test").digest() + b"\0")
            self.assertEqual(tree_hash(root), expected.hexdigest())


class EntryPointTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.bundle = Path(tmp.name) / "com.example.fixture.sdPlugin"
        self.bundle.mkdir()
        for name in ("main.js", "mac.js", "win.js"):
            (self.bundle / name).write_text("", encoding="utf-8")

    def inspect(self, **fields):
        manifest = {"CodePath": "main.js", "Actions": [], **fields}
        (self.bundle / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        result = subprocess.run([sys.executable, str(INSPECTOR), "--project", str(self.bundle)],
                                capture_output=True, text=True, check=True)
        return json.loads(result.stdout)

    def run_checkout(self, *args):
        return subprocess.run([sys.executable, str(INSPECTOR), "--project", str(self.bundle.parent), *args],
                              capture_output=True, text=True)

    def test_choose_bundle_in_checkout_with_web_manifest(self):
        other = self.bundle.parent / "com.example.other.sdPlugin"
        other.mkdir()
        for bundle in (self.bundle, other):
            (bundle / "manifest.json").write_text(json.dumps({"UUID": bundle.stem}), encoding="utf-8")
        (self.bundle.parent / "manifest.json").write_text('{"name":"Web app"}', encoding="utf-8")
        ambiguous = self.run_checkout()
        self.assertEqual(ambiguous.returncode, 2)
        for bundle in (self.bundle, other):
            path = bundle.name + "/manifest.json"
            self.assertIn(path, ambiguous.stderr)
            selected = self.run_checkout("--manifest", path)
            self.assertEqual(selected.returncode, 0, selected.stderr)
            self.assertEqual(json.loads(selected.stdout)["manifest"]["plugin_uuid"], bundle.stem)
        wrong = self.run_checkout("--manifest", "manifest.json")
        self.assertEqual(wrong.returncode, 2)
        self.assertIn("*.sdPlugin/manifest.json", wrong.stderr)
        template = self.bundle.parent / "template.json"
        template.write_text('{"UUID":"com.example.template","Actions":[]}', encoding="utf-8")
        selected = self.run_checkout("--manifest", template.name)
        self.assertEqual(selected.returncode, 0, selected.stderr)
        self.assertEqual(json.loads(selected.stdout)["manifest"]["plugin_uuid"], "com.example.template")

    def test_broken_manifest_identifies_file_and_problem(self):
        for data, problem in [
            (b'\xff', "utf-8"),
            (b'{"Actions":null}', "Actions"),
            (b'{"OS":{}}', "OS"),
            (b'{"Actions":[false]}', "Actions[0]"),
            (b'{"OS":["windows"]}', "OS[0]"),
            (b'{"Actions":[{"Controllers":"Encoder"}]}', "Actions[0].Controllers"),
            (b'{"Actions":[{"Controllers":[1]}]}', "Actions[0].Controllers[0]"),
        ]:
            with self.subTest(data=data):
                (self.bundle / "manifest.json").write_bytes(data)
                result = self.run_checkout()
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertIn("manifest.json", result.stderr)
                self.assertIn(problem, result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_shared_and_platform_files(self):
        for overrides, expected in [
            ({}, {}),
            ({"CodePathWin": "win.js"}, {"windows": {"path": "win.js", "exists": True}}),
            ({"CodePathWin": "win.js", "CodePathMac": "mac.js"},
             {"windows": {"path": "win.js", "exists": True}, "mac": {"path": "mac.js", "exists": True}}),
        ]:
            with self.subTest(overrides=overrides):
                report = self.inspect(**overrides)
                self.assertEqual(report["manifest"]["code_path"], {"path": "main.js", "exists": True})
                self.assertEqual(report["manifest"]["platform_code_paths"], expected)
                self.assertFalse(any(f["state"] == "CONFLICT" for f in report["findings"]))

    def test_missing_platform_file_with_valid_shared_entry(self):
        for field, platform in [("CodePathWin", "windows"), ("CodePathMac", "mac")]:
            with self.subTest(field=field):
                report = self.inspect(**{field: "missing.js"})
                self.assertIn({"code": "missing-code-file", "state": "CONFLICT", "subject": "missing.js"},
                              report["findings"])
                self.assertFalse(report["manifest"]["platform_code_paths"][platform]["exists"])

    def test_invalid_declaration_identifies_field(self):
        report = self.inspect(CodePathWin="", CodePathMac="../mac.js")
        self.assertIn({"code": "missing-code-path", "state": "CONFLICT", "subject": "manifest.CodePathWin"},
                      report["findings"])
        self.assertIn({"code": "outside-bundle-path", "state": "CONFLICT", "subject": "manifest.CodePathMac"},
                      report["findings"])

    def test_windows_minimum_uses_nt_version(self):
        for minimum in ("11", "11.0", "10", "10.0.22000"):
            with self.subTest(minimum=minimum):
                report = self.inspect(OS=[
                    {"Platform": "mac", "MinimumVersion": "11.0"},
                    {"Platform": "windows", "MinimumVersion": minimum},
                ])
                risks = [f for f in report["findings"] if f["code"] == "windows-11-os-floor"]
                if minimum in ("10", "10.0.22000"):
                    self.assertFalse(risks)
                    continue
                self.assertEqual(len(risks), 1)
                self.assertEqual(risks[0]["state"], "UNVERIFIED")
                self.assertEqual(risks[0]["declared_minimum"], minimum)
                self.assertIn("NT 10.0", risks[0]["message"])
