# WP-06-02 VG-0 文档勘误与阶段复核响应（R1）

- 文档性质：执行方编制的文档勘误与 Reviewer 阶段性意见响应；不是 Owner 决策记录，不构成 VG-0 重新执行，也不构成 27 项验证用例启动确认。
- 基准审核提交：`8d11ee3429896209c23210fd167cbd6371e7b2ff`（父提交 `3361198e42c150377f04cfb6ca3b755a0e545b02`）。
- 对应修订包：`reviewer_packets/20261225_WP-06-02_VG0_EXECUTION_R1/`。
- 处理范围：仅处理 Reviewer 指出的 A/B/C 三项一致性问题；不重新执行 VG-0，不修改产品代码，不运行 pytest，不启动 27 项验证用例。

## 1. 保持不变的关键基线

| 项目 | 状态 | SHA-256 |
|---|---|---|
| VG-0 正式报告 `VG0_ADMISSION_REPORT.json` | 未修改 | `e08fd75b244b80eab7b7b9b43fabf3e6eed2e540b856bd97a8d7d5b05b4e9412` |
| `WP-06-02_VG0_ADMISSION_CHECKLIST_DRAFT.md` | 未修改（保持 Original 固定版） | `2a21c9b6c5fbd542a1d7d1caff049347ebb6bf4b72a62c3aca338da8a6e4d017` |
| VG-0 结果 | 保持 `PASS_WITH_DISCLOSURE`；30/30 True、0 False | — |
| 27 项验证用例 | 全部 `NOT_RUN`、`executed=FALSE` | — |
| Owner 对 27 项用例的启动确认 | 未给出，保持 `PENDING` | — |

## 2. 三项勘误

### E-01 / Reviewer 问题 A：VG0-07 清单文字路径

- 原清单文字（`WP-06-02_VG0_ADMISSION_CHECKLIST_DRAFT.md` 的 `VG0-07`）：`<VERIFY_ROOT>\baseline\src-a250c59`。
- 已接受规划路径与实际创建、实际执行路径：`<VERIFY_ROOT>\src-a250c59`（本次 `VERIFY_ROOT=F:\DsBit-Validation\WP-06-02`，即 `F:\DsBit-Validation\WP-06-02\src-a250c59`）。
- 处理方式：不改动已固定的 VG-0 清单及其哈希 `2a21c9b6c5fbd542a1d7d1caff049347ebb6bf4b72a62c3aca338da8a6e4d017`；以本勘误为准，明确 `<VERIFY_ROOT>\src-a250c59` 是唯一权威路径。后续执行不得在 `baseline\src-a250c59` 与 `src-a250c59` 之间自行选择。
- 影响判断：VG0-07 实际核对与报告采用的都是 `<VERIFY_ROOT>\src-a250c59`；此修订只修正清单文字歧义，不改变 VG-0 的 30/30 结果，不需要重新执行 VG-0。

### E-02 / Reviewer 问题 B：README “唯一披露”表述

- 修订内容：将 `README_WP06_02_VG0_EXECUTION.md` 第 2 节标题“唯一披露”改为“唯一影响准入判定的文档路径披露”。
- 事实口径：`VG0_ADMISSION_REPORT.json` 的 `disclosures` 共 5 项：
  1. VG0-07 路径文字不一致（唯一影响准入判定的文档路径披露）；
  2. 敏感前缀字面量仅出现在规则定义、追踪表标题和基线 summary 元数据，基线 `event_json` 与对象载荷扫描零命中；
  3. VG-0 未启动任何 27 项验证用例，27 个项目录为骨架且状态 `NOT_RUN`；
  4. H 盘既有 `H:\backup` 与 `H:\morrishk_backup` 未触碰，仅创建并写入 `H:\DsBit-Validation-Recovery\WP-06-02`；
  5. `process_registry.json` 记录了短生命周期脚本但未持久化其 OS PID；VG-0 无常驻测试 worker、无终止动作，27 项测试阶段须按 `VG0-24` 登记每个 worker。
- 影响判断：报告 JSON 原本即列出 5 项披露，无需修改报告；仅纠正 README 的摘要措辞。

### E-03 / Reviewer 问题 C：恢复回读报告编号说明

- 修订文件：`evidence/VG0/RESTORE_READ_VERIFY_REPORT.json`。
- 原 `purpose` 误写为 `VG0-19 readability check from the H: recovery copy ...`；VG0-19 在正式报告中是“合成凭据与密钥规则”，本报告实际被 VG0-15 引用，用于证明 H 盘恢复副本可读取。
- 修正后 `purpose`：`VG0-15 readability check from the H: recovery copy via a disposable local copy; not a 27-case restore execution.`
- 同时增加 `purpose_correction` 字段记录 E-03 勘误；`recorded_at_utc`、`ok`、`report`、快照路径和临时回读路径均未改动。`harness/vg0_restore_read_check.py` 的输出说明同步更正，避免未来重跑再次写错编号；本次未重新运行该脚本。
- 影响范围：只修正证据归属说明，不改变回读结果；`RESTORE_READ_VERIFY_REPORT.json` 新 SHA-256 为 `43ce1b0817476805844ad6600b632d3d246bcad62ef03a928dbc41b1bf77839b`；`harness/vg0_restore_read_check.py` 新 SHA-256 为 `801cc7ae3864027a741d58a1d6950d4e5e1c79e883e57fad2baff547ee5c1b8b`。

## 3. 校验清单同步

因 E-03 修改了证据文件，按原规则重新生成：

| 文件 | SHA-256 |
|---|---|
| `evidence/VG0/EVIDENCE_SHA256SUMS.txt` | `d61268a2d0ac752d1268c7054a2cb7420e3a131575074ca0fce159d41a71659b` |
| `evidence/EVIDENCE_SHA256SUMS.txt` | `edad1a2dbf78b52934ff513098f2a5969c69d0ce88756c2df1d2c9381587fef7` |

R1 包级 `SHA256SUMS.txt` 在包组装完成后生成；R1 包包含本勘误文档、更新后的 README、修正后的证据文件与重新生成的清单。

## 4. 对 Reviewer 后续要求的保留

- 敏感数据扫描报告的范围仍仅为 VG-0 合成基线，不替代 27 项验证期间逐用例的审计载荷、对象文件、报告和异常响应扫描。
- VG-0 的 `process_registry.json` 未持久化短生命周期脚本 OS PID 的情况仍按原执行说明保留；进入 CR 等需要强制终止 worker 的用例前，必须逐项登记 worker PID、可执行路径、父 PID 和启动时间。
- 本次修订不改变 VG-0 的 `PASS_WITH_DISCLOSURE` 结论，不改变 27 项用例 `NOT_RUN` 状态，也不替代 Reviewer 的最终复核和 Owner 对启动 27 项用例的明确确认。