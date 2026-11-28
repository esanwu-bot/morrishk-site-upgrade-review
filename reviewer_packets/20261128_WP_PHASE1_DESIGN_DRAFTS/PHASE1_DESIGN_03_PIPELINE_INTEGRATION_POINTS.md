# Phase 1 设计草案 3：Phase 3 Pipeline 接入点设计

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-PHASE1-DESIGN-003 |
| 状态 | **DESIGN_DRAFT — NOT_APPROVED — NOT_IMPLEMENTED** |
| 性质 | 纯文档设计准备；不修改现有解析代码 |
| 依据 | Phase 0 盘点（commit `12c12e2`）§1 现有能力清单；`parser/pipeline.py`、`parser/logical_evidence.py`、`parser/logical_decision.py` 现状（本次只读复核） |

## 1. 目标

设计如何把 Product Identity 候选匹配接入现有解析流水线，**不重写**现有解析器（Roadmap Phase 3 原文要求："接入已有文档解析能力，而不是重写整个解析系统"）。

## 2. 现有流水线结构（只读复核确认）

`pipeline.py` 的 `parse_pdf(pdf_path, requested_mpn, runs_root, *, dpi, run_id, config_path)` 当前流程（Phase 0 §1 已列出相关模块）：

```
load_pdf → render_page → extract_text_blocks → build_candidates
    → detect_tables_with_evidence → build_table
    → logical_evidence（§5 证据生成） → logical_decision（§6 决策）
    → RunStore 写入（run_manifest.json 等）
```

该流程当前**只接受 `requested_mpn` 字符串**，不接受 Brand 输入（Phase 0 §2 已核验：`parse_pdf` 签名无 Brand 参数）。

## 3. 建议接入点（设计方向，不修改代码）

| 接入点 | 位置 | 设计方向 | 对现有流程的影响 |
|---|---|---|---|
| A. 输入扩展 | `parse_pdf` 调用层 | 新增可选参数（如 `brand_hint: str \| None`），**不改变现有 `requested_mpn` 必填参数的语义**；若省略则 `brand_trust_status` 默认为 `MISSING` | 向后兼容：现有调用方式不受影响 |
| B. Evidence 后处理 | `logical_evidence.py` 产出之后 | 在现有证据产出完成后，新增一个独立步骤：对 `Product.normalized_mpn` 与可选 Brand 输入执行设计草案 1 的归一化与 `identity_status` 判定 | 不修改 `logical_evidence.py`/`logical_decision.py` 内部逻辑，作为流水线的新增下游步骤 |
| C. 产物持久化 | `RunStore.write_json` | 新增 `product_identity.json` 产物，记录 `ProductIdentity`（设计草案 1）的计算结果，**写入方式复用现有 `RunStore` 的 run 级不可变写入机制**，不改 `RunStore` 代码本身 | 复用现有存储模式，不新增持久化层代码（跨 run 查询属于 Phase 2 范畴） |
| D. 跨文档关联触发 | Pipeline 之外 | 每次 run 产出 `product_business_key` 后，交由 Phase 2 的关联候选生成逻辑处理（不在本 Pipeline 内实现，避免解析流程承担跨文档职责） | 保持 Pipeline 单文档处理边界不变 |

## 4. 快照锁定的影响（重要限制，须单独授权）

`pipeline.py` 当前受字节快照测试锁定（`tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`，授权快照 `PIPELINE_A3_W1_SHA256 = 3394bb66…bef0a`）。

**接入点 A（修改 `parse_pdf` 签名）会改变 `pipeline.py` 的字节内容，触发快照不匹配**。按此前核验（CAND-09 相关裁定链），修改该文件需要单独的 **B-1 执行授权**，不在 S2 签发范围内自动包含。

接入点 B、C、D 设计为"流水线外的新增步骤"，**不修改 `pipeline.py` 本身**，因此不直接触发快照问题；但若要让 `parse_pdf` 直接调用新步骤（而非由外部调用方串联），仍需修改 `pipeline.py`，同样落入 B-1 范围。

## 5. 明确排除事项

1. 不修改 `pipeline.py`、`logical_evidence.py`、`logical_decision.py` 或任何现有文件；
2. 不运行 CAND-09 或任何测试；
3. 不新增代码文件；
4. 本设计中标注的"接入点 A"涉及 B-1 范围，S2 申请若要落实该接入点，须同时说明是否需要配套的 B-1 执行授权申请（两者为不同授权，不得混同）。
