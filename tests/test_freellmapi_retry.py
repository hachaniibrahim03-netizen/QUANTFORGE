"""Offline regression tests; no external requests, keys or market data."""
import http.client
import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from quantforge.providers.freellmapi import FreeLLMAPIProvider
from quantforge.providers.base import ProviderError

MODULE = "quantforge.providers.freellmapi"

class FakeResponse:
    headers = {"x-request-id": "offline-test"}
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self):
        return json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode()

def http_error(status):
    return urllib.error.HTTPError(
        "http://127.0.0.1:31415/v1/chat/completions",
        status, "gateway", {}, io.BytesIO(b"never-log-this-secret"))

class RetryTests(unittest.TestCase):
    def provider(self, attempts=1):
        return FreeLLMAPIProvider(api_key="offline-test-key",
                                  model_name="offline-model",
                                  max_attempts=attempts)

    def test_default_no_retry(self):
        with patch(MODULE + ".urllib.request.urlopen",
                   side_effect=http.client.RemoteDisconnected()) as call:
            with self.assertRaises(ProviderError):
                self.provider().generate("test")
            self.assertEqual(call.call_count, 1)

    def test_disconnect_then_success(self):
        with patch(MODULE + ".urllib.request.urlopen",
                   side_effect=[http.client.RemoteDisconnected(), FakeResponse()]) as call:
            with patch(MODULE + ".time.sleep") as sleep:
                self.assertEqual(self.provider(2).generate("test").output_text, "ok")
                self.assertEqual(call.call_count, 2)
                sleep.assert_called_once_with(0.5)

    def test_503_then_success(self):
        with patch(MODULE + ".urllib.request.urlopen",
                   side_effect=[http_error(503), FakeResponse()]) as call:
            with patch(MODULE + ".time.sleep"):
                self.assertEqual(self.provider(2).generate("test").output_text, "ok")
                self.assertEqual(call.call_count, 2)

    def test_401_fails_fast_and_redacts_body(self):
        with patch(MODULE + ".urllib.request.urlopen",
                   side_effect=http_error(401)) as call:
            with patch(MODULE + ".time.sleep") as sleep:
                with self.assertRaises(ProviderError) as err:
                    self.provider(3).generate("test")
                self.assertEqual(str(err.exception), "FreeLLMAPI HTTP 401")
                self.assertEqual(call.call_count, 1)
                sleep.assert_not_called()

    def test_retry_limit(self):
        with patch(MODULE + ".urllib.request.urlopen",
                   side_effect=TimeoutError) as call:
            with patch(MODULE + ".time.sleep") as sleep:
                with self.assertRaises(ProviderError):
                    self.provider(3).generate("test")
                self.assertEqual(call.call_count, 3)
                self.assertEqual(sleep.call_count, 2)

    def test_invalid_attempts(self):
        for value in (0, 4, True, 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ProviderError):
                    self.provider(value)

if __name__ == "__main__":
    unittest.main()
