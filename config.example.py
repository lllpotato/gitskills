#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件示例
复制此文件为 config.py 并填入实际的配置值
"""

# ============ 云端API配置 ============

# 云端API基础URL
CLOUD_API_URL = "https://your-cloud-api.example.com"

# API认证Token（根据实际云端API的认证方式配置）
API_TOKEN = "your-api-token-here"

# 或者使用API Key + Secret的方式
API_KEY = "your-api-key"
API_SECRET = "your-api-secret"

# ============ 证书缓存配置 ============

# 本地证书缓存目录
CERT_CACHE_DIR = "/tmp/cert"

# 缓存过期时间（秒），None表示永不过期
CERT_CACHE_EXPIRE = None  # 或者设置为: 86400 * 30  # 30天

# ============ 证书类型配置 ============

# 支持的证书类型
CERT_TYPES = {
    "dac": "Device Attestation Certificate",
    "pai": "Product Attestation Intermediate Certificate",
    "root": "Root Certificate"
}

# ============ 超时配置 ============

# API请求超时时间（秒）
API_TIMEOUT = 30

# 连接超时时间（秒）
CONNECT_TIMEOUT = 10

# ============ 重试配置 ============

# 最大重试次数
MAX_RETRY_COUNT = 3

# 重试间隔（秒）
RETRY_INTERVAL = 1

# ============ 日志配置 ============

# 是否启用详细日志
VERBOSE_LOGGING = True

# 日志级别：DEBUG, INFO, WARNING, ERROR
LOG_LEVEL = "INFO"

# 日志文件路径（None表示不写入文件）
LOG_FILE = None  # 或者: "/var/log/cert_manager.log"

# ============ 安全配置 ============

# 证书文件权限（八进制）
CERT_FILE_MODE = 0o600  # 仅所有者可读写

# 是否验证SSL证书
VERIFY_SSL = True

# ============ 高级配置 ============

# 并发获取证书的最大数量
MAX_CONCURRENT_FETCH = 5

# 是否启用本地缓存压缩
ENABLE_CACHE_COMPRESSION = False

# 设备ID生成算法：md5, sha256
DEVICE_ID_ALGORITHM = "md5"
