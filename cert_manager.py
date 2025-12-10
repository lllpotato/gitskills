#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
设备证书管理模块
支持从云端获取证书并缓存到本地
"""

import os
import hashlib
import time
from pathlib import Path
from typing import Optional, Dict


class CertificateManager:
    """证书管理器：负责证书的获取、缓存和管理"""
    
    def __init__(self, cache_dir: str = "/tmp/cert"):
        """
        初始化证书管理器
        
        Args:
            cache_dir: 本地缓存目录，默认为 /tmp/cert
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def get_device_certificate(
        self, 
        prod_id: str, 
        sn: str,
        cert_type: str = "dac"
    ) -> Optional[str]:
        """
        获取设备证书路径（优先从本地缓存获取，没有则从云端拉取）
        
        Args:
            prod_id: 产品ID
            sn: 设备序列号
            cert_type: 证书类型，默认为 dac（Device Attestation Certificate）
            
        Returns:
            证书文件的本地路径，获取失败返回 None
        """
        # 生成设备唯一标识
        dev_id = self._generate_device_id(prod_id, sn)
        
        # 构建本地证书路径
        cert_dir = self.cache_dir / dev_id
        cert_path = cert_dir / f"{cert_type}.cert"
        
        # 检查本地是否已有证书
        if cert_path.exists():
            print(f"[缓存命中] 从本地获取证书: {cert_path}")
            return str(cert_path)
        
        # 本地没有，从云端获取
        print(f"[缓存未命中] 从云端获取证书: ProdID={prod_id}, SN={sn}")
        cert_content = self._fetch_certificate_from_cloud(prod_id, sn, cert_type)
        
        if cert_content is None:
            print(f"[错误] 从云端获取证书失败")
            return None
        
        # 缓存到本地
        success = self._cache_certificate(cert_dir, cert_path, cert_content)
        if not success:
            print(f"[错误] 缓存证书到本地失败")
            return None
        
        print(f"[成功] 证书已缓存到: {cert_path}")
        return str(cert_path)
    
    def _generate_device_id(self, prod_id: str, sn: str) -> str:
        """
        根据产品ID和序列号生成设备唯一标识
        
        Args:
            prod_id: 产品ID
            sn: 设备序列号
            
        Returns:
            设备唯一标识
        """
        # 使用 MD5 生成唯一标识，避免路径中的特殊字符
        unique_str = f"{prod_id}_{sn}"
        dev_id = hashlib.md5(unique_str.encode()).hexdigest()[:16]
        return f"{prod_id}_{dev_id}"
    
    def _fetch_certificate_from_cloud(
        self, 
        prod_id: str, 
        sn: str,
        cert_type: str
    ) -> Optional[str]:
        """
        从云端获取证书（桩函数）
        
        实际使用时需要替换为真实的云端API调用
        
        Args:
            prod_id: 产品ID
            sn: 设备序列号
            cert_type: 证书类型
            
        Returns:
            证书内容（PEM格式），失败返回 None
        """
        # TODO: 替换为实际的云端API调用
        # 例如: response = requests.post(
        #     f"{CLOUD_API_URL}/api/v1/certificates",
        #     json={"prod_id": prod_id, "sn": sn, "cert_type": cert_type},
        #     headers={"Authorization": f"Bearer {API_TOKEN}"}
        # )
        
        # 模拟网络延迟
        time.sleep(0.1)
        
        # 根据不同设备返回不同的模拟证书内容
        cert_content = self._generate_mock_certificate(prod_id, sn, cert_type)
        
        return cert_content
    
    def _generate_mock_certificate(
        self, 
        prod_id: str, 
        sn: str,
        cert_type: str
    ) -> str:
        """
        生成模拟证书内容（桩函数）
        
        Args:
            prod_id: 产品ID
            sn: 设备序列号
            cert_type: 证书类型
            
        Returns:
            模拟的证书内容
        """
        # 根据不同设备生成不同的证书内容
        timestamp = int(time.time())
        
        mock_cert = f"""-----BEGIN CERTIFICATE-----
MIICxzCCAa+gAwIBAgIUMockSample{prod_id[:4]}AABBCC==
MAwGA1UdEwEB/wQCMAAwDgYDVR0PAQH/BAQDAgeAMB0GA1UdJQQWMBQGCCsG
设备信息:
  产品ID: {prod_id}
  序列号: {sn}
  证书类型: {cert_type}
  签发时间: {timestamp}
  
[此为模拟证书内容，实际使用时从云端API获取真实证书]
-----END CERTIFICATE-----"""
        
        return mock_cert
    
    def _cache_certificate(
        self, 
        cert_dir: Path, 
        cert_path: Path, 
        cert_content: str
    ) -> bool:
        """
        缓存证书到本地
        
        Args:
            cert_dir: 证书目录
            cert_path: 证书文件路径
            cert_content: 证书内容
            
        Returns:
            成功返回 True，失败返回 False
        """
        try:
            # 创建证书目录
            cert_dir.mkdir(parents=True, exist_ok=True)
            
            # 写入证书文件
            with open(cert_path, 'w', encoding='utf-8') as f:
                f.write(cert_content)
            
            # 设置文件权限（只有所有者可读写）
            os.chmod(cert_path, 0o600)
            
            return True
        except Exception as e:
            print(f"[错误] 缓存证书失败: {e}")
            return False
    
    def clear_cache(self, dev_id: Optional[str] = None) -> bool:
        """
        清除缓存
        
        Args:
            dev_id: 指定设备ID则只清除该设备的缓存，否则清除所有缓存
            
        Returns:
            成功返回 True，失败返回 False
        """
        try:
            import shutil
            
            if dev_id:
                # 清除指定设备的缓存
                target_dir = self.cache_dir / dev_id
                if target_dir.exists():
                    shutil.rmtree(target_dir)
                    print(f"[成功] 已清除设备 {dev_id} 的缓存")
            else:
                # 清除所有缓存
                if self.cache_dir.exists():
                    shutil.rmtree(self.cache_dir)
                    self.cache_dir.mkdir(parents=True, exist_ok=True)
                    print(f"[成功] 已清除所有缓存")
            
            return True
        except Exception as e:
            print(f"[错误] 清除缓存失败: {e}")
            return False
    
    def list_cached_certificates(self) -> Dict[str, list]:
        """
        列出所有已缓存的证书
        
        Returns:
            缓存的证书信息字典
        """
        cached_certs = {}
        
        if not self.cache_dir.exists():
            return cached_certs
        
        for dev_dir in self.cache_dir.iterdir():
            if dev_dir.is_dir():
                certs = []
                for cert_file in dev_dir.glob("*.cert"):
                    file_stat = cert_file.stat()
                    certs.append({
                        "name": cert_file.name,
                        "path": str(cert_file),
                        "size": file_stat.st_size,
                        "mtime": time.strftime(
                            "%Y-%m-%d %H:%M:%S", 
                            time.localtime(file_stat.st_mtime)
                        )
                    })
                cached_certs[dev_dir.name] = certs
        
        return cached_certs


# 便捷函数：快速获取证书
def get_certificate(prod_id: str, sn: str, cert_type: str = "dac") -> Optional[str]:
    """
    快速获取设备证书路径的便捷函数
    
    Args:
        prod_id: 产品ID
        sn: 设备序列号
        cert_type: 证书类型，默认为 dac
        
    Returns:
        证书文件的本地路径，获取失败返回 None
    """
    manager = CertificateManager()
    return manager.get_device_certificate(prod_id, sn, cert_type)


if __name__ == "__main__":
    # 示例用法
    print("=" * 60)
    print("设备证书管理器 - 示例")
    print("=" * 60)
    
    # 创建证书管理器
    cert_mgr = CertificateManager(cache_dir="/tmp/cert")
    
    # 测试获取证书
    print("\n[测试1] 第一次获取证书（从云端）:")
    cert_path = cert_mgr.get_device_certificate(
        prod_id="PROD-12345",
        sn="SN-ABC-001"
    )
    print(f"证书路径: {cert_path}\n")
    
    # 再次获取同一证书（从缓存）
    print("[测试2] 第二次获取同一证书（从缓存）:")
    cert_path = cert_mgr.get_device_certificate(
        prod_id="PROD-12345",
        sn="SN-ABC-001"
    )
    print(f"证书路径: {cert_path}\n")
    
    # 获取不同设备的证书
    print("[测试3] 获取不同设备的证书:")
    cert_path = cert_mgr.get_device_certificate(
        prod_id="PROD-67890",
        sn="SN-XYZ-002"
    )
    print(f"证书路径: {cert_path}\n")
    
    # 列出所有缓存的证书
    print("[测试4] 列出所有缓存的证书:")
    cached = cert_mgr.list_cached_certificates()
    for dev_id, certs in cached.items():
        print(f"\n设备ID: {dev_id}")
        for cert in certs:
            print(f"  - {cert['name']}: {cert['path']}")
            print(f"    大小: {cert['size']} bytes, 修改时间: {cert['mtime']}")
    
    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)
