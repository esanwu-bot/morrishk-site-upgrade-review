# product.read 最小读取契约草案 v2（三项设计决定已合并）

| 字段 | 内容 |
|---|---|
| 文档性质 | **契约草案**——合并v1的三项待定问题（identity_status/document_version/403响应体）的Owner确认结果，完成字段级一致性检查；不是裁定记录，不构成Contract Freeze，不构成API实现授权 |
| 依据 | v1（commit `9daa457`，保留不覆盖）；Owner对三项设计问题的确认（2026-12-03对话记录） |
| 状态 | `DRAFT — CONSISTENCY_CHECKED — AWAITING_FREEZE_DECISION` |
| 创建时间 | 2026-12-03 |

---

## 一、三项设计决定（已确认，非待定）

| 问题 | Owner确认结果 |
|---|---|
| `identity_status`结构 | 对象结构，`brand_status`与`mpn_status`独立表达，不设聚合`overall_status` |
| `document_version`呈现 | 字段固定存在，无可靠版本信息时返回`null`（不省略字段） |
| 403响应体结构 | 固定最小结构：`{"error": {"code": "FORBIDDEN", "message": "...", "correlation_id": "..."}}` |

## 二、完整响应结构（草案）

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
  "lifecycle_status": "<CONFIRMED_ACTIVE|...其余枚举值待权威定义>",
  "document_id": "<string>",
  "document_version": "<string|null>",
  "normalizer_version": "<string>"
}
```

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

## 三、字段级一致性检查

| 字段 | 依据 | 一致性检查结果 |
|---|---|---|
| `uid` | D-08（主标识，稳定）、D-20第4条、D-22第2条（PENDING记录不生成正式UID） | 一致。**关键规则**：当`identity_status.brand_status`或`mpn_status`任一不是`CONFIRMED`时，`uid`/`pbk1`必须返回`null`，不得返回临时值或任何看起来正式的标识 |
| `pbk1` | 同上 | 同上规则适用 |
| `brand`/`mpn` | D-01、D-03、Scope v2 §2 | 一致，即使身份未确认，仍可返回解析出的原始Brand/MPN文本（供调用方识别），不代表身份已确认 |
| `identity_status.brand_status` | D-01、D-12 | 一致。枚举值范围：`CONFIRMED`、`PENDING_BRAND`（依据D-12裁定措辞，不新增`UNKNOWN`/`REJECTED`等未裁定状态） |
| `identity_status.mpn_status` | D-20 | 一致。枚举值范围：`CONFIRMED`、`PENDING`（依据D-20裁定措辞） |
| `lifecycle_status` | D-21（仅CONFIRMED+ACTIVE参与唯一性） | **新发现待澄清**：D-21原文只明确了`CONFIRMED+ACTIVE`这一个状态值，未枚举其余生命周期状态的完整列表（如是否存在`CONFIRMED+INACTIVE`、`REJECTED`等）。本字段的完整枚举值**不能由本契约草案自行创造**，需要援引D-21/D-22原文或请Owner补充确认 |
| `document_id` | D-11第2条 | 一致，但**契约层面必须显式声明**"此字段为文档处理标识，非产品身份标识"，避免调用方误用（D-11明确要求document_id不得作为身份替代键） |
| `document_version` | D-11第4/5条 | 一致，`null`表示无可靠版本依据，不自动推断 |
| `normalizer_version` | Scope v2 §2版本信息要求 | 一致，暂无专门裁定限制其格式，留待实现阶段定义 |

## 四、本轮一致性检查发现的新问题

**`lifecycle_status`枚举值不完整**：D-21裁定原文只明确"仅CONFIRMED+ACTIVE状态参与唯一性约束"这一条规则，没有给出完整的生命周期状态枚举表（比如是否存在INACTIVE、REJECTED、ARCHIVED等状态，以及它们各自的含义）。如果契约草案现在就把`lifecycle_status`字段写入v2并冻结，但枚举值本身没有权威依据，等于是在用契约草案"顺手"补一个D-21/D-22都没有明确给出的设计决定。

**建议**：本字段先以"仅声明存在CONFIRMED_ACTIVE这一个已确认值，其余枚举值留空/待定"的方式写入草案，不在本轮契约冻结范围内一次性定稿完整枚举表，避免契约冻结时夹带无依据的新设计。

## 五、不变事项（效力边界重申）

本契约草案**不构成**：

1. Contract Freeze（`CONTRACT_FROZEN`仍为`NO`）；
2. API实现、部署或生产接入授权；
3. `PRODUCT_READ_API_IMPLEMENTATION`的授权——仍为`NOT_AUTHORIZED`；
4. 对`lifecycle_status`完整枚举值的裁定——该部分明确标注为待澄清，不随本次合并一并冻结；
5. S2/B-1/`STORAGE_AUTHORIZATION`/五道Gate现状的改变。

## 六、治理边界（重申）

| 项目 | 状态 |
|---|---|
| S2 | `NOT_ISSUED` |
| B-1 | `NOT_GRANTED` |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` |
| 五道Gate | 全部`NO` |
| `PRODUCT_READ_API_IMPLEMENTATION` | `NOT_AUTHORIZED` |
| OWNER_DECIDED | 26（D-01~D-23、D-28、D-29、D-41） |
| OPEN | 23 |

## 七、文件性质说明

本文件由执行方（AWS Quick）根据v1三项问题的Owner确认结果整理合并，并新增一轮字段级一致性检查。本文件是契约草案，不构成裁定；`lifecycle_status`枚举值不完整的问题需Owner决定如何处理（补充裁定，或留待实现阶段按既有规则扩展），其余字段已具备冻结条件。
