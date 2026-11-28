# Phase 1 设计草案 4：只读 Business API 接口契约草案

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-PHASE1-DESIGN-004 |
| 状态 | **DESIGN_DRAFT — NOT_APPROVED — NOT_IMPLEMENTED** |
| 性质 | 纯文档契约草案；不部署、不实现、不构成契约冻结（`CONTRACT_FROZEN` 仍为 `NO`） |
| 依据 | Roadmap Phase 5；设计草案 1（Product Business Key/Global ID）；设计草案 2（Lifecycle）；12_ Business API 既有设计材料（`API_CONTRACT_CANDIDATE_v1.md` 等，仅作参考，不代表本草案已获批） |

## 1. 范围（严格限定为只读）

- `product.read`：按 Brand + MPN 查询已确认产品；
- 返回：确认状态、已确认字段、来源文档/页码/证据引用、产品版本、更新时间；
- **不包含**：写入、发布、批量导出、未确认产品的返回。

## 2. 接口草案（设计，非最终，不代表已批准的 OpenAPI 契约）

```
GET /v1/products?brand={brand}&mpn={mpn}
  → 200: ConfirmedProductResponse | 404: NOT_FOUND | 403: FORBIDDEN（跨租户）

ConfirmedProductResponse:
  global_product_id: string
  confirmation_state: "CONFIRMED"   # 本 API 只返回 CONFIRMED 状态的记录
  fields: { <field_name>: { value, evidence_ref[] } }
  version: integer
  updated_at: timestamp
  evidence: [{ document_id, page_number, bbox, raw_text }]  # 复用 domain/evidence.py 的 Evidence 结构
```

## 3. 安全范围（设计，对应 29_ 未裁定项逐一标注）

| 安全要求 | 设计状态 | 依赖 |
|---|---|---|
| `product.read` scope | 草案已定义范围名 | 实际 OAuth scope 签发依赖 D-30（OAuth Scope 与 Tenant ACL 组合），**`PENDING_OWNER`** |
| Tenant 隔离 | 查询须按 Tenant 过滤，设计中以 `tenant_id` 作为隐式查询条件 | 依赖 D-24（跨租户共享）、D-33（Tenant Product Access 模型），**均 `PENDING_OWNER`** |
| Field 级访问控制 | 字段返回前逐项检查可见性 | 依赖 D-46（首期 Evidence visibility 范围），**`PENDING_OWNER`** |
| 404 vs 403 存在性泄露策略 | 草案暂定：跨租户查询返回 403，不返回 404（避免暴露"存在但不可见"与"不存在"的区别） | 依赖 D-28（404/403 存在性泄露策略），**`PENDING_OWNER`**；本草案的 403 选择仅为设计建议，非裁定 |

## 4. 与现有 Evidence 模型的对应

响应中的 `evidence` 字段直接复用 `domain/evidence.py` 的 `Evidence` 模型结构（`document_sha256`、`page_number`、`bbox`、`raw_text`），不新设计证据结构（Phase 0 §1 已标注该模型"可直接复用"）。

## 5. 明确排除事项

1. 不生成或冻结正式 OpenAPI 文档；`CONTRACT_FROZEN` 仍为 `NO`；
2. 不实现任何服务端代码；
3. 不申请或配置任何 OAuth Client；
4. 不裁定 §3 表中列出的任何 `PENDING_OWNER` 项，这些项只是标注依赖关系，不代为决定；
5. 五道 Gate（`ARCHITECTURE_APPROVED`/`CONTRACT_FROZEN`/`P0_2_CLOSED`/`BUSINESS_API_IMPLEMENTATION_AUTHORIZED`/`PRODUCTION_READY`）均不受本草案影响，继续维持 `NO`。
