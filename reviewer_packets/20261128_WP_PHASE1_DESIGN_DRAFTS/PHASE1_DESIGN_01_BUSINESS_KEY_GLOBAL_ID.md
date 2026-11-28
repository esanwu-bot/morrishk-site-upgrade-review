# Phase 1 设计草案 1：Product Business Key / Global Product ID 技术设计

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-PHASE1-DESIGN-001 |
| 状态 | **DESIGN_DRAFT — NOT_APPROVED — NOT_IMPLEMENTED** |
| 性质 | 纯文档设计准备；不是代码、不是实施授权；供未来 S2 申请引用 |
| 依据 | B5 冻结规范 v0.8.1（commit `7ad5941`，算法版本 `b5-min-v0.2`，冻结记录 commit `f469e1d`，权威性经 N-1 裁定 `20a103f` 确认）；Phase 0 盘点（commit `12c12e2`） |

## 1. 目标

把已冻结的 B5 归一化规则（Brand/MPN 字符串规范化算法、Product Business Key 计算公式——两者均在 B5 v0.8.1 冻结范围内）接入 `icpdf-extractor` 代码仓库；并在此基础上，设计本文档自行提出的 `identity_status` 四值状态机（`RESOLVED`/`PENDING_BRAND`/`NEEDS_REVIEW`/`INVALID_INPUT`）与 `brand_trust_status` 枚举——这两者**不属于 B5 冻结范围**，是本草案新增的设计提案，取值逻辑依赖 D-01 等尚待裁定的字段。当前代码仓库中 **0 处**实现上述任一内容（Phase 0 §2 已核验）。

> **边界澄清（2026-11-29 Reviewer 第二次复核后补）**：上一段已将 `identity_status`/`brand_trust_status` 从“已冻结的 B5 规则”中移出，标注为本草案提案，不在 B5 冻结范围内——与下文 §3 的声明一致，全文不再存在“已冻结”与“未冻结”的并列或冲突表述。

## 2. 现状复用与差距

| 现有代码 | 可复用部分 | 差距 |
|---|---|---|
| `domain/product.py` `Product` 模型 | `product_id`、`document_id`、`requested_mpn`、`normalized_mpn`、`manufacturer` 字段结构可作为"文档内产品记录"基础 | 无 `brand_raw`/`brand_norm`/`brand_trust_status`/`identity_status`/`product_business_key`/`rule_version` 字段 |
| `parser/logical_evidence.py` `source_instance_id()` | 确定性 ID 生成模式：`canonical_json`（`sort_keys=True, separators=(",",":")`) + SHA-256 + 截断 | B5 v0.8.1 §5 的 Business Key 公式结构相同（canonical JSON + SHA-256 + 前缀），**可复用同一模式**，但 B5 要求 `pbk1_` 前缀、**不截断**（保留完整 SHA-256 以降低碰撞风险，与 `source_instance_id` 的 32 位截断不同） |
| `parser/logical_attribution.py` evidence attribution 的 all-or-nothing 事务模式 | 写入前全部校验、校验失败不改变任何已有状态的模式 | Business Key 生成涉及的"仅 `RESOLVED` 时生成"约束可参考同一事务边界思路 |
| `storage/run_store.py` | run 级不可变存储（`run already exists, refusing to overwrite`） | 不提供跨 run 的产品主记录查找；Global ID 需要跨 run（跨文档）持久化，这是全新能力，不能从 `RunStore` 直接扩展 |

## 3. 建议的领域对象（设计草案，字段命名待实现前最终确认）

```python
# 设计草案，非最终代码；命名可能随实现调整
class ProductIdentity(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    brand_raw: str | None = None
    brand_norm: str | None = None          # 条件必填：仅 identity_status 判定后填充
    brand_source: str | None = None        # 条件必填
    brand_trust_status: Literal["TRUSTED", "UNVERIFIED", "MISSING", "REJECTED"]
    mpn_raw: NonEmptyStr                   # 恒必填
    mpn_norm: str | None = None            # 条件必填：仅 identity_status=RESOLVED 时
    identity_status: Literal["RESOLVED", "PENDING_BRAND", "NEEDS_REVIEW", "INVALID_INPUT"]
    rule_version: NonEmptyStr              # 当前为 "b5-min-v0.2"
    product_business_key: str | None = None  # 条件必填：仅 RESOLVED 时
    product_uid: str | None = None         # 内部代理键，不由 MPN/Brand 计算
```

> **声明**：`identity_status`、`brand_trust_status` 两个枚举及其取值规则均为本草案设计提案，不在 B5 v0.8.1 冻结范围内；`brand_trust_status=TRUSTED` 的判定依据待 D-01 裁定后确定。

字段约束（逐条对应 B5 v0.8.1 与 48_ OD-47-06/07）：

1. 仅 `brand_trust_status = TRUSTED` 且归一化通过 → `identity_status = RESOLVED`，此时才允许生成 `product_business_key`；
2. `product_business_key` 公式：`"pbk1_" + SHA256(canonical_json({schema, rule_version, brand_norm, mpn_norm}))`，`rule_version` 固定取当前冻结值 `b5-min-v0.2`；
3. 调用方**不得**提供 `brand_norm`/`mpn_norm`/`identity_status=RESOLVED`，这些必须由归一化函数重新计算（B5 v0.8.1 §5 约束 5）；
4. `Document.manufacturer`（即现有 `Product.manufacturer` 字段）**不得**自动映射为可信 Brand（48_ OD-47-06 约束）。

## 4. Global Product ID 设计方向（未裁定部分明确标注）

当前 `product_id = prod-{document_id}`，与单文档绑定（Phase 0 §2 已核验，对应 `28_/06` 第 2 项 FAIL）。

| 子问题 | 设计方向 | 裁定状态 |
|---|---|---|
| Global ID 的生成方式 | 候选：对 `product_business_key` 做稳定映射（相同 `(brand_norm, mpn_norm, rule_version)` → 相同 Global ID） | **草案，非最终**；29_ 中无专门字段对应此项，需确认是否落入 D-01/D-02 范畴 |
| 跨文档合并时机 | B5 v0.8.1 §1 Stage B/C/D/E 只产生单次归一化结果；跨文档关联候选生成属于 Phase 2 范畴，不在本设计内 | 见设计草案 2 |
| 旧 `product_id=prod-{document_id}` 兼容 | 需要保留映射关系用于历史数据迁移 | **未裁定**：是否需要迁移脚本、迁移范围，均属存储/实施范围，S2 签发前不展开 |

## 5. 明确排除事项

1. 不在本文档中实现任何代码；
2. 不运行 CAND-09 或任何测试；
3. 不创建数据库表或执行迁移；
4. 不修改 `pipeline.py` 或其字节快照（该文件受 B-1 范围约束，Phase 0 §3 已标注）；
5. 不裁定 P2（`BRAND_TRUST_INVALID`，仍 `PROPOSED`，排除在 B5 冻结范围外，§8.1 四条边界继续有效）；本设计中涉及 `brand_trust_status` 的任何逻辑，均不得将 P2 对应分支实现为可执行代码。

## 6. 本设计留给 S2 申请的范围条目（供后续申请引用，不自我批准）

- 条目 A：新增 `ProductIdentity` 领域模型（不改 `Product.manufacturer` 等既有字段语义）；
- 条目 B：新增 Brand/MPN 归一化函数（接入 B5 v0.8.1 §2 算法）；
- 条目 C：新增 `product_business_key` 计算函数；
- 条目 D：Global ID 生成方式（标注为**设计方向，非最终**，若实施需另行确认映射规则）。
