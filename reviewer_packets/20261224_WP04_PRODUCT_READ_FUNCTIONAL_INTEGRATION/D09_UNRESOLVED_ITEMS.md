# D09 未解决事项与披露

固定提交：`96ec641547880910ec3989c3f797d666291e0067`。以下事项均不被本工单的通过结果掩盖；涉及契约变更或外部环境操作需另行授权。

## 契约与行为待决

1. **跨表冲突的对外错误形态未契约化**：同一 `document_id` 同时存在于 `product_documents` 与 `pending_product_records` 时，Repository 通过 `ProductReadAmbiguityError` fail-closed；HTTP 层当前走既有通用内部错误路径，返回空体 500，并审计 `server_error/internal_error/500`。冻结契约未定义该歧义场景的对外错误码/响应结构；如 Owner 认为需契约化，应另行决定，本工单未修改契约。
2. **JWKS 不可用时外部响应形态待 Owner 决定**：沿用 WP-03 继承披露，本地实际返回空体 HTTP 500；外部响应契约尚未决定。
3. **非成功响应路径的审计 Sink 失败处理**：保留既有契约响应并记录脱敏运维日志的边界未改变；WP-04 本次验证的是成功读取路径审计写入失败不返回产品数据。

## 环境、权限与部署边界

4. **测试数据库角色仍为 owner**：`icpdf_wp02_test_role` 是隔离测试库/三张表 owner，具备 owner 写权限；生产最小权限角色尚未建立，WP-04 不建立生产角色。
5. **D-15 仅为本地最小审计实现**：包含固定白名单 `request_parameter_names: ["document_id"]`、不记录参数值/Token/文档 ID/产品数据，但不代表完整长期审计体系已完成；`create_app(audit_sink=None)` 不执行审计，实际服务入口 `server.py` 必须显式注入 `JsonLineAuditSink`。
6. **Keycloak、真实环境、生产/预发接入未执行**：Keycloak 部署/升级、真实域名/DNS/TLS/公网配置、真实 Client/Realm/凭据/签名密钥、生产/预发数据库、真实产品数据均不在本工单授权内且未执行；`product.read` 未认定为 READY 或生产可部署。
7. **应用仓库远端推送未执行**：WP-04 分支仅本地提交；应用远端 `feat/product-read-wp02-20261224` 仍为 WP-03 验收基线，WP-04 不授权推送应用仓库远端。
8. **客户端仅本地合成联调用途**：`ProductReadClient` 仅用于 loopback 本地合成环境；未接入真实 Morrishk 业务凭据、生产服务或正式调用方系统。

## 既有测试基线披露

9. **完整套件唯一失败为既有 pipeline.py Windows CRLF 问题**：`tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot` 在干净工作树因 Windows CRLF 检出导致文件字节 SHA-256 与授权 LF 快照不同；`src/icpdf/parser/pipeline.py` 不在 WP-04 变更清单中，WP-04 未修改该文件或以其他方式掩盖失败。其余 1115 项通过、21 跳过、2 xfailed、9 warnings。
