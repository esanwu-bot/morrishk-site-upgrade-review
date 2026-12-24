# D10 执行总结（WP-03 修正包）

## 结论（执行侧）

上一独立 Reviewer 对审核包 `75fceff` 的唯一阻塞项——D-15 请求参数审计缺项——已完成最小修正，并在新的干净 detached worktree 上复跑 E2E 与回归测试。修正提交为 `27e7227ac61a5beb0c6adf73d9284690f4235766`（父提交 `f85ec7a54a294a6de08e8af6c23a0665c579aaaf`，基线仍为 `1bdefc67e72ce52889e7fdfc13b8022228887620`）。

执行侧结果为 **修正完成、E2E 与测试通过，提交独立 Reviewer 复核**。本结论不是 `WP03_APPROVED`，也不代表 `PRODUCT_READ_READY` 或生产部署授权。

## 修正内容

- D-15 审计事件新增固定白名单元数据字段 `request_parameter_names`，当前唯一允许值为 `["document_id"]`。
- `AuditEvent` 在构造阶段校验参数名称白名单；白名单之外名称（如 `authorization`）抛出 `ValueError`，不能写入审计。
- 仅记录代码拥有的参数名称元数据，不记录 `document_id` 实际值、查询串、完整 URL、请求头、Token 或其他未批准参数。
- 所有成功/失败审计路径（成功 200、400、401、403 scope、403 resource_not_found、500 DB/JWKS 等）均输出 `"request_parameter_names":["document_id"]`，并补充负向测试确认查询串、自定义请求头与文档 ID 值不进入审计。

## 关键复跑结果

- E2E runner：`exit=0`，`all_pass=True`，`http_scenarios=14/14`，`boundary_scenarios=2/2`，`jwks_policy_checks=11/11`，`primary_jwks_fetch_count=1`，`primary_audit_records=12`。
- 审计 schema 检查：`all_parsed=true`、`allowed_keys_only=true`、`no_secret_values=true`、`client_ip_present_on_all_records=true`、`request_parameter_names_fixed_on_all_records=true`。
- 回归：WP-02 定向 **84 passed**（1 warning）；product.read **312 passed**（9 warnings）；完整套件 **1104 passed, 21 skipped, 2 xfailed, 1 failed**（唯一失败仍为既有 `pipeline.py` Windows CRLF 哈希测试，本次修正未修改该文件）。
- 交付包文件 SHA-256 清单：`D09_SHA256SUMS.txt`；待 Reviewer 独立核验。

## 代码与证据边界

- 修正提交 `27e7227` 仅本地提交，未推送应用仓库远端；基线 `1bdefc6` 仍是远端 HEAD。
- 本次修正仅涉及 7 个文件：审计请求参数名称元数据、对应测试/E2E 校验、文档；未改动冻结契约、Q10d 参数、数据库边界校验、迁移或 `pipeline.py`。
- 所有测试密钥/Token 均为运行期内存合成材料，交付包无私钥、`client_secret` 或真实 Token。

## 限制与待 Owner 决定

1. 测试数据库角色 `icpdf_wp02_test_role` 仍为测试库/表 owner，非生产最小权限角色；生产角色尚未建立。
2. Keycloak 未部署；生产 issuer/JWKS/Token Endpoint 未联调。
3. JWKS 故障外部 HTTP 状态码/响应体仍属 Owner 未决项，本报告仅记录本地实测空体 500。
4. D-15 当前为最小本地 JSONL 审计子集（固定参数名称元数据，不记录值），不宣称覆盖 D-15 全量字段或长期留存要求。
5. 非成功响应路径审计 Sink 故障保留契约响应并记录脱敏运维日志；成功读取路径保持 fail-closed。
6. 是否推送 `f85ec7a` / `27e7227` 到应用仓库远端、是否进入下一阶段生产准备，由 Owner 决定。

## 状态登记建议

```text
WP03_TASKBOOK            = OWNER_ACCEPTED
WP03_IMPLEMENTATION      = AUTHORIZED / EXECUTED_LOCALLY
WP03_FIXED_COMMIT        = 27e7227ac61a5beb0c6adf73d9284690f4235766
WP03_PREVIOUS_COMMIT     = f85ec7a54a294a6de08e8af6c23a0665c579aaaf
WP03_E2E                 = EXECUTION_SIDE_PASS
WP03_REVIEW              = PENDING (correction submitted for re-review)
WP03_APPROVED            = NOT_APPROVED
APPLICATION_REMOTE_PUSH  = NOT_DONE (f85ec7a and 27e7227; remote remains 1bdefc6)
PRODUCT_READ_READY       = NOT_READY
```