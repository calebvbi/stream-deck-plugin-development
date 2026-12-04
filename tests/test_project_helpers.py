import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "skills/stream-deck-plugin-development/scripts"


class ProjectHelperTests(unittest.TestCase):
    def test_selected_npm_workspace_uses_its_own_resolution(self):
        packages = {"": {"workspaces": ["plugins/*"]}, "node_modules/@elgato/streamdeck": {"version": "3.0.7"}}
        for name, version in (("scene", "3.0.7"), ("archive", "2.0.0"), ("independent", "1.0.0")):
            plugin = self.root / "plugins" / name
            bundle = plugin / f"com.example.{name}.sdPlugin"
            bundle.mkdir(parents=True)
            (bundle / "manifest.json").write_text('{"Actions":[]}', encoding="utf-8")
            (plugin / "package.json").write_text(json.dumps({"dependencies": {"@elgato/streamdeck": version}}), encoding="utf-8")
            if name != "independent":
                packages[f"plugins/{name}"] = {"name": name}
        packages["plugins/archive/node_modules/@elgato/streamdeck"] = {"version": "2.0.0"}
        (self.root / "package-lock.json").write_text(json.dumps({"lockfileVersion": 3, "packages": packages}), encoding="utf-8")
        for prefix, version in (("", "3.0.7"), ("plugins/archive", "2.0.0")):
            installed = self.root / prefix / "node_modules/@elgato/streamdeck"
            installed.mkdir(parents=True)
            (installed / "package.json").write_text(json.dumps({"version": version}), encoding="utf-8")
        for name, expected in (("scene", ["3.0.7"]), ("archive", ["2.0.0"]), ("independent", [])):
            with self.subTest(name=name):
                manifest = f"plugins/{name}/com.example.{name}.sdPlugin/manifest.json"
                report = self.report("inspect_project.py", "--project", self.root, "--manifest", manifest)
                self.assertEqual(report["sdk"]["locked_versions"], expected)
                self.assertEqual([lock["path"] for lock in report["package"]["lockfiles"]], ["package-lock.json"] if expected else [])
                self.assertEqual(report["sdk"]["installed_version"], "2.0.0" if name == "archive" else "3.0.7")

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.bundle = self.root / "com.example.fixture.sdPlugin"
        (self.bundle / "ui").mkdir(parents=True)
        (self.bundle / "shared").mkdir()
        (self.bundle / "shared/base.css").write_text("body {}", encoding="utf-8")
        manifest = {"UUID": "com.example.fixture", "Actions": [], "PropertyInspectorPath": "ui/view.html"}
        (self.bundle / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    def report(self, script, *args, expected_exit=0):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, expected_exit, result.stderr or result.stdout)
        return json.loads(result.stdout)

    def stylesheet(self, href, expected_exit):
        html = f'<link rel="stylesheet" href="{href}">'
        (self.bundle / "ui/view.html").write_text(html, encoding="utf-8")
        return self.report("bundle_self_containment.py", self.bundle, expected_exit=expected_exit)

    def test_node_runtime_macos_minimum(self):
        for node, platform, minimum, override, conflict in [
            ("24", "mac", "13", None, True),
            ("24", "mac", "13.4.1", "mac.js", True),
            ("26", "mac", "13.0", None, True),
            ("24", "mac", "13.5", None, False),
            ("26", "mac", "13.10", None, False),
            ("20", "mac", "13.0", None, False),
            ("24", "windows", "11", None, False),
            (None, "mac", "13.0", None, False),
            ("24", "mac", "13.0", "native-helper", False),
        ]:
            with self.subTest(node=node, platform=platform, minimum=minimum, override=override):
                manifest = {"CodePath": "main.js", "OS": [{"Platform": platform, "MinimumVersion": minimum}]}
                if node:
                    manifest["Nodejs"] = {"Version": node}
                if override:
                    manifest["CodePathMac"] = override
                (self.bundle / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
                result = self.report("inspect_project.py", "--project", self.root)
                issues = [f for f in result["findings"] if f["code"] == "node-macos-floor"]
                self.assertEqual(issues, [{
                    "code": "node-macos-floor", "state": "CONFLICT", "subject": f"Node.js {node} on macOS",
                    "declared_minimum": minimum, "required_minimum": "13.5",
                }] if conflict else [])

    def test_sibling_resource_is_inspected(self):
        report = self.stylesheet("../shared/base.css", 0)
        self.assertIn("shared/base.css", report["inspected_resources"])

    def test_outside_resource_is_rejected(self):
        (self.root / "outside.css").write_text("body {}", encoding="utf-8")
        report = self.stylesheet("../../outside.css", 1)
        self.assertEqual([item["code"] for item in report["findings"]], ["PATH_TRAVERSAL"])

    def test_sibling_resource_requires_exact_case(self):
        report = self.stylesheet("../Shared/base.css", 1)
        self.assertEqual([item["code"] for item in report["findings"]], ["CASE_MISMATCH"])

    def test_sibling_symlink_is_rejected(self):
        try:
            (self.bundle / "linked").symlink_to(self.bundle / "shared", target_is_directory=True)
        except OSError as error:
            if getattr(error, "winerror", None) == 1314:
                self.skipTest("Creating a symlink requires Windows Developer Mode or elevation")
            raise
        report = self.stylesheet("../linked/base.css", 1)
        self.assertEqual([item["code"] for item in report["findings"]], ["SYMLINK_RESOURCE"])

    def test_pnpm_version_evidence_before_and_after_install(self):
        package = {"dependencies": {"@elgato/streamdeck": "^3.0.0"}}
        (self.root / "package.json").write_text(json.dumps(package), encoding="utf-8")
        (self.root / "pnpm-lock.yaml").write_text("lockfileVersion: '9.0'\n", encoding="utf-8")
        report = self.report("inspect_project.py", "--project", self.root)
        self.assertEqual(report["sdk"]["version_resolution"], "UNVERIFIED")
        self.assertIn({"code": "unsupported-lockfile-sdk-resolution", "state": "UNVERIFIED",
                       "subject": "pnpm-lock.yaml"}, report["findings"])

        installed = self.root / "node_modules/@elgato/streamdeck"
        installed.mkdir(parents=True)
        (installed / "package.json").write_text('{"version":"3.0.7"}', encoding="utf-8")
        report = self.report("inspect_project.py", "--project", self.root)
        self.assertEqual(report["sdk"]["version_resolution"], "INSTALLED_PACKAGE")
        self.assertEqual(report["sdk"]["installed_version"], "3.0.7")
        self.assertEqual(report["sdk"]["locked_versions"], [])
        self.assertNotIn("unsupported-lockfile-sdk-resolution", [f["code"] for f in report["findings"]])

    def test_runtime_package_does_not_hide_the_project_sdk_or_build(self):
        (self.bundle / "package.json").write_text('{"dependencies":{"sharp":"^0.34.5"}}', encoding="utf-8")
        package = {"scripts": {"build": "rollup -c"}, "dependencies": {"@elgato/streamdeck": "^3.0.7"}}
        (self.root / "package.json").write_text(json.dumps(package), encoding="utf-8")

        report = self.report("inspect_project.py", "--project", self.root)
        self.assertEqual(report["package"]["path"], "package.json")
        self.assertEqual(report["package"]["scripts"], package["scripts"])
        self.assertEqual(report["sdk"]["declared_range"], "^3.0.7")

        standalone = self.report("inspect_project.py", "--project", self.bundle)
        self.assertEqual(standalone["package"]["path"], "package.json")
        self.assertEqual(standalone["package"]["scripts"], {})
        self.assertIsNone(standalone["sdk"]["declared_range"])

    def test_bundle_package_is_used_when_there_is_no_enclosing_package(self):
        (self.bundle / "package.json").write_text('{"name":"standalone"}', encoding="utf-8")
        report = self.report("inspect_project.py", "--project", self.root)
        self.assertEqual(report["package"]["path"], self.bundle.name + "/package.json")
        self.assertEqual(report["package"]["name"], "standalone")
