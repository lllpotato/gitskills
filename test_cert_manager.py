#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
证书管理器测试脚本
用于验证证书管理器的各项功能
"""

import os
import sys
import time
from pathlib import Path

# 导入证书管理器
from cert_manager import CertificateManager, get_certificate


class TestCertificateManager:
    """证书管理器测试类"""
    
    def __init__(self):
        self.test_cache_dir = "/tmp/cert_test"
        self.cert_mgr = CertificateManager(cache_dir=self.test_cache_dir)
        self.passed = 0
        self.failed = 0
    
    def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "="*70)
        print(" "*20 + "证书管理器测试套件")
        print("="*70 + "\n")
        
        # 清理测试环境
        self.setup()
        
        # 运行测试
        self.test_basic_fetch()
        self.test_cache_hit()
        self.test_multiple_devices()
        self.test_multiple_cert_types()
        self.test_device_id_generation()
        self.test_cache_management()
        self.test_convenience_function()
        self.test_file_permissions()
        
        # 清理测试环境
        self.teardown()
        
        # 输出测试结果
        self.print_summary()
    
    def setup(self):
        """测试前准备"""
        print("🔧 准备测试环境...")
        if Path(self.test_cache_dir).exists():
            import shutil
            shutil.rmtree(self.test_cache_dir)
        Path(self.test_cache_dir).mkdir(parents=True, exist_ok=True)
        print("✓ 测试环境准备完成\n")
    
    def teardown(self):
        """测试后清理"""
        print("\n🧹 清理测试环境...")
        if Path(self.test_cache_dir).exists():
            import shutil
            shutil.rmtree(self.test_cache_dir)
        print("✓ 测试环境清理完成\n")
    
    def assert_true(self, condition, message):
        """断言为真"""
        if condition:
            self.passed += 1
            print(f"  ✓ {message}")
            return True
        else:
            self.failed += 1
            print(f"  ✗ {message}")
            return False
    
    def assert_not_none(self, value, message):
        """断言不为空"""
        return self.assert_true(value is not None, message)
    
    def assert_exists(self, path, message):
        """断言文件存在"""
        return self.assert_true(Path(path).exists(), message)
    
    def test_basic_fetch(self):
        """测试1: 基本证书获取"""
        print("📝 测试1: 基本证书获取")
        
        cert_path = self.cert_mgr.get_device_certificate(
            prod_id="TEST-001",
            sn="SN-001"
        )
        
        self.assert_not_none(cert_path, "证书路径不为空")
        self.assert_exists(cert_path, "证书文件已创建")
        
        # 验证证书内容
        if cert_path:
            with open(cert_path, 'r') as f:
                content = f.read()
                self.assert_true(
                    "BEGIN CERTIFICATE" in content,
                    "证书内容格式正确"
                )
                self.assert_true(
                    "TEST-001" in content,
                    "证书包含正确的产品ID"
                )
        print()
    
    def test_cache_hit(self):
        """测试2: 缓存命中"""
        print("📝 测试2: 缓存命中测试")
        
        # 第一次获取（从云端）
        start = time.time()
        cert_path1 = self.cert_mgr.get_device_certificate(
            prod_id="TEST-002",
            sn="SN-002"
        )
        time1 = time.time() - start
        
        # 第二次获取（从缓存）
        start = time.time()
        cert_path2 = self.cert_mgr.get_device_certificate(
            prod_id="TEST-002",
            sn="SN-002"
        )
        time2 = time.time() - start
        
        self.assert_true(cert_path1 == cert_path2, "两次获取的路径相同")
        self.assert_true(time2 < time1, "缓存获取更快")
        
        print(f"  ℹ️  首次获取: {time1:.4f}秒")
        print(f"  ℹ️  缓存获取: {time2:.4f}秒")
        print()
    
    def test_multiple_devices(self):
        """测试3: 多设备支持"""
        print("📝 测试3: 多设备支持")
        
        devices = [
            ("TEST-003", "SN-001"),
            ("TEST-003", "SN-002"),
            ("TEST-004", "SN-001"),
        ]
        
        cert_paths = []
        for prod_id, sn in devices:
            cert_path = self.cert_mgr.get_device_certificate(prod_id, sn)
            cert_paths.append(cert_path)
        
        # 验证所有证书路径都不相同
        unique_paths = set(cert_paths)
        self.assert_true(
            len(unique_paths) == len(devices),
            f"为 {len(devices)} 个设备生成了不同的证书"
        )
        
        # 验证所有证书文件都存在
        all_exist = all(Path(p).exists() for p in cert_paths if p)
        self.assert_true(all_exist, "所有证书文件都已创建")
        print()
    
    def test_multiple_cert_types(self):
        """测试4: 多种证书类型"""
        print("📝 测试4: 多种证书类型")
        
        cert_types = ["dac", "pai", "root"]
        cert_paths = {}
        
        for cert_type in cert_types:
            cert_path = self.cert_mgr.get_device_certificate(
                prod_id="TEST-005",
                sn="SN-001",
                cert_type=cert_type
            )
            cert_paths[cert_type] = cert_path
        
        # 验证不同类型的证书
        self.assert_true(
            len(cert_paths) == len(cert_types),
            f"成功获取 {len(cert_types)} 种证书类型"
        )
        
        for cert_type, cert_path in cert_paths.items():
            self.assert_true(
                f"{cert_type}.cert" in cert_path,
                f"证书文件名包含类型: {cert_type}"
            )
        print()
    
    def test_device_id_generation(self):
        """测试5: 设备ID生成"""
        print("📝 测试5: 设备ID生成")
        
        # 相同的输入应该生成相同的设备ID
        dev_id1 = self.cert_mgr._generate_device_id("TEST-006", "SN-001")
        dev_id2 = self.cert_mgr._generate_device_id("TEST-006", "SN-001")
        
        self.assert_true(
            dev_id1 == dev_id2,
            "相同输入生成相同的设备ID"
        )
        
        # 不同的输入应该生成不同的设备ID
        dev_id3 = self.cert_mgr._generate_device_id("TEST-006", "SN-002")
        
        self.assert_true(
            dev_id1 != dev_id3,
            "不同输入生成不同的设备ID"
        )
        
        # 验证设备ID格式
        self.assert_true(
            dev_id1.startswith("TEST-006_"),
            "设备ID包含产品ID前缀"
        )
        print()
    
    def test_cache_management(self):
        """测试6: 缓存管理"""
        print("📝 测试6: 缓存管理")
        
        # 创建一些缓存
        self.cert_mgr.get_device_certificate("TEST-007", "SN-001")
        self.cert_mgr.get_device_certificate("TEST-007", "SN-002")
        
        # 列出缓存
        cached = self.cert_mgr.list_cached_certificates()
        
        self.assert_true(
            len(cached) >= 2,
            f"缓存中有 {len(cached)} 个设备"
        )
        
        # 清除所有缓存
        result = self.cert_mgr.clear_cache()
        
        self.assert_true(result, "缓存清除成功")
        
        # 验证缓存已清空
        cached_after = self.cert_mgr.list_cached_certificates()
        self.assert_true(
            len(cached_after) == 0,
            "缓存已完全清空"
        )
        print()
    
    def test_convenience_function(self):
        """测试7: 便捷函数"""
        print("📝 测试7: 便捷函数")
        
        # 使用便捷函数获取证书
        cert_path = get_certificate("TEST-008", "SN-001")
        
        self.assert_not_none(cert_path, "便捷函数返回证书路径")
        self.assert_exists(cert_path, "便捷函数创建的证书文件存在")
        print()
    
    def test_file_permissions(self):
        """测试8: 文件权限"""
        print("📝 测试8: 文件权限")
        
        cert_path = self.cert_mgr.get_device_certificate(
            "TEST-009",
            "SN-001"
        )
        
        if cert_path:
            # 获取文件权限
            stat_info = os.stat(cert_path)
            file_mode = oct(stat_info.st_mode)[-3:]
            
            self.assert_true(
                file_mode == "600",
                f"证书文件权限正确 (实际: {file_mode}, 期望: 600)"
            )
        print()
    
    def print_summary(self):
        """打印测试摘要"""
        print("="*70)
        print(" "*25 + "测试结果摘要")
        print("="*70)
        
        total = self.passed + self.failed
        pass_rate = (self.passed / total * 100) if total > 0 else 0
        
        print(f"\n  总测试数: {total}")
        print(f"  ✓ 通过: {self.passed}")
        print(f"  ✗ 失败: {self.failed}")
        print(f"  通过率: {pass_rate:.1f}%")
        
        if self.failed == 0:
            print("\n  🎉 所有测试通过！")
        else:
            print(f"\n  ⚠️  有 {self.failed} 个测试失败")
        
        print("\n" + "="*70 + "\n")


def main():
    """主函数"""
    tester = TestCertificateManager()
    tester.run_all_tests()


if __name__ == "__main__":
    main()
