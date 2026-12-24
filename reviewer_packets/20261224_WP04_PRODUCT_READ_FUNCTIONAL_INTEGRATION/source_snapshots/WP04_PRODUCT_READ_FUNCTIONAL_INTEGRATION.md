# WP-04 product.read 业务功能完整性与客户端联调说明

> 工单：`WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION` v1
> 实施基线：`27e7227ac61a5beb0c6adf73d9284690f4235766`
> 范围：仅本机 loopback、隔离合成 PostgreSQL 测试库 `icpdf_wp02_test`、临时合成 RSA/JWT/JWKS 材料与本地 JSONL 审计文件。不包含 Keycloak 部署、生产/预发连接、真实凭据或真实业务数据，也不包含应用仓库远端推送。

## 代码与测试变更

| 文件 | 变更 |
|---|---|
| `src/icpdf/api/repository.py` | 新增 `ProductReadAmbiguityError(RuntimeError)`，用于同一 `document_id` 命中多条存储记录时 fail-closed。 |
| `src/icpdf/api/postgres_repository.py` | 查询改为 `LIMIT 2` 并 `fetchall()`：0 行抛 `ProductNotFoundError`；多于 1 行抛固定消息的 `ProductReadAmbiguityError`，不包含 `document_id` 或行数据；1 行按原映射返回。 |
| `tests/wp04_product_read_fixtures.py` | 新增 WP-04 专用合成数据集与种子函数：确认记录（含同身份多文档、`document_version=null`）、品牌待确认、MPN 低置信度待人工复核、双待确认且可选字段缺失、跨表冲突记录、不存在记录。 |
| `tools/wp04_local_client.py` | 新增独立本地 HTTP 客户端 `ProductReadClient`：仅接受无凭据、无路径/查询串的显式端口 loopback URL；支持 `token=None` 缺认证场景；校验 200 冻结字段集与 400/401/403 固定错误结构；404/500 不虚构错误字段；超时/连接失败转为脱敏 `ProductReadTransportError`；日志与 `repr` 不输出 Token 或 `document_id`。 |
| `tools/wp04_business_integration.py` | 新增可重复执行 runner，覆盖业务映射（D02）、业务场景与错误路径（D03）、客户端联调与安全失败（D04）、查询前后整表快照与只读写探针（D05）。 |
| `tests/unit/test_wp04_local_client.py` | 客户端单测：loopback 配置校验、Token 脱敏、200/403/404/空体 500 解析、拒绝非冻结成功字段与畸形错误、超时/连接失败脱敏日志。 |
| `tests/integration/test_product_read_wp04_mapping.py` | PostgreSQL 业务映射、待确认状态/空值、缺失记录、跨表冲突 fail-closed、整表快照一致性、只读事务写拒绝测试。 |
| `tests/integration/test_product_read_wp04_business_integration.py` | 调用完整本地 runner 的 pytest 包装测试。 |

未修改冻结的 product.read v3/v4 契约、`models.py` 响应字段、错误码或路由；未增加批量/列表/写入接口、`evidence.read` 或 `lifecycle_status`。

## 可重复执行命令

```powershell
$env:PYTHONPATH = "E:\workspace\icpdf-extractor\src;E:\workspace\icpdf-extractor"
python tools/wp04_business_integration.py --output-dir <evidence-output-directory>
```

runner 在运行期间临时生成合成 RSA 密钥/JWT 与本地 JWKS HTTP 服务，不把私钥写入磁盘；退出时清理子进程与临时服务；全部检查通过退出码为 0，否则非 0。

## runner 输出（脱敏）

- `wp04_results.json`：8 个数据库到 API 映射用例、15 个真实 HTTP 业务/错误场景（12 个主服务场景 + 3 个边界服务场景）、6 个客户端检查、认证失败不触达仓储探针、只读与审计检查结果；
- `wp04_readonly_snapshot.json`：读取前后三张合成表全行快照与 SHA-256、只读事务写探针结果；
- `wp04_summary.txt`：汇总；
- `wp04_business_audit.jsonl`、`wp04_db_unavailable_audit.jsonl`、`wp04_jwks_unavailable_audit.jsonl`：脱敏审计样例。

## 覆盖内容

- 业务数据映射：已确认记录、同身份多文档按 `document_id` 精确返回、`document_version=null` 保留字段、品牌/MPN 待确认状态不混淆、`uid`/`pbk1` 仅在品牌与 MPN 均 `CONFIRMED` 时非空、不泄露 `pending_reasons`/`evidence_ref` 等内部字段、不存在记录与跨表冲突 fail-closed；
- 业务场景与错误路径：合法读取、资源不存在 403、跨表冲突空体 500、缺少认证 401、签名无效 401、Token 过期 401、Scope 不足 403、数据库不可用空体 500、JWKS 不可用空体 500、成功路径审计写入失败空体 500；核对 HTTP 状态码、响应结构、认证挑战头、审计字段/原因/调用方、敏感值和内部异常不泄露；
- 客户端联调：base URL 边界、`token=None`/Bearer/Scope、路径编码、200/400/401/403/404/500 响应处理、Correlation ID 获取、超时和连接失败安全失败、普通日志不含 Token/文档 ID/产品数据/数据库连接信息；仅用于本地合成环境；
- 只读性：读取前后三张合成表行级内容 SHA-256 完全一致；只读事务下对 `pending_product_records` 的写探针被 SQLSTATE `25006` 拒绝且行数不变；
- 审计：主服务记录字段仅允许集合、`request_parameter_names` 固定为 `["document_id"]`、不记录参数值、Token、文档 ID、`uid`/`pbk1` 或数据库 URL。

## 已知披露与边界

- 同一 `document_id` 同时存在于 `product_documents` 与 `pending_product_records` 时，当前通过既有通用异常路径返回 HTTP 500 空响应体，并记录 `server_error/internal_error/500` 审计；这一歧义场景的对外契约错误形态尚未在冻结契约中定义，如 Owner 认为需要契约化错误码，应另行决策，本工单未修改契约。
- 继承 WP-03 披露：测试数据库角色 `icpdf_wp02_test_role` 仍为测试库/表 owner，非生产最小权限角色；JWKS 不可用的 HTTP 500 空响应外部形态仍属 Owner 未决项；非成功响应路径审计 Sink 失败的响应边界保持既有契约；`create_app(audit_sink=None)` 不执行审计，实际 `server.py` 显式注入 JSONL 审计 Sink；D-15 为本地最小审计实现。
- 本工单通过不代表 `product.read` 可生产部署；Keycloak 部署、真实环境接入、应用仓库远端推送仍不在本工单授权范围。