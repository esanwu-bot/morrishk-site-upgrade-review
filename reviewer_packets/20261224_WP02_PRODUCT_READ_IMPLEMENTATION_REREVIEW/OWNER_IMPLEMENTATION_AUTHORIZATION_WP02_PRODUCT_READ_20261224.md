# Owner 实施授权 — WP-02 product.read 真实可运行实现

- **授权日期：** 2026-12-24（Asia/Shanghai）
- **授权人：** Owner（wuxiaoxian）
- **授权状态：** `AUTHORIZED`
- **授权依据：** Owner 于 2026-12-24 确认“确认 WP-02 范围”
- **工单：** `WO-PRODUCT-READ-REMEDIATION-01` / WP-02
- **前置决定：** Q3a / Q10c / Q10d 已由 Owner `OWNER_DECIDED`（记录见 `review/20261224-p1-2-q3a-q10c-q10d-decision` 提交 `8884202`）

## 1. 应用仓库与基线

| 项目 | 内容 |
|---|---|
| 应用仓库 | `E:\workspace\icpdf-extractor` |
| 基线提交 | `818bcadfbf056337df2c2c598c24ac6689415c46`（分支 `docs/p0-2-dc-decision-20261125`） |
| 工作分支 | `feat/product-read-wp02-20261224`（从 `818bcad` 出发） |
| 既有未提交修改 | `tests/integration/test_product_read_request_validation.py` 保留原样，不纳入本轮提交 |
| 未跟踪文件 | `aq_product_read_review.patch`、`reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/` 不触碰 |
| 推送边界 | 仅允许本地分支与本地提交；推送到远端应用仓库需另行确认 |

## 2. 允许修改与新增范围

- `src/icpdf/api/**`：真实 JWT 验证器与 JWKS 客户端、配置加载、PostgreSQL Repository 适配器、服务启动入口、D-15 审计写入适配；
- `src/icpdf/api/migrations/**`（或同等目录）：隔离测试库所需的建表/迁移 SQL；
- `tests/**`：真实 JWT 验证、JWKS 刷新/异常、PostgreSQL 读取、审计与独立服务端到端测试及合成数据 fixture；
- `pyproject.toml`：添加必要依赖（预计 `PyJWT[crypto]`、`psycopg[binary]`）；
- `.env.example` 与极简启动说明：仅示例变量名，不含真实密钥。

## 3. 功能范围

1. 真实 `RS256` JWT 验证：按 Q10d 实现 `kid` 必填、RSA ≥2048、JWKS TTL 60s、强制刷新冷却 30s（进程级）、并发单次在途刷新、3s 总 deadline（连接 2s/读取 2s 不叠加）、issuer 精确匹配、`aud=dsbit-business-api`、`exp`/`iat` 必填且 `exp-iat≤300s`、`nbf` 可选、`CLOCK_SKEW_SECONDS=0`、fail-closed；不新增 S4 撤销名单，不记录 Token；
2. 可运行服务入口：uvicorn 启动入口与环境变量配置（issuer、JWKS URL 等），未配置/错误配置 fail-closed；仅绑定 `127.0.0.1` 用于隔离环境端到端验证；
3. 真实 PostgreSQL Repository：按 `document_id` 读取并映射为 v3 `ProductReadResponse`；不存在记录返回 403(b)；不伪造 `uid/pbk1`，不返回 `lifecycle_status`；读取路径不写库；测试数据全部为合成数据；
4. D-15 审计最小实现：结构化记录认证失败、Scope 失败、资源不存在、成功读取等路径的 `correlation_id`、结果/原因与最小必要调用方标识，不记录 Token、Secret 或完整敏感正文；
5. 测试与验证：使用本地合成 RSA 密钥/JWKS fixture 与合成 JWT；在本机 PostgreSQL 16 独立非生产测试库上执行真实持久化读取测试；在 `127.0.0.1` 启动独立服务完成端到端验证。

## 4. 允许的环境与数据操作

- 安装必要 Python 依赖到当前本地 Python 环境；
- 在本机 `127.0.0.1:5432` 的 PostgreSQL 16 上创建独立非生产测试数据库/专用角色，仅存放合成数据，并执行建表/迁移与种子数据；
- 修改允许范围内的源码/测试/配置示例，运行 pytest 与独立服务端到端测试，收集日志与结果；
- 创建本地工作分支并提交。

## 5. 明确不授权

- 不部署或配置 Keycloak，不创建 realm、OAuth Client、`client_secret` 或真实 JWT 签名密钥；
- 不连接生产/预发环境、真实数据库或 Morrishk 真实凭据/数据；
- 不修改 DNS、TLS、Nginx、网络路由、防火墙或白名单；
- 不进行公网暴露或外部监听（仅 `127.0.0.1` 本地验证）；
- 不新增 `evidence.read` 或写操作 API，不改变 v3/v4 冻结契约，不自行定义 JWKS 故障外部 HTTP 状态码/响应体（按现有内部错误 fail-closed 路径处理，保留为 Owner 未决项）；
- 不推送到远端应用仓库，不触碰既有未提交测试修改及未跟踪文件。

> 本授权仅覆盖 WP-02 `product.read` 真实可运行实现与上述测试/验证范围，不构成 Keycloak 部署、真实凭据、生产连接、公网部署或 `product.read` 交付验收。