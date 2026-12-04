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
