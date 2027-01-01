# N5 Review Packet REV2 修订说明（单一边界补齐：端口冲突双方向检查）

> `REV1_CHANGELOG.md` 与 `DELIVERY/REV2_CHANGELOG.md`（即本文件）分别记录 R1 与 R2 修订；**当前有效送审版本以本文件的 R2 commit `54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b` 为准**。

## 1. 修订对应关系
- N4 基线：`0aa637cc871efad7bb909c7829d7066071d9721a`（不变）
- R0 业务 commit：`2c9b56671b76f9cc396c9ee641df44c9989536ee`
- R1 业务 commit：`4180eedc851963f6a7997c92ed7248fa914baeb9`（上一审核提交 `893fa12a97e4ea2faa7bbdccb3a3d8bb00488f07` 对应）
- **R2 当前送审业务 commit：`54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b`**（父提交即 `4180eedc851963f6a7997c92ed7248fa914baeb9`，业务分支 `feat/wo-dsbit-readiness-01-n5-runtime-config`，仅本地提交，未推送业务仓库）
- 审核历史链：`origin/main` ← `6a1199ab1b34b651c21730127fa9937c63802a07`（R0 包）← `893fa12a97e4ea2faa7bbdccb3a3d8bb00488f07`（R1 包）← 本次新审核 commit（普通 push，无 rebase、无 force push、旧历史完整保留）。
- N5 当前状态：**`OWNER_ACCEPTANCE_PENDING`**（未改任何 Owner 字段/状态）。N6：`NOT_GRANTED`。

## 2. 本轮唯一修正点（端口双来源独立检查）
- 上轮遗留边界：`build_pilot_admin_settings` 原先先看 `bind_port` 是否传入，传入时完全忽略 `DS_PILOT_ADMIN_PORT`，因此 `bind_port=8090` + `DS_PILOT_ADMIN_PORT="8095"` 会被接受。
- R2 修正（仅 `pilot_runtime.py` 内 `build_pilot_admin_settings` 端口段）：真实模式下**分别检查两个显式来源**，任一显式值为非 `8090` 即抛 `ValueError`；随后才按原优先级计算有效端口。修改后的完整端口代码段如下（一字不差摘自 R1→R2 提交内文件）：

```python
    raw_port = source.get("DS_PILOT_ADMIN_PORT", "").strip()
    if not local_test:
        if bind_port is not None and int(bind_port) != REAL_OIDC_DEFAULT_PORT:
            raise ValueError("Real OIDC mode requires port 8090 (bind_port must be 8090)")
        if raw_port and int(raw_port) != REAL_OIDC_DEFAULT_PORT:
            raise ValueError("Real OIDC mode requires port 8090 (DS_PILOT_ADMIN_PORT must be 8090)")
    if bind_port is not None:
        port = int(bind_port)
    elif raw_port:
        port = int(raw_port)
    else:
        port = DEFAULT_PILOT_ADMIN_PORT if local_test else REAL_OIDC_DEFAULT_PORT
```

- 行为确认：
  - 真实模式 `bind_port=8090` + `DS_PILOT_ADMIN_PORT="8095"` / `"8092"` / `"abc"` → **全部抛 `ValueError`**；
  - 真实模式 `bind_port=8095` + `DS_PILOT_ADMIN_PORT="8090"`（反方向）及单独非 8090 → 仍然抛 `ValueError`（R1 测试继续保留通过）；
  - 真实模式两者均显式为 `8090` 或仅默认（未给）→ 正常返回 `bind_port=8090`；
  - 模拟模式 `bind_port=8090` + `DS_PILOT_ADMIN_PORT="8095"` → 返回 `bind_port=8090`（保留模拟模式 `bind_port` 参数优先的原行为，不抛错）。
- `build_pilot_admin_app` 与 `run_pilot_admin.py` 均无需改动：前者在 `settings` 阶段就抛错（早于 store 创建与 `uvicorn.run`）；后者 `main()` 先 `resolve_bind_port()` 得到端口后立即传入 `build_pilot_admin_app(..., bind_port=port)`，若环境变量是 `8095` 传给 `bind_port` 同样被拒。

## 3. 严格两文件范围核对
R1→R2 增量只改了以下 2 个文件（合计 +38 / -6）：
- `admin/src/dsbit_admin/pilot_runtime.py`：+11 / -6
- `admin/tests/test_n5_runtime_config.py`：+27 / -0

`app.py`、`run_pilot_admin.py`、`auth.py`、`oidc.py`、`admin_oidc.py`、`config.py` 在 R1→R2 中的 diff 全部为 **0 行**。

## 4. 测试与回归（R2 提交后 HEAD `54ed51f3df…` 实测）
- 新增 4 个测试用例（`env_port` 参数化 `8095/8092/abc` 3 个用例 + 双 `8090` 允许与模拟优先级保留 1 个用例），N5 专项测试由 38 项增至 **42 项**（`n5_new_tests_collect_only.txt` 列出全部 42 个 node ID）：
  - 专项实跑：**`42 passed`**（`n5_new_tests_r2_run.log`）；
  - 全量回归：**`317 passed, 13 skipped, 0 failed`**（313 + 4 = 317；日志 `pytest_admin_n5_r2_committed.log`，3 个 warning 与之前一致）。
- 测试源码 SHA-256 与 R2 提交内 blob 一致：`4e77612222c55b7233aa1d51c7952abdca8605092baa44bfabe4d487ac348cfd`。

## 5. 快速审阅材料
- **R2 增量 diff（R1 `4180eed` → R2 `54ed51f`，推荐先看）**：`DELIVERY/EVIDENCE/changes/n5_rev2_4180eed_to_54ed51f.diff`
- N4 → N5(R2) 全量 diff：`DELIVERY/EVIDENCE/changes/n5_0aa637c_to_54ed51f.diff`
- 历史说明：R1 时期的 `n5_rev1_2c9b566_to_4180eed.diff` 等旧文件名在本分支 HEAD 中已被 R2 对应文件替换以免歧义；其原始字节仍完整保留在上一审核提交 `893fa12a97e4ea2faa7bbdccb3a3d8bb00488f07` 中（可用 `git show 893fa12a97e4ea2faa7bbdccb3a3d8bb00488f07:<路径>` 读取）。
