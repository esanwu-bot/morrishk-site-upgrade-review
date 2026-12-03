# product.read 最小读取契约草案 v3（修正lifecycle_status处理方式）

| 字段 | 内容 |
|---|---|
| 文档性质 | **契约草案**——修正v2中把D-21"CONFIRMED+ACTIVE组合规则"误写为单一枚举值`CONFIRMED_ACTIVE`的问题；本轮冻结已明确字段，暂缓lifecycle_status完整定义 |
| 依据 | v2（commit `e7b1d94`，保留不覆盖）；Owner对lifecycle_status处理方式的修正确认（2026-12-03对话记录） |
| 状态 | `DRAFT — CONSISTENCY_CHECKED_v2 — AWAITING_FREEZE_DECISION` |
| 创建时间 | 2026-12-03 |

---

## 一、本轮修正内容

**v2的问题**：将D-21的"CONFIRMED+ACTIVE"组合判定规则，误写为`lifecycle_status`字段的一个枚举值`CONFIRMED_ACTIVE`。

**D-21原文澄清**：
- `CONFIRMED`：身份确认状态（与`identity_status`相关维度）；
- `ACTIVE`：生命周期状态（`lifecycle_status`维度）；
- "仅CONFIRMED+ACTIVE状态参与唯一性约束"是一条**组合判定规则**，不是单一的API状态值。

**修正方式**：
1. 不在本轮定义完整的`lifecycle_status`枚举；
2. 不新增`CONFIRMED_ACTIVE`作为任何字段的枚举值；
3. 在契约备注中记录D-21的唯一性约束规则（而非把规则编码为状态值）；
4. 生命周期状态的完整枚举及API呈现方式留待有权威依据时再处理。

## 二、完整响应结构（草案v3）

### 2.1 成功响应（200）

```json
{
  "uid": "<string|null>",
  "pbk1": "<string|null>",
  "brand": "<string>",
  "mpn": "<string>",
  "identity_status": {
    "brand_status": "<CONFIRMED|PENDING_BRAND>",
    "mpn_status": "<CONFIRMED|PENDING>"
  },
  "document_id": "<string>",
  "document_version": "<string|null>",
  "normalizer_version": "<string>"
}
```

**注**：`lifecycle_status`字段本轮**不纳入**响应结构，不在v3中出现，待后续有权威枚举依据时再补充设计（而非在没有依据时先占个位）。

### 2.2 错误响应（403）

```json
{
  "error": {
    "code": "FORBIDDEN",
    "message": "The caller is not authorized to access this resource.",
    "correlation_id": "corr-example-001"
  }
}
```

## 三、字段级一致性检查（v3，移除lifecycle_status后）

| 字段 | 依据 | 一致性检查结果 |
|---|---|---|
| `uid` | D-08、D-20第4条、D-22第2条 | 一致。`identity_status.brand_status`或`mpn_status`任一不是`CONFIRMED`时，`uid`/`pbk1`必须为`null` |
| `pbk1` | 同上 | 同上规则适用 |
| `brand`/`mpn` | D-01、D-03、Scope v2 §2 | 一致，未确认身份仍可返回解析出的原始文本，不代表身份已确认 |
| `identity_status.brand_status` | D-01、D-12 | 一致。枚举值：`CONFIRMED`、`PENDING_BRAND` |
| `identity_status.mpn_status` | D-20 | 一致。枚举值：`CONFIRMED`、`PENDING` |
| `document_id` | D-11第2条 | 一致，契约层面须声明"文档处理标识，非产品身份标识" |
| `document_version` | D-11第4/5条 | 一致，`null`表示无可靠版本依据 |
| `normalizer_version` | Scope v2 §2版本信息要求 | 一致，格式留待实现阶段定义 |

## 四、契约备注——D-21唯一性约束规则（记录规则，非编码为状态值）

> 本API返回的身份数据遵循D-21已确立的唯一性约束规则：仅同时满足"身份已确认（`identity_status`两个维度均为`CONFIRMED`）"与"生命周期状态为活跃（ACTIVE，具体定义留待后续补充）"的记录，才参与正式业务自然键的唯一性约束。此规则**不在本契约中编码为任何API可见的状态值**，仅作为后台唯一性检查逻辑的说明性备注。

## 五、v3相对v2的变更摘要

| 变更 | 说明 |
|---|---|
| 移除`lifecycle_status`字段 | v2中该字段枚举值不完整且误写`CONFIRMED_ACTIVE`，v3直接移除该字段，不在响应结构中占位 |
| 新增§四契约备注 | 用文字说明D-21的组合判定规则，不编码为状态值，避免把数据库约束逻辑误变成API状态设计 |
| 其余字段 | 与v2一致，未变更 |

## 六、不变事项（效力边界重申）

本契约草案**不构成**：

1. Contract Freeze（`CONTRACT_FROZEN`仍为`NO`）；
2. API实现、部署或生产接入授权；
3. `PRODUCT_READ_API_IMPLEMENTATION`的授权——仍为`NOT_AUTHORIZED`；
4. 对完整生命周期状态枚举的裁定——该部分明确留待后续；
5. S2/B-1/`STORAGE_AUTHORIZATION`/五道Gate现状的改变。

## 七、治理边界（重申）

| 项目 | 状态 |
|---|---|
| S2 | `NOT_ISSUED` |
| B-1 | `NOT_GRANTED` |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` |
| 五道Gate | 全部`NO` |
| `PRODUCT_READ_API_IMPLEMENTATION` | `NOT_AUTHORIZED` |
| OWNER_DECIDED | 26（D-01~D-23、D-28、D-29、D-41） |
| OPEN | 23 |

## 八、文件性质说明

本文件由执行方（AWS Quick）根据Owner对lifecycle_status处理方式的修正意见整理。本文件是契约草案，修正了v2中把数据库约束规则误编码为API状态值的问题；v1/v2均保留不覆盖。
