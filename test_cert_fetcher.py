import importlib
import os
import tempfile
import unittest
from pathlib import Path

import cert_fetcher


class CountingClient(cert_fetcher.CloudCertificateClient):
    """带调用计数的客户端，便于验证缓存逻辑。"""

    def __init__(self):
        super().__init__({("prod-2001", "sn-0099"): b"MOCK-CERT"})
        self.calls = 0

    def fetch_device_cert(self, prod_id: str, serial_number: str, cert_type: str = cert_fetcher.DEFAULT_CERT_FILENAME) -> bytes:
        self.calls += 1
        return super().fetch_device_cert(prod_id, serial_number, cert_type)


class CertFetcherTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        os.environ["CERT_CACHE_ROOT"] = self.temp_dir.name
        importlib.reload(cert_fetcher)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()
        os.environ.pop("CERT_CACHE_ROOT", None)
        importlib.reload(cert_fetcher)

    def test_fetch_and_cache_cert(self):
        client = CountingClient()

        cert_path = cert_fetcher.get_device_root_cert_path("prod-2001", "sn-0099", client=client)
        self.assertTrue(cert_path.exists())
        self.assertEqual(cert_path.read_bytes(), b"MOCK-CERT")
        self.assertEqual(client.calls, 1)

        cached_path = cert_fetcher.get_device_root_cert_path("prod-2001", "sn-0099", client=client)
        self.assertEqual(cert_path, cached_path)
        self.assertEqual(client.calls, 1, "第二次调用应直接命中缓存")

    def test_missing_cert_raises(self):
        client = CountingClient()
        with self.assertRaises(FileNotFoundError):
            cert_fetcher.get_device_root_cert_path("prod-2001", "sn-UNKNOWN", client=client)


if __name__ == "__main__":
    unittest.main()
