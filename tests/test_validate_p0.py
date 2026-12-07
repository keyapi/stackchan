"""Black-box regression checks for the offline P0 evidence validator."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "tools" / "validate_p0.py"


class P0ValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for relative in ("contracts", "tests/fixtures", "docs"):
            shutil.copytree(ROOT / relative, self.root / relative)
        shutil.copyfile(ROOT / "AGENT_HANDOFF.md", self.root / "AGENT_HANDOFF.md")

    def run_validator(self):
        return subprocess.run(
            [sys.executable, str(VALIDATOR), "--root", str(self.root)],
            capture_output=True, text=True, encoding="utf-8", timeout=20,
        )

    def mutate(self, relative, edit):
        path = self.root / relative
        data = json.loads(path.read_text(encoding="utf-8"))
        edit(data)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def assert_rejected(self, reason):
        result = self.run_validator()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL P0:", result.stderr)
        self.assertIn(reason, result.stderr)

    def test_complete_bundle_is_only_claimed_as_static_validation(self):
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("runtime/device behavior NOT VERIFIED", result.stdout)

    def test_missing_requirement_coverage_fails(self):
        self.mutate("tests/fixtures/p0/scenarios.json", lambda data: data.update(
            scenarios=[case for case in data["scenarios"] if "R11" not in case["requirements"]]
        ))
        self.assert_rejected("uncovered requirements")

    def test_mislabeled_negative_example_fails(self):
        def edit(data):
            next(case for case in data["schema_examples"] if case["id"] == "invalid-client-role")["valid"] = True
        self.mutate("tests/fixtures/p0/scenarios.json", edit)
        self.assert_rejected("schema example invalid-client-role")

    def test_duplicate_case_id_fails(self):
        def edit(data):
            data["scenarios"][1]["id"] = data["scenarios"][0]["id"]
        self.mutate("tests/fixtures/p0/scenarios.json", edit)
        self.assert_rejected("duplicate scenario ID")

    def test_floating_commit_fails(self):
        def edit(data):
            data["components"][0]["commit"] = "main"
        self.mutate("contracts/baseline.lock.json", edit)
        self.assert_rejected("commit must be 40 hex")

    def test_external_schema_ref_is_rejected_without_network(self):
        def edit(data):
            data["$defs"]["TurnInput"]["properties"]["utterance"] = {
                "$ref": "https://example.invalid/must-not-fetch"
            }
        self.mutate("contracts/family-assistant-v0.schema.json", edit)
        self.assert_rejected("external schema reference")

    def test_source_url_cannot_silently_move_to_other_host(self):
        def edit(data):
            item = data["components"][0]
            item["evidence_files"][0]["url"] = f"https://example.invalid/{item['commit']}/source"
        self.mutate("contracts/baseline.lock.json", edit)
        self.assert_rejected("source URL must match official pinned repository")

    def test_firmware_boundary_cannot_silently_change(self):
        def edit(data):
            data["components"][2]["version"] = "1.6.2"
        self.mutate("contracts/baseline.lock.json", edit)
        self.assert_rejected("firmware must stay 1.5.1")


if __name__ == "__main__":
    unittest.main()
