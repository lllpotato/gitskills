#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速开始脚本
演示证书管理器的基本使用方法
"""

from cert_manager import CertificateManager, get_certificate


def main():
    """主函数"""
    print("\n" + "="*60)
    print(" "*15 + "证书管理器 - 快速开始")
    print("="*60 + "\n")
    
    # 方式1: 使用便捷函数（最简单）
    print("方式1: 使用便捷函数")
    print("-" * 60)
    
    cert_path = get_certificate(
        prod_id="MY-PRODUCT-001",
        sn="DEVICE-SN-12345"
    )
    
    if cert_path:
        print(f"✓ 证书已获取: {cert_path}\n")
        
        # 读取并显示证书内容
        with open(cert_path, 'r') as f:
            print("证书内容:")
            print(f.read())
    else:
        print("✗ 获取证书失败\n")
    
    print("\n" + "="*60)
    
    # 方式2: 使用证书管理器实例（更多控制）
    print("\n方式2: 使用证书管理器实例")
    print("-" * 60)
    
    # 创建证书管理器
    cert_mgr = CertificateManager(cache_dir="/tmp/cert")
    
    # 获取不同类型的证书
    print("\n获取不同类型的证书:")
    for cert_type in ["dac", "pai", "root"]:
        cert_path = cert_mgr.get_device_certificate(
            prod_id="MY-PRODUCT-001",
            sn="DEVICE-SN-12345",
            cert_type=cert_type
        )
        print(f"  {cert_type.upper()}: {cert_path}")
    
    # 再次获取（从缓存）
    print("\n再次获取（从缓存，速度更快）:")
    cert_path = cert_mgr.get_device_certificate(
        prod_id="MY-PRODUCT-001",
        sn="DEVICE-SN-12345"
    )
    print(f"  证书路径: {cert_path}")
    
    # 查看所有缓存的证书
    print("\n查看缓存的证书:")
    cached = cert_mgr.list_cached_certificates()
    for dev_id, certs in cached.items():
        print(f"\n  设备: {dev_id}")
        for cert in certs:
            print(f"    - {cert['name']}")
            print(f"      路径: {cert['path']}")
            print(f"      大小: {cert['size']} bytes")
            print(f"      时间: {cert['mtime']}")
    
    print("\n" + "="*60)
    print("\n💡 提示:")
    print("  - 证书会自动缓存到 /tmp/cert 目录")
    print("  - 本地有缓存则直接使用，没有则从云端获取")
    print("  - 运行 'python3 test_cert_manager.py' 查看更多测试")
    print("  - 查看 example_usage.py 了解更多使用场景")
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()
