# D01 实施说明（WP-04）

- 工单：`WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION` v1
- 状态：实施完成，待独立 Reviewer 复核
- Owner：`wuxiaoxian`
- 目标应用仓库：`icpdf-extractor`
- 实施分支：`feat/product-read-wp04-functional-integration-20261224`
- 实施基线：`27e7227ac61a5beb0c6adf73d9284690f4235766`（WP-03 验收提交）
- 固定提交：`96ec641547880910ec3989c3f797d666291e0067`
- 实施范围：WP04-01 至 WP04-05，仅本地隔离合成环境
- 远端推送：应用仓库远端**未推送**（不在 WP-04 授权内）；现有远端分支仍为 WP-03 基线 `27e7227ac61a5beb0c6adf73d9284690f4235766`

## 修改文件与职责

| 文件 | 类型 | 功能 |
|---|---|---|
| `src/icpdf/api/repository.py` | 修改 | 新增 `ProductReadAmbiguityError(RuntimeError)`，表示同一 `document_id` 命中多条记录时 fail-closed；不新增读写方法。 |
| `src/icpdf/api/postgres_repository.py` | 修改 | 查询 `LIMIT 2` + `fetchall()`：0 行抛 `ProductNotFoundError`；>1 行抛固定消息的 `ProductReadAmbiguityError`（不包含 `document_id`/行数据），由既有通用异常路径返回空体 500 并审计 `server_error/internal_error/500`；1 行按原逻辑映射。 |
| `tests/wp04_product_read_fixtures.py` | 新增 | WP-04 专用合成数据：同身份多文档、已确认但 `document_version=null`、品牌待确认、MPN 低置信度/人工复核、双待确认且可选字段缺失、跨表冲突、不存在记录。 |
| `tools/wp04_local_client.py` | 新增 | 独立本地 HTTP 调用方客户端：仅 loopback 显式端口无凭据基址；Bearer/`token=None`；冻结 200 字段与 400/401/403 错误结构校验；404/500 不虚构错误字段；超时/连接失败安全失败；日志与 repr 不输出 Token、文档 ID 或业务数据。 |
| `tools/wp04_business_integration.py` | 新增 | 可重复本地集成 runner：8 个映射用例、15 个真实 HTTP 业务/错误场景、6 个客户端检查、只读整表快照与写探针、脱敏审计与证据输出。 |
| `tests/unit/test_wp04_local_client.py` | 新增 | 客户端配置、响应解析、畸形响应拒绝、超时/连接失败脱敏日志单测。 |
| `tests/integration/test_product_read_wp04_mapping.py` | 新增 | PostgreSQL 映射、待确认语义、缺失记录、跨表冲突 fail-closed、整表快照与只读事务写拒绝测试。 |
| `tests/integration/test_product_read_wp04_business_integration.py` | 新增 | 完整 runner 的 pytest 包装测试。 |
| `docs/WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md` | 新增 | WP-04 实施说明文档。 |

## 边界与约束遵守情况

- 冻结 product.read v3/v4 契约、`models.py` 响应字段、错误码、认证挑战头、路由均未修改；
- 响应仍固定 8 个字段：`uid`、`pbk1`、`brand`、`mpn`、`identity_status`、`document_id`、`document_version`、`normalizer_version`；无 `lifecycle_status`；
- 仅在 `brand_status` 与 `mpn_status` 均为 `CONFIRMED` 时返回非空 `uid`/`pbk1`；待确认记录返回 `null`；
- `document_version` 缺失时保留字段并返回 `null`，不省略；
- 未增加批量/列表/写入接口、`evidence.read`、Keycloak 部署、生产/预发连接、真实数据或公网配置；
- 现有工作区脏项（`tests/integration/test_product_read_request_validation.py` 修改、`aq_product_read_review.patch`、`reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/`）保持原样，未纳入 WP-04 提交；
- 源码验证使用干净 detached worktree（`HEAD=96ec641547880910ec3989c3f797d666291e0067`），不依赖工作区未提交改动。

## 已知实施级披露

同一 `document_id` 同时存在于 `product_documents` 与 `pending_product_records` 时，当前 fail-closed 走既有空体 500 内部错误路径；该场景对外契约错误形态尚未定义，已列入 D09，不擅自修改冻结契约。其余继承披露见 D09。
