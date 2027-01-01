# 文件变更清单与 SHA-256（N5 R1 commit `4180eedc851963f6a7997c92ed7248fa914baeb9`）

> 当前有效版本为 **REV1（commit `4180eedc851963f6a7997c92ed7248fa914baeb9`）**。原 R0（`2c9b56671b76f9cc396c9ee641df44c9989536ee`）对应的旧 diff/patch/bundle 已从本分支工作树替换以消除歧义，原字节仍完整保存在上一审核提交 `6a1199ab1b34b651c21730127fa9937c63802a07` 中；本次在包内新增了专门的 R0→R1 增量 diff（`n5_rev1_2c9b566_to_4180eed.diff`）。

- 对比基线（N4 commit）：`0aa637cc871efad7bb909c7829d7066071d9721a`
- 目标提交（N5 R1 commit）：`4180eedc851963f6a7997c92ed7248fa914baeb9`（父提交 `2c9b56671b76f9cc396c9ee641df44c9989536ee`，父提交 `0aa637cc` 链）
- 相对 N4 基线变更文件总数：**4**，总体 `4 files changed, 447 insertions(+), 10 deletions(-)`。

## 1. 相对 N4 基线变更文件与提交内文件字节 SHA-256（R1）

| 文件路径 | 状态 | 增删行 | 文件内容 SHA-256（R1 提交内字节） | 变更说明 |
|---|---|---|---|---|
| `admin/run_pilot_admin.py` | M | +20 / -2 | `af06bd559c7b5cd90e5615bed9b0b24208e2e4eb399b168c9e2b3f1346a6c20f` | 动态认证横幅与端口解析辅助函数（R0 引入，R1 未改） |
| `admin/src/dsbit_admin/app.py` | M | +3 / -1 | `83af0689bac0ac3e3a184ad698b253946fc4d5dfe609e62ab036cc64b6d18c3b` | `create_admin_app` 新增 `seed_test_users: bool = True`（R0 引入，R1 未改） |
| `admin/src/dsbit_admin/pilot_runtime.py` | M | +51 / -7 | `a6facff1afb69d4dad7d877092abf66791807b6fad0daef1420914453d65c778` | env 认证/OIDC 映射；真实模式强制 8090 且强制非空 Issuer/Client ID（R1 修正）；`pilot_auth_mode` 动态化；真实模式 `seed_test_users=False` |
| `admin/tests/test_n5_runtime_config.py` | A | +373 / -0 | `ba03ba57cbb9b01db0e3147c70cdd795305d6b2c20a3c5de4884465b8a16d1a3` | 38 项 N5 测试（原 23 项 + R1 新增/更新 15 项边界用例） |

机器可读完整元数据：`DELIVERY/EVIDENCE/changes/changed_files.json`。

## 2. R1 增量文件（相对 R0 `2c9b566`）

| 文件路径 | 增删行 | 文件内容 SHA-256（R1 提交内字节） |
|---|---|---|
| `admin/src/dsbit_admin/pilot_runtime.py` | +6 / -0 | `a6facff1afb69d4dad7d877092abf66791807b6fad0daef1420914453d65c778` |
| `admin/tests/test_n5_runtime_config.py` | +67 / -2 | `ba03ba57cbb9b01db0e3147c70cdd795305d6b2c20a3c5de4884465b8a16d1a3` |

## 3. 审核包内 diff / patch / git bundle
- **R1 增量（R0 → R1）**：`n5_rev1_2c9b566_to_4180eed.diff` 与 `n5_rev1_2c9b566_to_4180eed.patch`（仅 2 文件）。
- **全量 N5（N4 基线 → R1）**：`n5_0aa637c_to_4180eed.diff` 与单提交 `n5_commit_4180eed.patch`（注：单提交 patch 仅为 `4180eed` 对 `2c9b566` 的提交描述；相对 N4 的完整单提交合集请用完整 diff 或 bundle）。
- **Git bundle**：`n5_branch_0aa637c_to_4180eed.bundle`（引用 `refs/heads/feat/wo-dsbit-readiness-01-n5-runtime-config`，包含 `2c9b566` 与 `4180eed`，前提提交为 N4 `0aa637cc871efad7bb909c7829d7066071d9721a`，`git bundle verify` 通过）。取回方式：`git fetch <bundle文件> refs/heads/feat/wo-dsbit-readiness-01-n5-runtime-config:refs/tags/n5-r1-local-verify`（取回 tip 应为 `4180eedc851963f6a7997c92ed7248fa914baeb9`）。

## 4. 包内 SHA-256 清单规则
- `DELIVERY/SHA256SUMS.txt`：`DELIVERY/` 下除自身外全部文件的 SHA-256（相对 `DELIVERY/`）。
- 包根 `SHA256SUMS.txt`：除根 `SHA256SUMS.txt` 与根 `SHA256SUMS_VERIFICATION.txt` 外全部文件的 SHA-256（相对包根，含 `DELIVERY/SHA256SUMS.txt`）。
- 包内 `.gitattributes` 为 `* -text`，git 不做换行规范化，已按 git blob 字节核对一致。
