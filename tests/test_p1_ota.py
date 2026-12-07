"""Offline and mocked tests for the P1 OTA checker."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import p1_ota

VALID = {"firmware": {"version": "1.5.1", "url": ""},
         "websocket": {"url": "ws://192.168.1.42:8000/xiaozhi/v1/"}}


class OTAValidationTests(unittest.TestCase):
    def test_request_uses_required_device_headers_and_disables_proxy(self):
        response = unittest.mock.MagicMock()
        response.status = 200
        response.headers = {}
        response.read.return_value = b"{}"
        opener = unittest.mock.MagicMock()
        opener.open.return_value.__enter__.return_value = response
        with patch.object(p1_ota, "build_opener", return_value=opener) as build:
            p1_ota.http_post("http://127.0.0.1:8003/xiaozhi/ota/", b"{}")
        request = opener.open.call_args.args[0]
        headers = {name.lower(): value for name, value in request.header_items()}
        self.assertEqual(headers.get("device-id"), "p1-ota-synthetic-device")
        self.assertEqual(headers.get("client-id"), "p1-ota-synthetic-client")
        self.assertTrue(any(getattr(handler, "proxies", None) == {} for handler in build.call_args.args))

    def test_token_is_opaque_but_hidden_upgrade_fields_are_rejected(self):
        data = json.loads(json.dumps(VALID))
        data["websocket"]["token"] = "synthetic-udp-mqtt-token-not-a-route"
        p1_ota.validate_response(data, "192.168.1.42")
        data["firmware"]["download_url"] = "https://example.invalid/firmware.bin"
        with self.assertRaises(ValueError):
            p1_ota.validate_response(data, "192.168.1.42")

    def test_accepts_expected_offline_response(self):
        p1_ota.validate_response(VALID, "192.168.1.42")

    def test_rejects_unexpected_versions_urls_routes_and_missing_fields(self):
        variants = []
        for change in (
            lambda d: d["firmware"].update(version="1.6.2"),
            lambda d: d["firmware"].update(url="https://example.invalid/fw.bin"),
            lambda d: d["websocket"].update(url="ws://192.168.1.43:8000/xiaozhi/v1/"),
            lambda d: d["websocket"].update(url="ws://192.168.1.42:8000/xiaozhi/v1/mqtt"),
            lambda d: d.pop("websocket"),
        ):
            data = json.loads(json.dumps(VALID)); change(data); variants.append(data)
        for data in variants:
            with self.subTest(data=data), self.assertRaises(ValueError):
                p1_ota.validate_response(data, "192.168.1.42")

    def test_load_rejects_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "dup.json"
            path.write_text('{"firmware":{"version":"1.5.1","version":"1.6.2"}}', encoding="utf-8")
            with self.assertRaises(ValueError):
                p1_ota.load_response_file(path)

    def test_verify_reads_local_file_without_http(self):
        with patch.object(p1_ota, "http_post", side_effect=AssertionError("network called")) as request:
            result = p1_ota.main(["verify", "--response", str(ROOT / "tests/fixtures/p1/ota/valid.json"),
                                  "--lan-ip", "192.168.1.42"])
        self.assertEqual(result, 0)
        request.assert_not_called()

    def test_default_prints_help_without_http(self):
        with patch.object(p1_ota, "http_post", side_effect=AssertionError("network called")) as request:
            self.assertEqual(p1_ota.main([]), 0)
        request.assert_not_called()

    def test_invalid_probe_target_is_rejected_before_http(self):
        with patch.object(p1_ota, "http_post") as request:
            result = p1_ota.main(["probe", "--url", "http://example.com:8003/xiaozhi/ota/",
                                  "--lan-ip", "192.168.1.42", "--output", "unused.json"])
        self.assertEqual(result, 1)
        request.assert_not_called()

    def test_probe_rejects_redirect(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "response.json"
            with patch.object(p1_ota, "OUTPUT_ROOT", Path(temp)), patch.object(p1_ota, "http_post", return_value=(302, {"Location": "http://192.168.1.42:8003/"}, b"{}")) as request:
                result = p1_ota.main(["probe", "--url", "http://192.168.1.42:8003/xiaozhi/ota/",
                                      "--lan-ip", "192.168.1.42", "--output", str(output)])
            self.assertEqual(result, 1)
            request.assert_called_once()
            self.assertEqual(output.read_bytes(), b"{}")

    def test_probe_rejects_output_outside_ignored_data_before_http(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(p1_ota, "http_post") as request:
            result = p1_ota.main(["probe", "--url", "http://127.0.0.1:8003/xiaozhi/ota/",
                                  "--lan-ip", "192.168.1.42", "--output", str(Path(temp) / "token.json")])
        self.assertEqual(result, 1)
        request.assert_not_called()

    def test_probe_does_not_overwrite_existing_output(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "response.json"
            output.write_text("keep", encoding="utf-8")
            with patch.object(p1_ota, "http_post") as request:
                result = p1_ota.main(["probe", "--url", "http://192.168.1.42:8003/xiaozhi/ota/",
                                      "--lan-ip", "192.168.1.42", "--output", str(output)])
            self.assertEqual(result, 1)
            request.assert_not_called()
            self.assertEqual(output.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
