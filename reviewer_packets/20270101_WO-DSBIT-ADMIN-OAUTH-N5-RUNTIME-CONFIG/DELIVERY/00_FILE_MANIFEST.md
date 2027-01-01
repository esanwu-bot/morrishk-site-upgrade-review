# 文件变更清单与 SHA-256（N5 commit `2c9b56671b76f9cc396c9ee641df44c9989536ee`）

- 对比基线（N4 commit）：`0aa637cc871efad7bb909c7829d7066071d9721a`
- 目标提交（N5 commit）：`2c9b56671b76f9cc396c9ee641df44c9989536ee`（父提交即为 `0aa637cc871efad7bb909c7829d7066071d9721a`）
- 变更文件总数：**4**（3 个修改 + 1 个新增），合计 **+376 / -10**。

## 1. 相对 N4 基线变更文件与提交内文件字节 SHA-256

| 文件路径 | 状态 | 增删行 | 文件内容 SHA-256（N5 提交内字节） | 变更说明 |
|---|---|---|---|---|
| `admin/run_pilot_admin.py` | M | +20 / -2 | `af06bd559c7b5cd90e5615bed9b0b24208e2e4eb399b168c9e2b3f1346a6c20f` | 动态认证横幅与端口解析辅助函数（模拟输出保持原文）；不自动加载 `.env` |
| `admin/src/dsbit_admin/app.py` | M | +3 / -1 | `83af0689bac0ac3e3a184ad698b253946fc4d5dfe609e62ab036cc64b6d18c3b` | `create_admin_app` 新增 `seed_test_users: bool = True`，默认行为不变；`False` 时跳过种子用户写入 |
| `admin/src/dsbit_admin/pilot_runtime.py` | M | +45 / -7 | `d00bdbae0b5f1826b7401f13f6f9a58011daa3ec4dea66f5f7edfd782ddedaef` | 读取 `DS_PILOT_*` 认证/OIDC 环境变量；默认模拟兼容；真实模式默认端口 8090；`pilot_auth_mode` 动态化；真实模式 `seed_test_users=False` |
| `admin/tests/test_n5_runtime_config.py` | A | +308 / -0 | `e9088ee89bf10aa5eee40529a29c172a9d8b2acf5db4b2f568de7c6e5a430118` | 新增 23 项 N5 运行时配置与模式切换测试（无 PG / 无真 Secret / 无网络监听） |

机器可读完整元数据（含 git blob SHA-1）：`DELIVERY/EVIDENCE/changes/changed_files.json`。

## 2. 审核包内 diff / patch / git bundle
- `DELIVERY/EVIDENCE/changes/n5_0aa637c_to_2c9b566.diff`：`git diff 0aa637cc871efad7bb909c7829d7066071d9721a 2c9b56671b76f9cc396c9ee641df44c9989536ee` 完整输出（22269 字节）。
- `DELIVERY/EVIDENCE/changes/n5_commit_2c9b566.patch`：`git format-patch -1 2c9b56671b76f9cc396c9ee641df44c9989536ee --stdout`（含 commit message 与单提交 diff，22861 字节）。
- `DELIVERY/EVIDENCE/changes/n5_0aa637c_to_2c9b566.bundle`：`git bundle create ... 0aa637cc871efad7bb909c7829d7066071d9721a..feat/wo-dsbit-readiness-01-n5-runtime-config` 生成的增量 git bundle（包内记录引用 `refs/heads/feat/wo-dsbit-readiness-01-n5-runtime-config`，前提提交为基线 `0aa637cc871efad7bb909c7829d7066071d9721a`），`git bundle verify` 已通过（输出见同目录 `bundle_verify.txt`）。持有基线提交的仓库可用 `git fetch <bundle文件> refs/heads/feat/wo-dsbit-readiness-01-n5-runtime-config:refs/tags/n5-local-verify` 直接取回原生 git commit 并核对 SHA 等于 `2c9b56671b76f9cc396c9ee641df44c9989536ee`。

## 3. 明确未修改 / 未触碰项
- `auth.py`、`oidc.py`、`admin_oidc.py`、`config.py`、`static/app.js`、`.env.example` 在 N5 提交中相对 N4 基线 diff 全为 0 行；未新增 `.env`。
- 未修改 Keycloak、Realm、Client、用户、Flow、MFA；未改 Owner 验收状态；未连接 PG；未触发 N6。

## 4. 包内 SHA-256 清单规则
- `DELIVERY/SHA256SUMS.txt`：哈希 `DELIVERY/` 下所有文件（不含 `SHA256SUMS.txt` 自身），路径相对 `DELIVERY/`。
- 包根 `SHA256SUMS.txt`：哈希整个审核包内除根目录 `SHA256SUMS.txt`、`SHA256SUMS_VERIFICATION.txt` 之外的所有文件（含 `DELIVERY/SHA256SUMS.txt`），路径相对包根目录。
- 各 `SHA256SUMS_VERIFICATION.txt` 记录 Python `hashlib.sha256` 逐文件复算结果（包内 `.gitattributes` 为 `* -text`，保证 git 不做 CRLF 转换，SHA-256 按字节稳定可复算）。
