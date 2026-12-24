# WP-06-01 第一版实施文件清单

工单：`WO-WP-06-01-IMPLEMENTATION-01`
应用基线：`96ec641547880910ec3989c3f797d666291e0067`
补充设计基线：`d3cc7aaed8936a425e6b57256f0ddeb44c121aa0`
交付形态：第一版功能实施与非生产集成验证（本地参考实现）

## 修改的既有文件

| 文件 | 变更内容 |
| --- | --- |
| `.env.example` | 补充 ACC 数据库、对象目录、保留天数可选配置示例 |
| `src/icpdf/api/app.py` | `create_app` 增加 `audit_store` 注入；与 `audit_sink` 互斥 |
| `src/icpdf/api/config.py` | 解析可选 `ICPDF_PRODUCT_READ_AUDIT_ACC_DB`、`..._AUDIT_OBJECT_DIR`、`..._AUDIT_RETENTION_DAYS`，保持旧配置兼容 |
| `src/icpdf/api/handlers.py` | `product.read` 接入 PRE/终态审计 store，保留旧 sink 路径并实现 fail-closed |
| `src/icpdf/api/server.py` | 配置 ACC store 时装配 `AuditCommitCoordinator`，否则继续装配旧 `JsonLineAuditSink` |

## 新增实现文件

| 文件 | 用途 |
| --- | --- |
| `src/icpdf/api/migrations/002_audit_store_schema.sql` | SQLite 本地审计存储 schema（ACC 状态、事件、闭合、单飞行 intent、manifest、事务日志） |
| `src/icpdf/api/audit_store/__init__.py` | 模块公开导出 |
| `src/icpdf/api/audit_store/models.py` | 数据模型、异常、保留策略、D-15 字段约束与验证报告 |
| `src/icpdf/api/audit_store/object_store.py` | 对象存储协议与本地 write-once 实现 |
| `src/icpdf/api/audit_store/schema.py` | schema SQL 加载器 |
| `src/icpdf/api/audit_store/acc.py` | ACC 领导者/fencing（含 T1 open intent fencing token 校验）、提交协议、幂等、闭合仲裁、恢复与完整性交叉校验（`event_json`/`object_sha256`/`payload_hash`/Manifest `records`/`commit_seq`/`status`/`closures` 元数据绑定） |

## 新增测试文件

| 文件 | 测试数 | 用途 |
| --- | --- | --- |
| `tests/unit/test_audit_store_acc.py` | 27 | ACC、序列、幂等、闭合、fencing（含跨 epoch intent 拒绝）、恢复、并发、SQLite 载荷与审计元数据（`status`/`commit_seq`/Manifest/其它列）篡改交叉校验、保留策略 |
| `tests/unit/test_audit_store_config.py` | 13 | 新旧配置校验与本地入口装配 |
| `tests/integration/test_product_read_audit_store.py` | 14 | `product.read` 正常/拒绝/失败/并发/恢复接入及敏感信息排除 |

## 新增交付文档

| 文件 | 用途 |
| --- | --- |
| `docs/wp-06-01-implementation-20261224/IMPLEMENTATION_NOTES.md` | 实现说明、D-15 字段映射、配置、本地部署与恢复说明、边界 |
| `docs/wp-06-01-implementation-20261224/TEST_AND_INTEGRITY_REPORT.md` | 测试命令/结果、覆盖矩阵、完整性验证与未验证边界 |
| `docs/wp-06-01-implementation-20261224/IMPLEMENTATION_FILE_MANIFEST.md` | 本文件清单 |
| `docs/wp-06-01-implementation-20261224/IMPLEMENTATION_COMPLETION_REPORT.md` | 实施完成报告、实际范围、验证方法、未完成与 Owner 待决事项 |
| `docs/wp-06-01-implementation-20261224/SHA256SUMS.txt` | 上述全部变更/新增文件及文档（不含本清单自身）的 SHA-256 |

## 校验方式

`SHA256SUMS.txt` 的哈希按 **Git 提交 blob 的原始字节**（LF 行尾）计算，不包含自身；全部路径相对仓库根目录。

```bash
# 在支持 LF 检出且带 sha256sum 的环境（例如 Linux 克隆）执行
sha256sum -c docs/wp-06-01-implementation-20261224/SHA256SUMS.txt
```

在 Windows 工作树（Git `core.autocrlf` 可能将既有文件转换为 CRLF）上核对提交 blob：

```powershell
@'
import hashlib, subprocess
from pathlib import Path
root = Path(".")
for line in Path("docs/wp-06-01-implementation-20261224/SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
    expected, rel = line.split("  ", 1)
    data = subprocess.check_output(["git", "show", f"HEAD:{rel}"])
    assert hashlib.sha256(data).hexdigest() == expected, rel
print("SHA256SUMS committed blobs verified")
'@ | python -
```

说明：`SHA256SUMS.txt` 不包含自身；本次提交中的 18 个受校验文件路径均使用 `/` 分隔。Windows 工作树上的换行差异不影响 Git blob 校验。