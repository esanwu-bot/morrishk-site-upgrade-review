# WP-06-02 VG-0 执行规则与回归基线记录

- 记录时间（UTC）：2026-12-25T00:06:00Z（UTC+8 08:06）
- 适用工作包：WP-06-02
- 授权窗口：2026-12-25 08:00:00–12:00:00（UTC+8）

## 1. 状态判定纪律（VG0-28）

1. 单项验证用例状态仅允许：`PASS`、`FAIL`、`BLOCKED`、`NOT_RUN`。
2. `PASS_WITH_DISCLOSURE` 仅用于关口或最终报告审查结论，不能用于单项用例状态。
3. 披露不豁免硬断言失败；不得用通过率抵消失败用例。
4. 未执行项必须如实标记 `NOT_RUN`；证据不足或环境条件不满足时标记 `BLOCKED`。
5. 不得为通过验收而手工修复测试环境或产品代码；缺陷按 OD-8 记录并停止未授权修复。
6. 27 项验证用例在 VG-0 PASS 并获 Owner 明确确认启动前不得执行。

## 2. 证据规则（VG0-26 / VG0-27）

- 证据目录：`F:\DsBit-Validation\WP-06-02\evidence\`；VG-0 汇总证据在 `evidence\VG0\`。
- 27 项主用例已建立 `evidence\<case_id>\` 骨架，包含：
  `case_result.json`、`commands.log`、`stdout.log`、`stderr.log`、
  `report_before.json`、`report_after.json`、`EVIDENCE_SHA256SUMS.txt`。
- 用例范围：`CR-01`~`06`（6）、`CF-01`~`05`（5）、`BR-01`~`04`（4）、
  `TI-01`~`06`（6，`TI-03` 含 14 个逻辑子用例）、`FC-01`~`06`（6），共 27 项。
- 映射表：`evidence\VG0\TRACEABILITY_MATRIX.csv`，当前所有用例状态 `NOT_RUN`、`executed=FALSE`。
- 哈希：原始文件字节 SHA-256；文本使用 UTF-8 LF；清单路径使用正斜杠；按 ASCII 路径排序。
- 敏感哨兵：`CANARY_SECRET_` 仅用于禁止泄露上下文；`SYNTH_TOKEN_NEVER_REAL_` 仅作为合成 token 前缀。
  VG-0 基线载荷与对象文件扫描零命中；规则说明/扫描器定义中出现前缀名不视为载荷泄露。

## 3. 回归基线命令与已知失败口径（VG0-29）

执行位置：被测源码树 `F:\DsBit-Validation\WP-06-02\src-a250c59`，设置：

```powershell
$env:PYTHONPATH='F:\DsBit-Validation\WP-06-02\src-a250c59;F:\DsBit-Validation\WP-06-02\src-a250c59\src'
$env:PYTHONDONTWRITEBYTECODE='1'
```

### 3.1 相关 ACC 测试集（VG-4 必须 0 失败）

```powershell
& 'D:\Program Files (x86)\python\python.exe' -m pytest -o addopts='' -q --tb=short `
  tests/unit/test_audit_store_acc.py `
  tests/unit/test_audit_store_config.py `
  tests/integration/test_product_read_audit_store.py `
  tests/integration/test_product_read_audit.py `
  tests/unit/test_product_read_config.py
```

### 3.2 全量测试

```powershell
& 'D:\Program Files (x86)\python\python.exe' -m pytest -o addopts='' -q --tb=short
```

### 3.3 已知基线失败（仅作披露，不修改断言或源码）

- 唯一已知全量失败：`tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`
- 原因：Windows `core.autocrlf=true` 导致工作树 CRLF 字节与授权快照 LF 字节 SHA-256 不一致。
- 允许并应补跑 `git archive` 的 LF 纯净导出树上的该单项测试作为归因证据；两次结果分别记录。
- `src/icpdf/parser/pipeline.py` 提交 blob SHA-256：
  `3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`
- 交付方记录 CRLF 工作树字节 SHA-256：
  `86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5`
- 相关 5 个 ACC 文件必须 0 失败；任何新的非 CRLF 基线失败使 `VG-4` 不通过。
- 执行前未运行 pytest；上述数字来自已接受规划工单的基线披露，未作为本环境实测结果。