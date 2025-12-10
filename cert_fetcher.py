"""设备证书获取桩函数与本地缓存实现。

该模块提供一个可替换的“云端”客户端，用于通过设备的 ProdID 与
序列号（SN）拉取证书。当本地缓存目录已经存在对应证书文件时，
优先返回缓存；否则会调用云端客户端获取并写入缓存，然后返回
证书的本地路径。
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, Tuple, Optional

DEFAULT_CERT_FILENAME = "dac.cert"
DEFAULT_CACHE_ROOT = "/temp/cert"


def _resolve_cache_root() -> Path:
    """根据环境变量或默认值解析证书缓存根目录。"""
    root = os.environ.get("CERT_CACHE_ROOT", DEFAULT_CACHE_ROOT)
    return Path(root).expanduser()


CERT_CACHE_ROOT = _resolve_cache_root()


class CloudCertificateClient:
    """示例性的云端证书客户端，实际项目中可替换为真实实现。"""

    def __init__(self, cert_store: Optional[Dict[Tuple[str, str], bytes]] = None):
        # 这里预置几条示例数据，真实环境下应从云端接口获取。
        self._cert_store = cert_store or {
            ("prod-1001", "sn-0001"): b"-----BEGIN CERT-----\\nFAKE-DEVICE-0001\\n-----END CERT-----\\n",
            ("prod-1001", "sn-0002"): b"-----BEGIN CERT-----\\nFAKE-DEVICE-0002\\n-----END CERT-----\\n",
        }

    def fetch_device_cert(self, prod_id: str, serial_number: str, cert_type: str = DEFAULT_CERT_FILENAME) -> bytes:
        """根据 ProdID + SN 模拟从云端获取证书内容。"""
        key = (prod_id, serial_number)
        try:
            return self._cert_store[key]
        except KeyError as exc:
            raise FileNotFoundError(f"云端不存在设备 {prod_id}:{serial_number} 的证书") from exc


_DEFAULT_CLIENT = CloudCertificateClient()


def _device_cache_dir(prod_id: str, serial_number: str, cache_root: Path) -> Path:
    """生成设备在本地的缓存目录，使用 ProdID+SN 作为区分。"""
    safe_prod = prod_id.replace("/", "-")
    safe_sn = serial_number.replace("/", "-")
    return cache_root / f"{safe_prod}-{safe_sn}"


def get_device_root_cert_path(
    prod_id: str,
    serial_number: str,
    *,
    cert_filename: str = DEFAULT_CERT_FILENAME,
    cache_root: Optional[Path] = None,
    client: Optional[CloudCertificateClient] = None,
) -> Path:
    """返回设备根证书在本地缓存中的路径，必要时自动拉取云端并缓存。

    Args:
        prod_id: 设备的 ProdID。
        serial_number: 设备序列号 SN。
        cert_filename: 证书文件名，默认 dac.cert。
        cache_root: 缓存根目录，可用于覆盖默认路径。
        client: 云端证书客户端，默认使用模块内置桩实现。

    Returns:
        指向本地证书文件的 Path 对象。
    """
    cache_root = cache_root or CERT_CACHE_ROOT
    client = client or _DEFAULT_CLIENT

    device_dir = _device_cache_dir(prod_id, serial_number, cache_root)
    cert_path = device_dir / cert_filename

    if cert_path.exists():
        return cert_path

    # 本地无缓存，先从云端拉取并写入。
    cert_bytes = client.fetch_device_cert(prod_id, serial_number, cert_filename)
    device_dir.mkdir(parents=True, exist_ok=True)
    cert_path.write_bytes(cert_bytes)
    return cert_path
