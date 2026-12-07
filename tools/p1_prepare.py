"""Offline P1 bundle preparation and checks; no server-start subcommand."""

import argparse
import copy
import hashlib
import io
import ipaddress
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tarfile
from urllib.parse import urlsplit

import yaml


ROOT = Path(__file__).resolve().parents[1]
SOURCE_COMMIT = "40959930187bc8de738ce240eda635981332f70e"
SOURCE_PREFIX = "main/xiaozhi-server/"
PROMPT_TEMPLATE = "{{ base_prompt }}\n"
REQUIRED_MODELS = (
    "SenseVoiceSmall/model.pt",
    "SenseVoiceSmall/config.yaml",
    "snakers4_silero-vad/src/silero_vad/data/silero_vad.onnx",
)
PRIVATE_NETS = tuple(ipaddress.ip_network(value) for value in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def write_json(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def lan_ipv4(value):
    address = ipaddress.ip_address(value)
    require(isinstance(address, ipaddress.IPv4Address) and any(address in net for net in PRIVATE_NETS),
            "lan_ip must be a literal RFC1918 IPv4 address")
    return str(address)


def make_config(defaults, settings, auth_key):
    require(set(settings) == {"lan_ip", "llm_base_url", "llm_model", "llm_api_key"}, "unexpected settings fields")
    ip = lan_ipv4(settings["lan_ip"])
    require(all(isinstance(value, str) and value and "__" not in value for value in settings.values()), "unfilled settings")
    endpoint = urlsplit(settings["llm_base_url"])
    require(endpoint.scheme == "https" and endpoint.hostname and not endpoint.hostname.endswith(".invalid")
            and not endpoint.username and not endpoint.password and not endpoint.query and not endpoint.fragment,
            "LLM URL must be an explicit HTTPS API endpoint without credentials/query")
    require(len(settings["llm_api_key"]) >= 8 and len(auth_key) >= 32, "credential placeholder or invalid auth key")
    config = copy.deepcopy(defaults)
    config["selected_module"] = {"VAD": "SileroVAD", "ASR": "FunASR", "LLM": "P1LLM", "TTS": "EdgeTTS",
                                 "Memory": "nomem", "Intent": "nointent", "VLLM": None}
    for category, provider in (("ASR", "FunASR"), ("VAD", "SileroVAD"), ("TTS", "EdgeTTS")):
        config[category] = {provider: copy.deepcopy(defaults[category][provider])}
    config["ASR"]["FunASR"].update(language="zh", output_dir="tmp/")
    config["TTS"]["EdgeTTS"].update(voice="zh-CN-XiaoxiaoNeural", output_dir="tmp/")
    config["LLM"] = {"P1LLM": {"type": "openai", "base_url": settings["llm_base_url"],
        "model_name": settings["llm_model"], "api_key": settings["llm_api_key"], "max_tokens": 120,
        "temperature": 0.3, "timeout": {"pool": 1, "connect": 3, "write": 3, "read": 8}}}
    config.update(VLLM={}, Memory={"nomem": {"type": "nomem"}}, Intent={"nointent": {"type": "nointent"}},
        plugins={}, context_providers=[], mcp_endpoint=None, mcp_forward_speaker=False,
        voiceprint={"url": "", "speakers": []}, summaryMemory=None, read_config_from_api=False,
        chat_history_conf=0, delete_audio=True, enable_greeting=False, enable_wakeup_words_response_cache=False,
        end_prompt={"enable": False, "prompt": ""}, tool_call_timeout=2,
        prompt_template="config/p1-prompt.txt",
        prompt="你是客厅家庭助理的公共语音测试会话。用简短自然的中文回答，通常一两句。"
               "当前不能联网查询、不能使用工具、不能访问或保存家庭记录、不能委派任务。"
               "实时事实不知道就说明不知道，模糊请求只问一个必要问题。不要编造查询或执行结果。")
    config["manager-api"] = {"url": "", "secret": ""}
    config["server"].update(ip="0.0.0.0", port=8000, http_port=8003, websocket=f"ws://{ip}:8000/xiaozhi/v1/",
        vision_explain="", mqtt_gateway=None, udp_gateway=None, mqtt_signature_key=None, auth_key=auth_key,
        auth={"enabled": True, "allowed_devices": []}, timezone_offset=8)
    config.setdefault("log", {}).update(log_level="WARNING", log_dir="tmp", data_dir="data")
    validate_config(config, ip)
    return config


def validate_config(config, ip):
    ip = lan_ipv4(ip)
    require(config["selected_module"] == {"VAD": "SileroVAD", "ASR": "FunASR", "LLM": "P1LLM", "TTS": "EdgeTTS",
        "Memory": "nomem", "Intent": "nointent", "VLLM": None}, "P1 selected modules changed")
    require(config["Intent"] == {"nointent": {"type": "nointent"}} and config["plugins"] == {}, "P1 tools must be absent")
    require(config["Memory"] == {"nomem": {"type": "nomem"}} and config["summaryMemory"] is None, "memory must stay disabled")
    require(config["manager-api"] == {"url": "", "secret": ""} and config["read_config_from_api"] is False, "remote config forbidden")
    require(config["context_providers"] == [] and config["mcp_endpoint"] is None and config["VLLM"] == {}, "external context/MCP/vision forbidden")
    require(config["voiceprint"] == {"url": "", "speakers": []} and config["mcp_forward_speaker"] is False, "identity enrichment forbidden")
    require(config["prompt_template"] == "config/p1-prompt.txt", "unexpected prompt template")
    server = config["server"]
    require(server["websocket"] == f"ws://{ip}:8000/xiaozhi/v1/" and server["port"] == 8000 and server["http_port"] == 8003, "wrong advertised route/ports")
    require(server["mqtt_gateway"] is None and server["udp_gateway"] is None and server["vision_explain"] == "", "unexpected alternate route")
    require(server["auth"] == {"enabled": True, "allowed_devices": []} and len(server["auth_key"]) >= 32, "invalid device token configuration")
    require(config["delete_audio"] is True and config["chat_history_conf"] == 0, "recording/reporting enabled")
    for category, provider in (("ASR", "FunASR"), ("VAD", "SileroVAD"), ("TTS", "EdgeTTS"), ("LLM", "P1LLM")):
        require(set(config[category]) == {provider}, "unexpected additional provider")
    require(config["ASR"]["FunASR"]["model_dir"] == "models/SenseVoiceSmall" and
            config["VAD"]["SileroVAD"]["model_dir"] == "models/snakers4_silero-vad", "model path drift")
    require(config["LLM"]["P1LLM"]["type"] == "openai", "LLM must be plain chat adapter")
    require(config["ASR"]["FunASR"]["type"] == "fun_local" and config["VAD"]["SileroVAD"]["type"] == "silero"
            and config["TTS"]["EdgeTTS"]["type"] == "edge", "voice provider type drift")


def ensure_no_firmware(path):
    path = Path(path)
    require(path.is_dir() and not path.is_symlink() and not any(path.iterdir()), "firmware directory must exist and be completely empty")


def file_inventory(root, ignored=()):
    root = Path(root)
    require(root.is_dir() and not root.is_symlink(), "invalid inventory root")
    result = {}
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if relative.parts[0] in ignored:
            continue
        require(not path.is_symlink(), "symlinks not allowed in prepared assets")
        if path.is_file():
            result[relative.as_posix()] = sha256(path)
    return result


def check_tree(root, expected, runtime=False):
    actual = file_inventory(root, ("data", "tmp", "models") if runtime else ())
    expected = dict(expected)
    if runtime:
        actual.pop("config.yaml", None)
        expected = {name: digest for name, digest in expected.items() if name.split("/")[0] not in ("data", "tmp", "models")}
        expected.pop("config.yaml", None)
    require(actual == expected, "source file inventory mismatch")


def lock_models(path, source_note):
    path = Path(path)
    require(isinstance(source_note, str) and source_note.strip(), "model source/revision note required")
    require(not (path / ".p1-models.json").exists(), "model inventory already exists; do not overwrite")
    files = file_inventory(path)
    require(all(name in files for name in REQUIRED_MODELS), "required model assets missing")
    write_json(path / ".p1-models.json", {"source_note": source_note, "files": files})


def verify_models(path):
    path = Path(path)
    manifest = read_json(path / ".p1-models.json")
    actual = file_inventory(path)
    actual.pop(".p1-models.json", None)
    require(manifest["source_note"] and all(name in manifest["files"] for name in REQUIRED_MODELS), "invalid model inventory")
    require(actual == manifest["files"], "model asset inventory mismatch")


def git_read(upstream, *args):
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")
    return subprocess.check_output(["git", "-c", "protocol.allow=never", "-C", str(upstream), *args], env=env)


def prepare_bundle(upstream, settings_path, output):
    upstream, output = Path(upstream).resolve(), Path(output).resolve()
    require(not output.exists(), "output already exists; choose a new path rather than overwrite")
    require(not output.is_relative_to(upstream), "output must not be inside upstream checkout")
    settings = read_json(settings_path)
    head = git_read(upstream, "rev-parse", "HEAD").decode("ascii").strip()
    require(head == SOURCE_COMMIT, "upstream HEAD is not the pinned commit")
    archive = git_read(upstream, "archive", "--format=tar", SOURCE_COMMIT, "main/xiaozhi-server")
    members = {}
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for member in tar:
            if member.isdir():
                continue
            require(member.isfile() and member.name.startswith(SOURCE_PREFIX), "unsupported source archive member")
            name = member.name[len(SOURCE_PREFIX):]
            require(name and not Path(name).is_absolute() and ".." not in Path(name).parts, "unsafe source path")
            require(name not in members, "duplicate source archive entry")
            members[name] = tar.extractfile(member).read()
    baseline = read_json(ROOT / "contracts/baseline.lock.json")["components"][0]
    require(baseline["commit"] == SOURCE_COMMIT, "baseline source changed; review P1 profile")
    for item in baseline["evidence_files"]:
        if item["path"].startswith(SOURCE_PREFIX):
            require(hashlib.sha256(members[item["path"][len(SOURCE_PREFIX):]]).hexdigest() == item["sha256"], "source evidence hash mismatch")
    defaults = yaml.safe_load(members["config.yaml"])
    config = make_config(defaults, settings, secrets.token_urlsafe(36))
    # Do not execute or import anything from the source archive.
    runtime = output / "runtime"
    app = output / "build/app"
    app.mkdir(parents=True)
    runtime.mkdir(parents=True)
    for name, data in members.items():
        # Mutable data/models are supplied separately; keep them out of source builds.
        if name.split("/")[0] in ("data", "tmp", "models"):
            continue
        target = app / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (app / "config/p1-prompt.txt").write_text(PROMPT_TEMPLATE, encoding="utf-8")
    write_json(output / "build/source.json", {"source_commit": SOURCE_COMMIT, "files": file_inventory(app)})
    write_json(runtime / "config.json", config)
    write_json(runtime / "profile.json", {"source_commit": SOURCE_COMMIT, "firmware_version": "1.5.1",
        "lan_ip": settings["lan_ip"], "config_sha256": sha256(runtime / "config.json")})
    (runtime / "no-firmware").mkdir()
    check_bundle(output)


def check_runtime(runtime, app=None, manifest_path=None):
    runtime = Path(runtime)
    require(not runtime.is_symlink() and not (runtime / "config.json").is_symlink(), "runtime config cannot be a symlink")
    profile = read_json(runtime / "profile.json")
    require(profile["source_commit"] == SOURCE_COMMIT and profile["firmware_version"] == "1.5.1", "source/firmware profile drift")
    require(sha256(runtime / "config.json") == profile["config_sha256"], "rendered config changed")
    validate_config(read_json(runtime / "config.json"), profile["lan_ip"])
    ensure_no_firmware(runtime / "no-firmware")
    if app is not None:
        manifest = read_json(manifest_path)
        require(manifest["source_commit"] == SOURCE_COMMIT, "wrong embedded source manifest")
        check_tree(app, manifest["files"], runtime=True)
        for name in ("config.yaml", "data/.config.yaml"):
            require(sha256(Path(app) / name) == profile["config_sha256"], "default/custom config mounts differ")
        ensure_no_firmware(Path(app) / "data/bin")
        require((Path(app) / "config/p1-prompt.txt").read_text(encoding="utf-8") == PROMPT_TEMPLATE, "prompt template drift")


def check_bundle(output):
    output = Path(output)
    check_runtime(output / "runtime")
    manifest = read_json(output / "build/source.json")
    require(manifest["source_commit"] == SOURCE_COMMIT, "wrong source manifest")
    check_tree(output / "build/app", manifest["files"])
    require((output / "build/app/config/p1-prompt.txt").read_text(encoding="utf-8") == PROMPT_TEMPLATE, "prompt template drift")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    prepare = commands.add_parser("prepare", help="offline git export and configuration rendering")
    prepare.add_argument("--upstream", required=True)
    prepare.add_argument("--settings", required=True)
    prepare.add_argument("--output", default=str(ROOT / "data/p1"))
    check = commands.add_parser("check", help="offline bundle check; never starts anything")
    check.add_argument("--bundle", required=True)
    check.add_argument("--models")
    lock = commands.add_parser("lock-models", help="hash already-downloaded model files; no downloads")
    lock.add_argument("--models", required=True)
    lock.add_argument("--source-note", required=True)
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return 0
    try:
        if args.command == "prepare":
            prepare_bundle(args.upstream, args.settings, args.output)
        elif args.command == "check":
            check_bundle(args.bundle)
            if args.models:
                verify_models(args.models)
        elif args.command == "lock-models":
            lock_models(args.models, args.source_note)
        print("PASS P1 local file checks; no runtime/inference/device verification")
        return 0
    except Exception:
        # No settings values, provider keys or response bodies in diagnostics.
        print("FAIL P1: preparation/preflight rejected; check paths, pins, assets and disabled-feature policy", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
