# 设备证书管理系统

一个支持从云端获取设备证书并缓存到本地的证书管理模块。

## 功能特性

- ✅ **智能缓存**: 本地有证书则直接使用，没有则从云端获取
- ✅ **自动管理**: 自动创建缓存目录和管理证书文件
- ✅ **多设备支持**: 根据 ProdID 和 SN 区分不同设备
- ✅ **多证书类型**: 支持 DAC、PAI、Root 等不同类型证书
- ✅ **易于集成**: 提供简单的 API 接口，方便集成到现有项目
- ✅ **安全设计**: 证书文件权限控制，防止未授权访问

## 项目结构

```
.
├── cert_manager.py              # 核心证书管理模块（桩函数版本）
├── cert_manager_with_api.py     # 集成真实云端API的版本
├── example_usage.py             # 完整使用示例
├── quickstart.py                # 快速开始脚本
├── test_cert_manager.py         # 测试套件
├── config.example.py            # 配置文件示例
├── .gitignore                   # Git忽略文件配置
└── README.md                    # 项目文档（本文件）
```

## 一分钟快速体验

运行快速开始脚本：

```bash
python3 quickstart.py
```

或运行完整示例：

```bash
python3 example_usage.py
```

运行测试套件：

```bash
python3 test_cert_manager.py
```

## 快速开始

### 基本使用

```python
from cert_manager import get_certificate

# 获取设备证书（自动处理缓存）
cert_path = get_certificate(
    prod_id="PROD-12345",
    sn="SN-ABC-001"
)

if cert_path:
    print(f"证书路径: {cert_path}")
    # 使用证书进行后续操作
```

### 高级使用

```python
from cert_manager import CertificateManager

# 创建证书管理器实例
cert_mgr = CertificateManager(cache_dir="/tmp/cert")

# 获取 DAC 证书
dac_cert = cert_mgr.get_device_certificate(
    prod_id="PROD-12345",
    sn="SN-ABC-001",
    cert_type="dac"
)

# 获取 PAI 证书
pai_cert = cert_mgr.get_device_certificate(
    prod_id="PROD-12345",
    sn="SN-ABC-001",
    cert_type="pai"
)

# 列出所有缓存的证书
cached = cert_mgr.list_cached_certificates()
for dev_id, certs in cached.items():
    print(f"设备 {dev_id}:")
    for cert in certs:
        print(f"  - {cert['name']}: {cert['path']}")

# 清除缓存
cert_mgr.clear_cache()  # 清除所有
# cert_mgr.clear_cache(dev_id="xxx")  # 清除指定设备
```

## API 文档

### CertificateManager 类

#### 初始化

```python
cert_mgr = CertificateManager(cache_dir="/tmp/cert")
```

**参数:**
- `cache_dir` (str): 本地缓存目录路径，默认为 `/tmp/cert`

#### 主要方法

##### get_device_certificate()

获取设备证书路径（优先从本地缓存获取，没有则从云端拉取）

```python
cert_path = cert_mgr.get_device_certificate(
    prod_id="PROD-12345",
    sn="SN-ABC-001",
    cert_type="dac"
)
```

**参数:**
- `prod_id` (str): 产品ID
- `sn` (str): 设备序列号
- `cert_type` (str): 证书类型，默认为 "dac"

**返回:**
- `str`: 证书文件的本地路径
- `None`: 获取失败

##### list_cached_certificates()

列出所有已缓存的证书

```python
cached = cert_mgr.list_cached_certificates()
```

**返回:**
- `Dict[str, list]`: 缓存的证书信息字典

##### clear_cache()

清除缓存

```python
cert_mgr.clear_cache()              # 清除所有缓存
cert_mgr.clear_cache(dev_id="xxx")  # 清除指定设备缓存
```

**参数:**
- `dev_id` (str, optional): 设备ID，如果指定则仅清除该设备的缓存

**返回:**
- `bool`: 操作是否成功

### 便捷函数

#### get_certificate()

快速获取设备证书的便捷函数

```python
from cert_manager import get_certificate

cert_path = get_certificate(prod_id="PROD-12345", sn="SN-ABC-001")
```

## 工作流程

```
┌─────────────────────────────────────────────────────────┐
│  调用 get_device_certificate(prod_id, sn)              │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
         ┌────────────────┐
         │  检查本地缓存  │
         └────────┬───────┘
                  │
         ┌────────┴────────┐
         │                 │
    存在 │                 │ 不存在
         ▼                 ▼
    ┌─────────┐      ┌──────────────┐
    │返回路径 │      │ 从云端获取    │
    └─────────┘      └──────┬───────┘
                            │
                            ▼
                     ┌──────────────┐
                     │ 缓存到本地    │
                     └──────┬───────┘
                            │
                            ▼
                     ┌──────────────┐
                     │  返回路径     │
                     └──────────────┘
```

## 缓存目录结构

```
/tmp/cert/
├── PROD-12345_a1b2c3d4e5f6/
│   ├── dac.cert
│   ├── pai.cert
│   └── root.cert
├── PROD-67890_1a2b3c4d5e6f/
│   ├── dac.cert
│   └── pai.cert
└── ...
```

每个设备的证书存储在独立的目录中，目录名由产品ID和唯一标识组成。

## 集成到实际项目

### 步骤1: 替换云端API调用

修改 `cert_manager.py` 中的 `_fetch_certificate_from_cloud()` 方法：

```python
def _fetch_certificate_from_cloud(self, prod_id: str, sn: str, cert_type: str) -> Optional[str]:
    """从云端获取证书"""
    import requests
    
    # 替换为实际的云端API
    response = requests.post(
        f"{CLOUD_API_URL}/api/v1/certificates",
        json={
            "prod_id": prod_id,
            "sn": sn,
            "cert_type": cert_type
        },
        headers={
            "Authorization": f"Bearer {API_TOKEN}"
        }
    )
    
    if response.status_code == 200:
        return response.json()["certificate"]
    else:
        return None
```

### 步骤2: 配置API端点

```python
# config.py
CLOUD_API_URL = "https://your-cloud-api.com"
API_TOKEN = "your-api-token"
CERT_CACHE_DIR = "/tmp/cert"
```

### 步骤3: 在项目中使用

```python
from cert_manager import CertificateManager

class YourDeviceManager:
    def __init__(self):
        self.cert_mgr = CertificateManager()
    
    def setup_device(self, prod_id, sn):
        # 获取证书
        cert_path = self.cert_mgr.get_device_certificate(prod_id, sn)
        
        if cert_path:
            # 使用证书进行设备配置
            self._configure_device_with_cert(cert_path)
```

## 运行示例

### 运行核心模块测试

```bash
python cert_manager.py
```

### 运行完整示例

```bash
python example_usage.py
```

### 查看缓存的证书

```bash
ls -la /tmp/cert
```

## 注意事项

1. **桩函数替换**: 当前 `_fetch_certificate_from_cloud()` 是桩函数，实际使用时需要替换为真实的云端API调用

2. **错误处理**: 建议在实际项目中增加更完善的错误处理和日志记录

3. **安全性**: 
   - 证书文件权限默认设置为 `0o600`（仅所有者可读写）
   - 建议在生产环境中使用更安全的存储方式（如加密存储）

4. **缓存过期**: 当前实现没有缓存过期机制，可根据需要添加证书有效期检查

5. **并发安全**: 如果在多线程/多进程环境中使用，需要添加文件锁机制

## 扩展功能建议

- [ ] 添加证书有效期检查和自动更新
- [ ] 支持证书吊销列表（CRL）检查
- [ ] 添加证书链验证
- [ ] 支持多种证书格式（PEM、DER、PKCS12等）
- [ ] 添加证书指纹计算和验证
- [ ] 实现分布式缓存支持
- [ ] 添加 Prometheus 监控指标

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。
