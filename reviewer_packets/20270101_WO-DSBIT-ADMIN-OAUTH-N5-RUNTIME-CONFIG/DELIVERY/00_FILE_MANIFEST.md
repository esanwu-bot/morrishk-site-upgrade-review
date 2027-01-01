# 文件变更清单与 SHA-256（N5 R2 commit `54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b`）

> 当前有效版本为 **REV2（业务 commit `54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b`）**。历史 R0 / R1 审核提交 `6a1199ab1b34b651c21730127fa9937c63802a07`、`893fa12a97e4ea2faa7bbdccb3a3d8bb00488f07` 均完整保留在审核分支 git 历史中。包根 `REV1_CHANGELOG.md`（位于 `DELIVERY/REV1_CHANGELOG.md`）与 `DELIVERY/REV2_CHANGELOG.md` 分别对应 R1、R2 修订记录。

- 对比基线（N4 commit）：`0aa637cc871efad7bb909c7829d7066071d9721a`
- 目标提交（N5 R2 commit）：`54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b`（`0aa637cc` ← `2c9b566` ← `4180eed` ← `54ed51f`）
- 相对 N4 基线变更文件：**4 个**，总体 `4 files changed, 479 insertions(+), 10 deletions(-)`。

## 1. 相对 N4 基线变更文件与提交内文件字节 SHA-256（R2）

| 文件路径 | 状态 | 增删行 | 文件内容 SHA-256（R2 提交内字节） | 变更说明 |
|---|---|---|---|---|
| `admin/run_pilot_admin.py` | M | +20 / -2 | `af06bd559c7b5cd90e5615bed9b0b24208e2e4eb399b168c9e2b3f1346a6c20f` | 动态认证横幅与端口解析辅助函数（R0 引入，R1/R2 未改） |
| `admin/src/dsbit_admin/app.py` | M | +3 / -1 | `83af0689bac0ac3e3a184ad698b253946fc4d5dfe609e62ab036cc64b6d18c3b` | `create_admin_app` 新增 `seed_test_users: bool = True`（R0 引入，R1/R2 未改） |
| `admin/src/dsbit_admin/pilot_runtime.py` | M | +56 / -7 | `451b440a9c58af1aaf54847de7a8936df20a8c22ce64055b290f8ba87a5a957b` | env 认证/OIDC 映射；真实模式 Issuer/Client ID 必填非空；真实模式对 bind_port 与 env 端口分别强制 8090（R2）；`pilot_auth_mode` 动态化；真实模式 `seed_test_users=False` |
| `admin/tests/test_n5_runtime_config.py` | A | +400 / -0 | `4e77612222c55b7233aa1d51c7952abdca8605092baa44bfabe4d487ac348cfd` | 42 项 N5 测试（原 23 + R1 净增 15 + R2 新增 4） |

## 2. R2 增量文件（相对 R1 `4180eed`，仅这 2 个文件）

| 文件路径 | 增删行 | 文件内容 SHA-256（R2 提交内字节） |
|---|---|---|
| `admin/src/dsbit_admin/pilot_runtime.py` | +11 / -6 | `451b440a9c58af1aaf54847de7a8936df20a8c22ce64055b290f8ba87a5a957b` |
| `admin/tests/test_n5_runtime_config.py` | +27 / -0 | `4e77612222c55b7233aa1d51c7952abdca8605092baa44bfabe4d487ac348cfd` |

## 3. 审核包内 diff / patch / git bundle
- **R2 增量（R1 → R2）**：`n5_rev2_4180eed_to_54ed51f.diff`（`.patch` 内容相同，方便习惯 patch 后缀工具的用户）。
- **全量 N5（N4 基线 → R2）**：`n5_0aa637c_to_54ed51f.diff`。
- **R2 单提交 `format-patch`**：`n5_commit_54ed51f.patch`（含 commit message 与 `4180eed..54ed51f` diff）。
- **Git bundle**：`n5_branch_0aa637c_to_54ed51f.bundle`（含 `2c9b566`、`4180eed`、`54ed51f` 三个 N5 提交，前提为 N4 `0aa637cc871efad7bb909c7829d7066071d9721a`，`git bundle verify` 通过；`git fetch <bundle> refs/heads/feat/wo-dsbit-readiness-01-n5-runtime-config:refs/tags/n5-r2-local-verify` 可取回核对 SHA）。

## 4. 包内 SHA-256 清单规则
- `DELIVERY/SHA256SUMS.txt`：`DELIVERY/` 下除自身外全部文件的 SHA-256（相对 `DELIVERY/`）。
- 包根 `SHA256SUMS.txt`：除根 `SHA256SUMS.txt` 与根 `SHA256SUMS_VERIFICATION.txt` 外全部文件的 SHA-256（相对包根）。
- 包内 `.gitattributes` 为 `* -text`，已按 `git show HEAD:` 对象字节复核一致。
