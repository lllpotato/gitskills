#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
证书管理器 - 集成真实云端API版本
这是一个完整的实现示例，展示如何集成真实的云端API
"""

import os
import hashlib
import time
import json
from pathlib import Path
from typing import Optional, Dict
import urllib.request
import urllib.error
import urllib.parse


class CertificateManagerWithAPI:
    """证书管理器 - 集成真实API版本"""
    
    def __init__(
        self,
        cloud_api_url: str,
        api_token: str,
        cache_dir: str = "/tmp/cert",
        timeout: int = 30,
        max_retry: int = 3
    ):
        """
        初始化证书管理器
        
        Args:
            cloud_api_url: 云端API基础URL
            api_token: API认证Token
            cache_dir: 本地缓存目录
            timeout: API请求超时时间（秒）
            max_retry: 最大重试次数
        """
        self.cloud_api_url = cloud_api_url.rstrip('/')
        self.api_token = api_token
        self.cache_dir = Path(cache_dir)
        self.timeout = timeout
        self.max_retry = max_retry
        
        # 创建缓存目录
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def get_device_certificate(
        self,
        prod_id: str,
        sn: str,
        cert_type: str = "dac"
    ) -> Optional[str]:
        """
        获取设备证书路径
        
        Args:
            prod_id: 产品ID
            sn: 设备序列号
            cert_type: 证书类型
            
        Returns:
            证书文件的本地路径，失败返回 None
        """
        # 生成设备唯一标识
        dev_id = self._generate_device_id(prod_id, sn)
        
        # 构建本地证书路径
        cert_dir = self.cache_dir / dev_id
        cert_path = cert_dir / f"{cert_type}.cert"
        
        # 检查本地缓存
        if cert_path.exists():
            print(f"[缓存命中] {cert_path}")
            return str(cert_path)
        
        # 从云端获取
        print(f"[缓存未命中] 从云端获取: ProdID={prod_id}, SN={sn}")
        cert_content = self._fetch_certificate_from_cloud(prod_id, sn, cert_type)
        
        if cert_content is None:
            print(f"[错误] 从云端获取证书失败")
            return None
        
        # 缓存到本地
        success = self._cache_certificate(cert_dir, cert_path, cert_content)
        if not success:
            return None
        
        print(f"[成功] 证书已缓存: {cert_path}")
        return str(cert_path)
    
    def _generate_device_id(self, prod_id: str, sn: str) -> str:
        """生成设备唯一标识"""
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
        从云端获取证书（真实API调用）
        
        支持多种API调用方式，根据实际云端API选择使用
        """
        # 方式1: 使用 urllib（标准库，无需额外依赖）
        return self._fetch_via_urllib(prod_id, sn, cert_type)
        
        # 方式2: 如果安装了 requests 库，可以使用更简洁的方式
        # return self._fetch_via_requests(prod_id, sn, cert_type)
    
    def _fetch_via_urllib(
        self,
        prod_id: str,
        sn: str,
        cert_type: str
    ) -> Optional[str]:
        """
        使用标准库 urllib 调用云端API
        
        这是使用标准库的实现，不需要额外安装依赖
        """
        # 构建API请求URL
        api_url = f"{self.cloud_api_url}/api/v1/certificates"
        
        # 准备请求数据
        data = json.dumps({
            "prod_id": prod_id,
            "sn": sn,
            "cert_type": cert_type
        }).encode('utf-8')
        
        # 准备请求头
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_token}",
            "User-Agent": "CertificateManager/1.0"
        }
        
        # 重试机制
        for attempt in range(self.max_retry):
            try:
                # 创建请求
                req = urllib.request.Request(
                    api_url,
                    data=data,
                    headers=headers,
                    method='POST'
                )
                
                # 发送请求
                with urllib.request.urlopen(req, timeout=self.timeout) as response:
                    if response.status == 200:
                        response_data = json.loads(response.read().decode('utf-8'))
                        
                        # 根据实际API响应格式调整字段名
                        cert_content = response_data.get('certificate') or \
                                     response_data.get('cert') or \
                                     response_data.get('data', {}).get('certificate')
                        
                        if cert_content:
                            return cert_content
                        else:
                            print(f"[警告] API响应中未找到证书内容")
                            return None
                    else:
                        print(f"[错误] API返回错误状态码: {response.status}")
                        
            except urllib.error.HTTPError as e:
                print(f"[错误] HTTP错误 ({attempt+1}/{self.max_retry}): {e.code} - {e.reason}")
                if attempt < self.max_retry - 1:
                    time.sleep(1 * (attempt + 1))  # 指数退避
                    
            except urllib.error.URLError as e:
                print(f"[错误] URL错误 ({attempt+1}/{self.max_retry}): {e.reason}")
                if attempt < self.max_retry - 1:
                    time.sleep(1 * (attempt + 1))
                    
            except Exception as e:
                print(f"[错误] 请求失败 ({attempt+1}/{self.max_retry}): {e}")
                if attempt < self.max_retry - 1:
                    time.sleep(1 * (attempt + 1))
        
        return None
    
    def _fetch_via_requests(
        self,
        prod_id: str,
        sn: str,
        cert_type: str
    ) -> Optional[str]:
        """
        使用 requests 库调用云端API（需要先安装: pip install requests）
        
        这是更简洁的实现，但需要额外安装 requests 库
        """
        try:
            import requests
        except ImportError:
            print("[错误] 未安装 requests 库，请运行: pip install requests")
            return None
        
        api_url = f"{self.cloud_api_url}/api/v1/certificates"
        
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "prod_id": prod_id,
            "sn": sn,
            "cert_type": cert_type
        }
        
        # 重试机制
        for attempt in range(self.max_retry):
            try:
                response = requests.post(
                    api_url,
                    json=payload,
                    headers=headers,
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    data = response.json()
                    cert_content = data.get('certificate') or \
                                 data.get('cert') or \
                                 data.get('data', {}).get('certificate')
                    return cert_content
                else:
                    print(f"[错误] API返回错误: {response.status_code}")
                    
            except requests.exceptions.RequestException as e:
                print(f"[错误] 请求失败 ({attempt+1}/{self.max_retry}): {e}")
                if attempt < self.max_retry - 1:
                    time.sleep(1 * (attempt + 1))
        
        return None
    
    def _cache_certificate(
        self,
        cert_dir: Path,
        cert_path: Path,
        cert_content: str
    ) -> bool:
        """缓存证书到本地"""
        try:
            cert_dir.mkdir(parents=True, exist_ok=True)
            
            with open(cert_path, 'w', encoding='utf-8') as f:
                f.write(cert_content)
            
            os.chmod(cert_path, 0o600)
            return True
            
        except Exception as e:
            print(f"[错误] 缓存失败: {e}")
            return False
    
    def clear_cache(self, dev_id: Optional[str] = None) -> bool:
        """清除缓存"""
        try:
            import shutil
            
            if dev_id:
                target_dir = self.cache_dir / dev_id
                if target_dir.exists():
                    shutil.rmtree(target_dir)
                    print(f"[成功] 已清除设备 {dev_id} 的缓存")
            else:
                if self.cache_dir.exists():
                    shutil.rmtree(self.cache_dir)
                    self.cache_dir.mkdir(parents=True, exist_ok=True)
                    print(f"[成功] 已清除所有缓存")
            
            return True
        except Exception as e:
            print(f"[错误] 清除缓存失败: {e}")
            return False


# ============ 使用示例 ============

def example_real_api_integration():
    """真实API集成示例"""
    
    # 配置云端API信息
    # 方式1: 直接配置
    cert_mgr = CertificateManagerWithAPI(
        cloud_api_url="https://your-cloud-api.example.com",
        api_token="your-api-token",
        cache_dir="/tmp/cert",
        timeout=30,
        max_retry=3
    )
    
    # 方式2: 从配置文件读取
    # try:
    #     from config import CLOUD_API_URL, API_TOKEN, CERT_CACHE_DIR
    #     cert_mgr = CertificateManagerWithAPI(
    #         cloud_api_url=CLOUD_API_URL,
    #         api_token=API_TOKEN,
    #         cache_dir=CERT_CACHE_DIR
    #     )
    # except ImportError:
    #     print("请先创建 config.py 配置文件")
    #     return
    
    # 获取证书
    cert_path = cert_mgr.get_device_certificate(
        prod_id="PROD-12345",
        sn="SN-ABC-001"
    )
    
    if cert_path:
        print(f"\n✓ 证书已获取: {cert_path}")
        # 使用证书进行后续操作...
    else:
        print("\n✗ 获取证书失败")


def example_different_api_styles():
    """不同API风格的适配示例"""
    
    print("\n适配不同的云端API响应格式:")
    print("=" * 60)
    
    # API风格1: 标准RESTful API
    # 请求: POST /api/v1/certificates
    # 响应: {"certificate": "-----BEGIN CERTIFICATE-----..."}
    
    # API风格2: 嵌套数据结构
    # 请求: POST /api/v1/device/certificate
    # 响应: {"code": 0, "data": {"certificate": "-----BEGIN..."}}
    
    # API风格3: 使用查询参数
    # 请求: GET /api/v1/certificates?prod_id=xxx&sn=yyy&type=dac
    # 响应: {"cert": "-----BEGIN CERTIFICATE-----..."}
    
    print("""
    根据实际API调整 _fetch_certificate_from_cloud() 方法:
    
    1. 修改API端点URL
    2. 调整请求方法（GET/POST）
    3. 修改请求参数格式
    4. 解析响应数据结构
    5. 处理错误码和异常
    """)


if __name__ == "__main__":
    print("=" * 60)
    print("证书管理器 - 云端API集成版本")
    print("=" * 60)
    
    print("\n注意: 这是真实API集成的示例代码")
    print("使用前请先配置正确的云端API地址和认证信息\n")
    
    # example_real_api_integration()
    example_different_api_styles()
    
    print("\n" + "=" * 60)
    print("集成步骤:")
    print("=" * 60)
    print("""
    1. 复制 config.example.py 为 config.py
    2. 填入实际的云端API URL和Token
    3. 根据实际API响应格式调整解析逻辑
    4. 测试API连接和证书获取
    5. 集成到实际项目中
    """)
