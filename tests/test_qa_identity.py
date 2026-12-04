import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


HELPER = Path(__file__).resolve().parents[1] / "skills/stream-deck-plugin-development/scripts/qa_matrix.py"


class QaIdentityTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.uuid = "com.elgato.hello-world"
        self.source = self.root / (self.uuid + ".sdPlugin")
        self.source.mkdir()
        (self.source / "bin").mkdir()
        (self.source / "bin/plugin.js").write_bytes(b"original build")
        self.manifest = self.source / "manifest.json"
        self.metadata = {
            "UUID": self.uuid, "Version": "0.1.0.0",
            "CodePath": "bin/plugin.js",
            "Nodejs": {"Version": "24", "Debug": "enabled"},
            "Actions": [{"UUID": self.uuid + ".hello", "Name": "Hello"}],
        }
        self.manifest.write_text(json.dumps(self.metadata, indent=2), encoding="utf-8")
        self.package = self.root / "candidate.streamDeckPlugin"
        self.installed = self.root / "installed" / self.source.name
        self.matrix = self.root / "matrix.json"
        with ZipFile(self.package, "w") as archive:
            packed = {**self.metadata, "Nodejs": {"Version": "24"}}
            archive.writestr(self.source.name + "/manifest.json", json.dumps(packed))
            archive.writestr(self.source.name + "/bin/plugin.js", "original build")
            archive.extractall(self.installed.parent)

    def test_release_rechecks_built_files_even_when_manifest_is_unchanged(self):
        self.lock()
        self.assertEqual(self.validate("--require-release").returncode, 0)
        (self.source / "bin/plugin.js").write_bytes(b"modified build")
        self.rejects_release("built file differs")

    def test_release_requires_packaged_assets_but_allows_build_only_files(self):
        (self.source / "debug.map").write_bytes(b"excluded")
        asset = self.source / "de.json"
        asset.write_bytes(b"{}")
        with ZipFile(self.package, "a") as archive:
            archive.write(asset, self.source.name + "/de.json")
        shutil.copyfile(asset, self.installed / "de.json")
        self.lock()
        self.assertEqual(self.validate("--require-release").returncode, 0)
        asset.unlink()
        self.rejects_release("built file differs from the candidate package: de.json")

    def test_release_gate_requires_a_text_observation(self):
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        for value in (None, False, [], {}):
            with self.subTest(value=value):
                data["release_gates"]["package"]["evidence"] = value
                self.matrix.write_text(json.dumps(data), encoding="utf-8")
                self.rejects_release("release gate package requires evidence")

    def test_release_in_a_checkout_with_an_accented_name(self):
        folder = self.root / "café"
        folder.mkdir()
        self.source = self.source.rename(folder / self.source.name)
        self.manifest = self.source / "manifest.json"
        self.lock()
        result = self.validate("--require-release")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unreadable_git_index_is_not_a_clean_build(self):
        self.lock()
        (self.source / ".git/index").write_bytes(b"broken")
        output = self.root / "investigation.json"
        result = self.cli("init", "--manifest", self.manifest, "--output", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        status = json.loads(output.read_text(encoding="utf-8"))["candidate"]["git_dirty_at_init"]
        self.assertIsNone(status)
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        data["candidate"]["git_dirty_at_init"] = status
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        self.rejects_release("clean worktree was not confirmed")

    def cli(self, *args):
        return subprocess.run([sys.executable, str(HELPER), *args], capture_output=True, text=True)

    def lock(self, *init_args):
        git = ["git", "-C", str(self.manifest.parent)]
        subprocess.run([*git, "init"], check=True, capture_output=True)
        subprocess.run([*git, "add", "--force", "."], check=True, capture_output=True)
        subprocess.run(
            [*git, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
             "commit", "--allow-empty", "-m", "fixture"],
            check=True, capture_output=True,
        )
        result = self.cli(
            "init", "--manifest", self.manifest, "--package", self.package,
            "--installed-manifest", self.installed / "manifest.json", "--output", self.matrix,
            "--controlled-system", "fixture", "--stream-deck-version", "7.6", "--profile", "fixture",
            *init_args,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        timestamp = data["created_at"]
        data["candidate"]["runtime_restart_timestamp"] = timestamp
        data["profile_restore"]["restored"] = True
        evidence_dir = self.root / "evidence"
        evidence_dir.mkdir()
        row_artifact = evidence_dir / "row-runtime.txt"
        row_artifact.write_text("locally captured runtime receipt", encoding="utf-8")
        for row in data["rows"]:
            row["verdict"] = "PASS"
            row["trigger_timestamp"] = timestamp
            for field in ("trigger_received", "plugin_outcome", "target_before", "target_after", "surface_after"):
                row["evidence"][field] = "fixture"
            row["evidence"]["artifacts"] = ["evidence/row-runtime.txt"]
        for name, gate in data["release_gates"].items():
            artifact = evidence_dir / f"gate-{name}.txt"
            artifact.write_text(f"locally captured {name} receipt", encoding="utf-8")
            gate.update(
                state="PASS",
                evidence="fixture",
                artifacts=[f"evidence/gate-{name}.txt"],
            )
        self.matrix.write_text(json.dumps(data), encoding="utf-8")

    def validate(self, *flags):
        return self.cli("validate", "--matrix", self.matrix, "--manifest", self.manifest, *flags)

    def rejects_release(self, reason):
        result = self.validate("--require-release")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(reason, result.stderr)

    def test_rejects_wrong_uuid_with_same_version(self):
        wrong = {**self.metadata, "UUID": "com.elgato.lightsout"}
        (self.installed / "manifest.json").write_text(json.dumps(wrong), encoding="utf-8")
        self.lock()
        self.rejects_release("installed plugin UUID differs")

    def test_source_bundle_cannot_stand_in_for_installed_bundle(self):
        self.manifest = self.installed / "manifest.json"
        self.lock()
        self.assertEqual(self.validate("--require-complete").returncode, 0)
        self.rejects_release("same bundle directory")

    def test_release_rechecks_source_and_installation_are_separate(self):
        self.manifest.write_bytes((self.installed / "manifest.json").read_bytes())
        self.lock()
        self.manifest = self.installed / "manifest.json"
        self.rejects_release("same bundle directory")

    def test_release_follows_current_target_of_installed_directory_link(self):
        alias = self.root / "installed-plugin"

        def link_to(target):
            if os.name == "nt":
                subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(alias), str(target)],
                               check=True, capture_output=True)
            else:
                alias.symlink_to(target, target_is_directory=True)

        self.manifest.write_bytes((self.installed / "manifest.json").read_bytes())
        link_to(self.installed)
        self.installed = alias
        self.lock()
        self.assertEqual(self.validate("--require-release").returncode, 0)
        alias.rename(self.root / "previous-link")
        link_to(self.source)
        self.rejects_release("same bundle directory")

    def test_validate_and_render_matrix_saved_by_windows_powershell(self):
        self.lock()
        original = self.matrix.read_text(encoding="utf-8")
        for encoding in ("utf-8-sig", "utf-16"):
            with self.subTest(encoding=encoding):
                self.matrix.write_text(original, encoding=encoding)
                validation = self.validate("--require-release")
                self.assertEqual(validation.returncode, 0, validation.stderr)
                report = self.root / f"{encoding}.html"
                rendered = self.cli("render", "--matrix", self.matrix, "--output", report)
                self.assertEqual(rendered.returncode, 0, rendered.stderr)
                self.assertIn(self.uuid, report.read_text(encoding="utf-8"))

    def test_matching_package_allows_cli_manifest_transform_and_runtime_logs(self):
        (self.installed / "logs").mkdir()
        (self.installed / "logs/plugin.log").write_text("startup", encoding="utf-8")
        self.lock()
        result = self.validate("--require-release")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_release_rejects_placeholder_commit(self):
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        data["candidate"]["git_sha"] = "fixture"
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        self.rejects_release("full 40- or 64-character hexadecimal commit")

    def test_release_rejects_placeholder_runtime_timestamp(self):
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        data["candidate"]["runtime_restart_timestamp"] = "fixture"
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        self.rejects_release("runtime_restart_timestamp must be an ISO 8601 timestamp")

    def test_release_rejects_placeholder_trigger_timestamp(self):
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        data["rows"][0]["trigger_timestamp"] = "fixture"
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        self.rejects_release("PASS requires an ISO 8601 trigger_timestamp")

    def test_release_requires_accessible_row_artifact(self):
        self.lock()
        (self.root / "evidence/row-runtime.txt").unlink()
        self.rejects_release("row 1 Hello [primary] artifact 1 is not accessible")

    def test_release_requires_accessible_gate_artifact(self):
        self.lock()
        (self.root / "evidence/gate-ci_release.txt").unlink()
        self.rejects_release("release gate ci_release artifact 1 is not accessible")

    def test_relative_artifacts_resolve_from_matrix_directory(self):
        self.lock()
        result = self.validate("--require-release")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_release_requires_package_and_installed_runtime_passes(self):
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        for name in ("package", "installed_runtime", "physical_hardware"):
            data["release_gates"][name]["state"] = "NOT_APPLICABLE"
            self.matrix.write_text(json.dumps(data), encoding="utf-8")
            with self.subTest(gate=name):
                self.assertEqual(self.validate("--require-complete").returncode, 0)
                if name == "physical_hardware":
                    result = self.validate("--require-release")
                    self.assertEqual(result.returncode, 0, result.stderr)
                else:
                    self.rejects_release(f"release gate {name} requires PASS")
            data["release_gates"][name]["state"] = "PASS"

    def test_string_false_cannot_skip_target_before(self):
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        row = data["rows"][0]
        row["expected_no_target_mutation"] = "false"
        row["evidence"]["target_before"] = ""
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        self.rejects_release("expected_no_target_mutation must be a boolean")
        row["expected_no_target_mutation"] = True
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        result = self.validate("--require-release")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_empty_selected_controller_is_valid_inventory_but_not_a_release(self):
        self.lock("--controller", "Encoder")
        self.assertEqual(self.validate().returncode, 0)
        self.assertEqual(self.validate("--require-complete").returncode, 0)
        self.rejects_release("no manifest actions for selected controllers: Encoder")

    def test_profile_only_action_is_part_of_release_inventory(self):
        self.metadata["Actions"].append({
            "Name": "Back", "UUID": self.uuid + ".back", "VisibleInActionsList": False,
        })
        manifest = json.dumps(self.metadata)
        self.manifest.write_text(manifest, encoding="utf-8")
        (self.installed / "manifest.json").write_text(manifest, encoding="utf-8")
        with ZipFile(self.package, "w") as archive:
            archive.writestr(self.source.name + "/manifest.json", manifest)
            archive.writestr(self.source.name + "/bin/plugin.js", "original build")
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        self.assertEqual([row["action_name"] for row in data["rows"]], ["Hello", "Back"])
        self.assertEqual(self.validate("--require-release").returncode, 0)
        data["candidate"]["include_hidden"] = False
        data["rows"].pop()
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(self.validate("--require-complete").returncode, 0)
        self.rejects_release("hidden actions")

    def test_empty_capture_is_not_release_evidence(self):
        self.lock()
        (self.root / "evidence/row-runtime.txt").write_bytes(b"")
        self.rejects_release("artifact 1 is empty")

    def test_text_false_cannot_confirm_profile_restoration(self):
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        data["profile_restore"]["restored"] = "false"
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        self.rejects_release("profile restoration is not confirmed")

    def test_all_not_applicable_rows_can_close_investigation_but_not_release(self):
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        for row in data["rows"]:
            row["verdict"] = "NOT_APPLICABLE"
            row["expected_behavior"] = "Retired by the current requirement"
            row["evidence"]["notes"] = "Disposition recorded in the requirement receipt"
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(self.validate("--require-complete").returncode, 0)
        self.rejects_release("requires at least one PASS row for the selected controllers")

    def test_release_binds_commit_to_manifest_repository_head(self):
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        self.assertEqual(self.validate("--require-release").returncode, 0)
        (self.source / ".git").rename(self.root / "saved-repository")
        self.rejects_release("cannot verify the recorded Git checkout")
        data["candidate"]["repo_root"] = ""
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        self.rejects_release("cannot verify the recorded Git checkout")
        (self.root / "saved-repository").rename(self.source / ".git")
        data["candidate"]["repo_root"] = str(self.source)
        data["candidate"]["git_sha"] = "f" * 40
        self.matrix.write_text(json.dumps(data), encoding="utf-8")
        self.rejects_release("differs from the manifest repository HEAD")

    def test_same_manifest_different_code_at_init(self):
        entry = self.installed / "bin/plugin.js"
        entry.write_text("other build", encoding="utf-8")
        self.lock()
        entry.write_text("original build", encoding="utf-8")
        self.rejects_release("bin/plugin.js")

    def test_installed_code_changed_after_init(self):
        self.lock()
        (self.installed / "bin/plugin.js").write_text("other build", encoding="utf-8")
        self.rejects_release("bin/plugin.js")

    def test_incomplete_package_matching_installation_cannot_certify(self):
        for field, path in (("CodePath", None), ("CodePath", "empty.js"),
                            ("CodePathWin", "missing.exe"), ("CodePathMac", "missing"),
                            ("PropertyInspectorPath", "missing.html")):
            with self.subTest(field=field, path=path):
                metadata = dict(self.metadata)
                if path is None:
                    del metadata[field]
                elif field == "PropertyInspectorPath":
                    metadata["Actions"] = [{**metadata["Actions"][0], field: path}]
                else:
                    metadata[field] = path
                manifest = json.dumps(metadata)
                self.manifest.write_text(manifest, encoding="utf-8")
                with ZipFile(self.package, "w") as archive:
                    archive.writestr(self.source.name + "/manifest.json", manifest)
                    archive.writestr(self.source.name + "/bin/plugin.js", "original build")
                    (self.source / "empty.js").touch()
                    archive.writestr(self.source.name + "/empty.js", "")
                    archive.extractall(self.installed.parent)
                self.lock()
                self.assertEqual(self.validate("--require-complete").returncode, 0)
                self.rejects_release(field)
                self.matrix.unlink()
                shutil.rmtree(self.root / "evidence")

    def test_windows_manifest_paths_match_portable_zip_entries(self):
        for platforms, field, accepted in (
            (["windows"], "CodePath", True),
            (["windows", "mac"], "CodePathWin", True),
            (["windows", "mac"], "CodePath", False),
            (["windows", "mac"], "CodePathMac", False),
        ):
            with self.subTest(platforms=platforms, field=field):
                metadata = {
                    **self.metadata, field: r"bin\plugin.js",
                    "OS": [{"Platform": name} for name in platforms],
                }
                if platforms == ["windows"]:
                    metadata["Actions"] = [{**metadata["Actions"][0], "PropertyInspectorPath": r"ui\index.html"}]
                manifest = json.dumps(metadata)
                self.manifest.write_text(manifest, encoding="utf-8")
                with ZipFile(self.package, "w") as archive:
                    archive.writestr(self.source.name + "/manifest.json", manifest)
                    archive.writestr(self.source.name + "/bin/plugin.js", "original build")
                    (self.source / "ui").mkdir(exist_ok=True)
                    (self.source / "ui/index.html").write_bytes(b"<html></html>")
                    archive.writestr(self.source.name + "/ui/index.html", "<html></html>")
                    archive.extractall(self.installed.parent)
                self.lock()
                result = self.validate("--require-release")
                self.matrix.unlink()
                shutil.rmtree(self.root / "evidence")
                if accepted:
                    self.assertEqual(result.returncode, 0, result.stderr)
                else:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(field, result.stderr)

    def test_extra_installed_module_blocks_release(self):
        (self.installed / "bin/old-module.js").write_text("previous build", encoding="utf-8")
        self.lock()
        self.rejects_release("bin/old-module.js")

    def test_package_changed_after_init(self):
        self.lock()
        with ZipFile(self.package, "a") as archive:
            archive.comment = b"replacement archive"
        self.rejects_release("package hash differs")

    def test_source_actions_differ_from_package(self):
        self.metadata["Actions"][0]["UUID"] = self.uuid + ".other"
        self.manifest.write_text(json.dumps(self.metadata), encoding="utf-8")
        self.lock()
        self.rejects_release("candidate manifest differs")

    def test_uninspectable_package_allows_inventory_only(self):
        self.package.write_bytes(b"uninspectable fixture")
        self.lock()
        self.assertEqual(self.validate().returncode, 0)
        self.rejects_release("cannot verify")

    def test_archive_without_manifest_cannot_certify(self):
        with ZipFile(self.package, "w") as archive:
            archive.writestr(self.source.name + "/bin/plugin.js", "original build")
        self.lock()
        self.rejects_release("manifest.json")

    def test_v1_v2_archived_matrix_can_close_investigation_but_needs_new_release_evidence(self):
        self.lock()
        data = json.loads(self.matrix.read_text(encoding="utf-8"))
        del data["candidate"]["installation_check"]
        del data["candidate"]["installed_plugin_uuid"]
        shutil.rmtree(self.installed)
        self.package.unlink()
        for schema_version in (1, 2):
            with self.subTest(schema_version=schema_version):
                data["schema_version"] = schema_version
                self.matrix.write_text(json.dumps(data), encoding="utf-8")
                result = self.validate("--require-complete")
                self.assertEqual(result.returncode, 0, result.stderr)
        self.rejects_release("new matrix")
