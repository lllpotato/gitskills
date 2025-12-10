#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
证书管理器使用示例
展示如何在实际项目中集成和使用证书管理功能
"""

from cert_manager import CertificateManager, get_certificate


def example_basic_usage():
    """示例1: 基本使用"""
    print("\n" + "="*60)
    print("示例1: 基本使用")
    print("="*60)
    
    # 方式1: 使用便捷函数
    cert_path = get_certificate(
        prod_id="PROD-12345",
        sn="SN-ABC-001"
    )
    
    if cert_path:
        print(f"✓ 成功获取证书: {cert_path}")
        # 可以使用证书进行后续操作
        with open(cert_path, 'r') as f:
            print(f"\n证书内容预览:")
            print(f.read()[:200] + "...")
    else:
        print("✗ 获取证书失败")


def example_advanced_usage():
    """示例2: 高级使用"""
    print("\n" + "="*60)
    print("示例2: 高级使用 - 批量获取不同设备的证书")
    print("="*60)
    
    # 创建证书管理器实例
    cert_mgr = CertificateManager(cache_dir="/tmp/cert")
    
    # 模拟多个设备
    devices = [
        {"prod_id": "PROD-12345", "sn": "SN-001"},
        {"prod_id": "PROD-12345", "sn": "SN-002"},
        {"prod_id": "PROD-67890", "sn": "SN-003"},
    ]
    
    # 批量获取证书
    for device in devices:
        cert_path = cert_mgr.get_device_certificate(
            prod_id=device["prod_id"],
            sn=device["sn"]
        )
        print(f"  设备 {device['sn']}: {cert_path}")


def example_multiple_cert_types():
    """示例3: 获取不同类型的证书"""
    print("\n" + "="*60)
    print("示例3: 获取不同类型的证书")
    print("="*60)
    
    cert_mgr = CertificateManager()
    
    prod_id = "PROD-12345"
    sn = "SN-MULTI-001"
    
    # 获取不同类型的证书
    cert_types = ["dac", "pai", "root"]
    
    for cert_type in cert_types:
        cert_path = cert_mgr.get_device_certificate(
            prod_id=prod_id,
            sn=sn,
            cert_type=cert_type
        )
        print(f"  {cert_type.upper()} 证书: {cert_path}")


def example_cache_management():
    """示例4: 缓存管理"""
    print("\n" + "="*60)
    print("示例4: 缓存管理")
    print("="*60)
    
    cert_mgr = CertificateManager()
    
    # 获取一些证书
    cert_mgr.get_device_certificate("PROD-11111", "SN-CACHE-001")
    cert_mgr.get_device_certificate("PROD-22222", "SN-CACHE-002")
    
    # 查看缓存的证书
    print("\n当前缓存的证书:")
    cached = cert_mgr.list_cached_certificates()
    for dev_id, certs in cached.items():
        print(f"\n  设备 {dev_id}:")
        for cert in certs:
            print(f"    - {cert['name']} ({cert['size']} bytes)")
    
    # 可以选择清除缓存（取消注释以执行）
    # cert_mgr.clear_cache()  # 清除所有缓存
    # cert_mgr.clear_cache(dev_id="PROD-11111_xxx")  # 清除指定设备缓存


def example_real_world_integration():
    """示例5: 实际项目集成场景"""
    print("\n" + "="*60)
    print("示例5: 实际项目集成场景")
    print("="*60)
    
    class DeviceAuthenticator:
        """设备认证器 - 模拟实际项目中的使用"""
        
        def __init__(self):
            self.cert_mgr = CertificateManager(cache_dir="/tmp/cert")
        
        def authenticate_device(self, prod_id: str, sn: str) -> bool:
            """
            认证设备
            
            Args:
                prod_id: 产品ID
                sn: 设备序列号
                
            Returns:
                认证是否成功
            """
            print(f"\n正在认证设备: ProdID={prod_id}, SN={sn}")
            
            # 1. 获取设备证书
            cert_path = self.cert_mgr.get_device_certificate(prod_id, sn)
            
            if not cert_path:
                print("  ✗ 无法获取设备证书")
                return False
            
            # 2. 验证证书（这里是模拟）
            print(f"  ✓ 证书已加载: {cert_path}")
            print(f"  ✓ 正在验证证书...")
            
            # TODO: 实际的证书验证逻辑
            # - 验证证书签名
            # - 检查证书有效期
            # - 验证证书链
            
            print(f"  ✓ 设备认证成功!")
            return True
        
        def provision_device(self, prod_id: str, sn: str):
            """配置设备"""
            if self.authenticate_device(prod_id, sn):
                print(f"  → 开始设备配置流程...")
                # 执行配置操作
            else:
                print(f"  → 设备认证失败，无法配置")
    
    # 使用设备认证器
    authenticator = DeviceAuthenticator()
    
    # 认证并配置设备
    authenticator.provision_device(
        prod_id="PROD-REAL-001",
        sn="SN-DEVICE-12345"
    )
    
    # 再次认证（从缓存快速获取）
    authenticator.authenticate_device(
        prod_id="PROD-REAL-001",
        sn="SN-DEVICE-12345"
    )


def example_error_handling():
    """示例6: 错误处理"""
    print("\n" + "="*60)
    print("示例6: 错误处理")
    print("="*60)
    
    cert_mgr = CertificateManager()
    
    # 模拟获取证书失败的场景
    # 在实际使用中，云端API可能会失败
    cert_path = cert_mgr.get_device_certificate(
        prod_id="INVALID-PROD",
        sn="INVALID-SN"
    )
    
    if cert_path:
        print(f"证书路径: {cert_path}")
    else:
        print("处理失败场景: 使用备用方案或重试")


if __name__ == "__main__":
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*15 + "证书管理器 - 完整示例" + " "*15 + "║")
    print("╚" + "="*58 + "╝")
    
    # 运行所有示例
    example_basic_usage()
    example_advanced_usage()
    example_multiple_cert_types()
    example_cache_management()
    example_real_world_integration()
    example_error_handling()
    
    print("\n" + "="*60)
    print("所有示例运行完成!")
    print("="*60)
    print("\n提示: 缓存目录位于 /tmp/cert")
    print("可以通过 ls -la /tmp/cert 查看缓存的证书文件\n")
