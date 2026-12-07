"""Offline validation and explicit, single-request P1 OTA probe helper."""
import argparse
import ipaddress
import json
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

MAX_RESPONSE_BYTES = 64 * 1024
EXPECTED_VERSION = "1.5.1"
OUTPUT_ROOT = Path(__file__).resolve().parents[1] / "data"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def load_response_file(path):
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ValueError("invalid JSON response") from error
    if not isinstance(value, dict):
        raise ValueError("response must be a JSON object")
    return value


def safe_lan_ipv4(value):
    try:
        address = ipaddress.ip_address(value)
    except ValueError as error:
        raise ValueError("lan-ip must be an RFC1918 IPv4 address") from error
    if not isinstance(address, ipaddress.IPv4Address) or not any(address in network for network in (
        ipaddress.ip_network("10.0.0.0/8"),
        ipaddress.ip_network("172.16.0.0/12"),
        ipaddress.ip_network("192.168.0.0/16"),
    )):
        raise ValueError("lan-ip must be an RFC1918 IPv4 address")
    return str(address)


def validate_response(payload, lan_ip):
    lan_ip = safe_lan_ipv4(lan_ip)
    if not isinstance(payload, dict):
        raise ValueError("response must be a JSON object")
    if not set(payload) <= {"server_time", "firmware", "websocket"}:
        raise ValueError("unexpected OTA field or alternate route")
    firmware = payload.get("firmware")
    websocket = payload.get("websocket")
    if not isinstance(firmware, dict) or set(firmware) != {"version", "url"}:
        raise ValueError("missing firmware.version or firmware.url")
    if firmware["version"] != EXPECTED_VERSION:
        raise ValueError("firmware.version must be 1.5.1")
    if firmware["url"] != "":
        raise ValueError("firmware.url must be empty")
    if not isinstance(websocket, dict) or "url" not in websocket or not set(websocket) <= {"url", "token"}:
        raise ValueError("missing websocket.url")
    if "token" in websocket and not isinstance(websocket["token"], str):
        raise ValueError("invalid websocket token type")
    expected = f"ws://{lan_ip}:8000/xiaozhi/v1/"
    if websocket["url"] != expected:
        raise ValueError("websocket.url does not match expected LAN route")


class NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def http_post(url, body):
    request = Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json",
        "device-version": EXPECTED_VERSION,
        "device-id": "p1-ota-synthetic-device",
        "client-id": "p1-ota-synthetic-client",
    })
    opener = build_opener(ProxyHandler({}), NoRedirectHandler)
    try:
        with opener.open(request, timeout=3) as response:
            data = response.read(MAX_RESPONSE_BYTES + 1)
            return response.status, response.headers, data
    except HTTPError as error:
        return error.code, error.headers, error.read(MAX_RESPONSE_BYTES + 1)


def validate_target(url, lan_ip):
    lan_ip = safe_lan_ipv4(lan_ip)
    from urllib.parse import urlsplit
    parsed = urlsplit(url)
    if (parsed.scheme != "http" or parsed.username is not None or parsed.password is not None
            or parsed.port != 8003 or parsed.path != "/xiaozhi/ota/"
            or parsed.query or parsed.fragment or parsed.hostname not in (lan_ip, "127.0.0.1")):
        raise ValueError("url must target expected LAN IP or 127.0.0.1 on port 8003 OTA path")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode")
    verify = modes.add_parser("verify", help="validate a saved response without network access")
    verify.add_argument("--response", required=True, type=Path)
    verify.add_argument("--lan-ip", required=True)
    probe = modes.add_parser("probe", help="send one explicit local-network OTA request")
    probe.add_argument("--url", required=True)
    probe.add_argument("--lan-ip", required=True)
    probe.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.mode is None:
        parser.print_help()
        return 0
    try:
        lan_ip = safe_lan_ipv4(args.lan_ip)
        if args.mode == "verify":
            validate_response(load_response_file(args.response), lan_ip)
            print("PASS OTA response fields: firmware.version, firmware.url, websocket.url; offline only")
            return 0
        validate_target(args.url, lan_ip)
        if OUTPUT_ROOT.is_symlink() or not args.output.resolve().is_relative_to(OUTPUT_ROOT.resolve()):
            raise ValueError("probe output must be inside the repository ignored data directory")
        # Reserve the destination exclusively before making any request.
        with args.output.open("xb") as output:
            body = json.dumps({"application": {"version": EXPECTED_VERSION}, "board": {"type": "stackchan"}}).encode("utf-8")
            status, headers, raw = http_post(args.url, body)
            if len(raw) > MAX_RESPONSE_BYTES:
                raise ValueError("response exceeds 64 KiB limit")
            output.write(raw)
        if 300 <= status < 400:
            raise ValueError("redirect response rejected")
        if not 200 <= status < 300:
            raise ValueError(f"HTTP status rejected: {status}")
        try:
            payload = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise ValueError("invalid JSON response") from error
        validate_response(payload, lan_ip)
        print(f"PASS probe response fields: firmware.version, firmware.url, websocket.url; raw response saved to {args.output}")
        return 0
    except FileExistsError:
        print("FAIL OTA: output already exists", file=sys.stderr)
    except Exception as error:
        # Keep output limited to field/policy errors; no response body or headers are printed.
        print(f"FAIL OTA: {error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
