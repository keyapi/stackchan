"""Validate P0 design evidence offline; never call a service or implement policy."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys

from jsonschema import Draft202012Validator, FormatChecker


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def check_local_references(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key in ("$ref", "$dynamicRef", "$recursiveRef"):
                require(isinstance(child, str) and child.startswith("#/"),
                        "external schema reference forbidden in offline validation")
            check_local_references(child)
    elif isinstance(value, list):
        for child in value:
            check_local_references(child)


CHECKER = FormatChecker()


@CHECKER.checks("date-time", raises=(ValueError, TypeError))
def utc_timestamp(value):
    if not isinstance(value, str):
        return True  # The schema's type keyword owns type errors.
    require(bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z", value)),
            "timestamps must use UTC Z")
    datetime.fromisoformat(value.replace("Z", "+00:00"))
    return True


def validate(root):
    schema = load(root / "contracts/family-assistant-v0.schema.json")
    bundle = load(root / "tests/fixtures/p0/scenarios.json")
    baseline = load(root / "contracts/baseline.lock.json")
    check_local_references(schema)
    require(schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema",
            "unsupported schema dialect")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=CHECKER).validate(bundle)

    required_ids = {f"R{number:02}" for number in range(1, 13)}
    registered_ids = [item["id"] for item in bundle["requirements"]]
    require(len(registered_ids) == len(set(registered_ids)), "duplicate requirement ID")
    require(set(registered_ids) == required_ids, "P0 requirement registry must contain R01-R12")
    for item in bundle["requirements"]:
        source = (root / item["source"].split("#", 1)[0]).resolve()
        require(source.is_relative_to(root) and source.is_file(),
                f"missing local requirement source: {item['id']}")

    case_ids = [case["id"] for case in bundle["scenarios"]]
    require(len(case_ids) == len(set(case_ids)), "duplicate scenario ID")
    covered = set()
    for case in bundle["scenarios"]:
        require(set(case["requirements"]) <= required_ids, f"unknown requirement in {case['id']}")
        covered.update(case["requirements"])
    require(covered == required_ids, f"uncovered requirements: {sorted(required_ids - covered)}")
    require({case["phase"] for case in bundle["scenarios"]} == {f"P{i}" for i in range(1, 8)},
            "scenarios must cover P1-P7")

    example_ids = [case["id"] for case in bundle["schema_examples"]]
    require(len(example_ids) == len(set(example_ids)), "duplicate schema example ID")
    for case in bundle["schema_examples"]:
        fragment = dict(schema, **{"$ref": f"#/$defs/{case['definition']}"})
        validator = Draft202012Validator(fragment, format_checker=CHECKER)
        actual = validator.is_valid(case["value"])
        require(actual == case["valid"], f"schema example {case['id']} has wrong validity expectation")
    require(any(not case["valid"] for case in bundle["schema_examples"]),
            "negative schema examples required")

    require(baseline.get("schema_version") == "p0-baseline/v1", "unsupported baseline version")
    components = baseline["components"]
    official_repositories = {
        "xiaozhi-esp32-server": "https://github.com/xinnan-tech/xiaozhi-esp32-server",
        "hermes-agent": "https://github.com/NousResearch/hermes-agent",
        "m5stack-stackchan-firmware-source": "https://github.com/m5stack/StackChan",
    }
    require({item["id"] for item in components} == set(official_repositories), "unexpected source components")
    require(len(components) == 3, "duplicate source component")
    for item in components:
        require(bool(re.fullmatch(r"[a-f0-9]{40}", item["commit"])), "commit must be 40 hex")
        require(item["repository"] == official_repositories[item["id"]], "unexpected official repository")
        require(item["deployment_verified"] is False, "P0 must not claim deployment verified")
        if item["id"] == "m5stack-stackchan-firmware-source":
            require(item["version"] == "1.5.1", "firmware must stay 1.5.1")
        require(bool(item["evidence_files"]), "source evidence required")
        for evidence in item["evidence_files"]:
            repo_path = item["repository"].removeprefix("https://github.com/")
            expected_url = f"https://raw.githubusercontent.com/{repo_path}/{item['commit']}/{evidence['path']}"
            require(evidence["url"] == expected_url, "source URL must match official pinned repository")
            require(bool(re.fullmatch(r"[a-f0-9]{64}", evidence["sha256"])), "invalid evidence SHA256")

    return len(bundle["requirements"]), len(bundle["scenarios"]), len(bundle["schema_examples"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        requirements, scenarios, examples = validate(args.root.resolve())
    except Exception as error:
        # Fail closed on malformed schemas as well as malformed input; never report partial success.
        print(f"FAIL P0: {error}", file=sys.stderr)
        return 1
    print(f"PASS P0 static validation: {requirements} requirements, {scenarios} scenarios, {examples} schema examples")
    print("Source hashes are recorded, not re-fetched here; runtime/device behavior NOT VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
