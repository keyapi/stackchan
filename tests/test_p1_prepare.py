"""Offline checks for the P1 configuration and startup gate (no vendor imports)."""

import copy
import importlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import subprocess

import yaml


def preparation():
    try:
        return importlib.import_module("tools.p1_prepare")
    except ModuleNotFoundError:
        raise AssertionError("P1 preparation tool is not implemented") from None


def defaults():
    return {
        "selected_module": {"Memory": "mem0ai", "Intent": "function_call"},
        "ASR": {"FunASR": {"type": "fun_local", "model_dir": "models/SenseVoiceSmall"}},
        "VAD": {"SileroVAD": {"type": "silero", "model_dir": "models/snakers4_silero-vad"}},
        "TTS": {"EdgeTTS": {"type": "edge", "voice": "zh-CN-XiaoxiaoNeural"}},
        "plugins": {"web_search": {"api_key": "upstream-public-example"}},
        "LLM": {"BadDefault": {"type": "agent"}},
        "Intent": {"function_call": {"functions": ["web_search"]}},
        "server": {"port": 8000, "http_port": 8003},
        "manager-api": {"url": "https://example.invalid/config"},
    }


SETTINGS = {
    "lan_ip": "192.168.50.10",
    "llm_base_url": "https://llm.example.org/v1",
    "llm_model": "synthetic-model",
    "llm_api_key": "synthetic-key-not-a-secret",
}


class P1PreparationTests(unittest.TestCase):
    def test_offline_git_export_and_runtime_mount_checks(self):
        tool = preparation()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "upstream"
            app = source / "main/xiaozhi-server"
            (app / "config").mkdir(parents=True)
            (app / "config.yaml").write_text(json.dumps(defaults()), encoding="utf-8")
            (app / "config/marker.py").write_text("# synthetic; never imported", encoding="utf-8")
            (app / "app.py").write_text("raise RuntimeError('must not execute')", encoding="utf-8")
            for args in (["init", "-q"], ["add", "."], ["-c", "user.name=P1 Test", "-c", "user.email=p1@example.invalid", "commit", "-qm", "fixture"]):
                subprocess.run(["git", "-C", str(source), *args], check=True, capture_output=True)
            revision = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
            (app / ".env").write_text("PRIVATE_SYNTHETIC_FILE", encoding="utf-8")
            (root / "contracts").mkdir()
            (root / "contracts/baseline.lock.json").write_text(json.dumps({"components": [{
                "commit": revision, "evidence_files": [{"path": "main/xiaozhi-server/config.yaml", "sha256": tool.sha256(app / "config.yaml")}]
            }]}), encoding="utf-8")
            settings = root / "settings.json"
            settings.write_text(json.dumps(SETTINGS), encoding="utf-8")
            bundle = root / "bundle"
            with mock.patch.object(tool, "ROOT", root), mock.patch.object(tool, "SOURCE_COMMIT", revision):
                with mock.patch.object(tool.subprocess, "check_output", wraps=subprocess.check_output) as reads:
                    tool.prepare_bundle(source, settings, bundle)
                for call in reads.call_args_list:
                    self.assertIn("protocol.allow=never", call.args[0])
                    self.assertEqual(call.kwargs["env"]["GIT_NO_LAZY_FETCH"], "1")
                tool.check_bundle(bundle)
                self.assertFalse((bundle / "build/app/.env").exists())
                self.assertNotIn(SETTINGS["llm_api_key"], (bundle / "build/app/config.yaml").read_text(encoding="utf-8"))
                with self.assertRaises(ValueError):
                    tool.prepare_bundle(source, settings, bundle)
                exported = bundle / "build/app"
                (exported / "data/bin").mkdir(parents=True)
                for name in ("config.yaml", "data/.config.yaml"):
                    (exported / name).write_bytes((bundle / "runtime/config.json").read_bytes())
                tool.check_runtime(bundle / "runtime", exported, bundle / "build/source.json")

    def test_compose_has_one_service_and_readonly_guards(self):
        config = yaml.safe_load(Path("deploy/voice/compose.yaml").read_text(encoding="utf-8"))
        self.assertEqual(set(config["services"]), {"voice"})
        voice = config["services"]["voice"]
        self.assertTrue(voice["read_only"])
        self.assertEqual(voice["cap_drop"], ["ALL"])
        self.assertEqual(voice["restart"], "no")
        self.assertTrue(all(item["read_only"] and not item["bind"]["create_host_path"] for item in voice["volumes"]))
        self.assertTrue(all("127.0.0.1" in port for port in voice["ports"]))
        baseline = json.loads(Path("contracts/baseline.lock.json").read_text(encoding="utf-8"))
        digest = baseline["components"][0]["image_candidate"]["index_digest"]
        self.assertIn("@" + digest, Path("deploy/voice/Dockerfile").read_text(encoding="utf-8"))

    def test_compile_removes_upstream_active_features(self):
        tool = preparation()
        original = defaults()
        result = tool.make_config(original, SETTINGS, "s" * 48)
        tool.validate_config(result, SETTINGS["lan_ip"])
        self.assertEqual(original, defaults())
        self.assertEqual(result["selected_module"]["Intent"], "nointent")
        self.assertEqual(result["plugins"], {})
        self.assertEqual(result["Memory"], {"nomem": {"type": "nomem"}})
        self.assertEqual(result["manager-api"]["url"], "")
        self.assertEqual(result["context_providers"], [])

    def test_settings_cannot_inject_capabilities(self):
        with self.assertRaises(ValueError):
            preparation().make_config(defaults(), dict(SETTINGS, plugins={"web_search": {}}), "s" * 48)

    def test_placeholder_settings_fail_before_output(self):
        data = json.loads(Path("deploy/voice/settings.example.json").read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            preparation().make_config(defaults(), data, "s" * 48)

    def test_reenabled_features_fail_preflight(self):
        tool = preparation()
        base = tool.make_config(defaults(), SETTINGS, "s" * 48)
        mutations = [
            lambda c: c["selected_module"].update(Intent="function_call"),
            lambda c: c.update(plugins={"web_search": {}}),
            lambda c: c["manager-api"].update(url="https://example.invalid/config"),
            lambda c: c.update(mcp_endpoint="ws://example.invalid/mcp/"),
            lambda c: c["selected_module"].update(Memory="mem0ai"),
            lambda c: c.update(context_providers=[{"url": "https://example.invalid"}]),
            lambda c: c["ASR"]["FunASR"].update(type="fun_server"),
            lambda c: c["TTS"]["EdgeTTS"].update(type="hermes"),
        ]
        for edit in mutations:
            with self.subTest(edit=edit):
                changed = copy.deepcopy(base)
                edit(changed)
                with self.assertRaises(ValueError):
                    tool.validate_config(changed, SETTINGS["lan_ip"])

    def test_firmware_directory_rejects_even_hidden_entries(self):
        tool = preparation()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            tool.ensure_no_firmware(path)
            (path / ".hidden.bin").write_bytes(b"synthetic-not-firmware")
            with self.assertRaises(ValueError):
                tool.ensure_no_firmware(path)

    def test_model_inventory_detects_changed_assets(self):
        tool = preparation()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            for name in tool.REQUIRED_MODELS:
                target = path / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"synthetic-test-asset")
            tool.lock_models(path, "synthetic fixtures only; not usable inference assets")
            tool.verify_models(path)
            (path / tool.REQUIRED_MODELS[0]).write_bytes(b"corrupted")
            with self.assertRaises(ValueError):
                tool.verify_models(path)

    def test_source_inventory_rejects_injected_files(self):
        tool = preparation()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "app.py").write_text("# synthetic", encoding="utf-8")
            manifest = {"app.py": tool.sha256(path / "app.py")}
            tool.check_tree(path, manifest)
            (path / "injected.py").write_text("# never executed", encoding="utf-8")
            with self.assertRaises(ValueError):
                tool.check_tree(path, manifest)


if __name__ == "__main__":
    unittest.main()
