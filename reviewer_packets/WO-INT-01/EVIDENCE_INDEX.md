# EVIDENCE_INDEX — 证据来源、路径、版本、Commit 与验证方式

| 字段 | 内容 |
|---|---|
| 记录日期 | 2026-12-28（Asia/Shanghai） |
| 证据口径 | 所有 `VERIFIED` 结论均基于下方固定提交/固定文件只读读取；未启动服务、未连库、未执行测试、未调用外部 API、未修改任何应用源码或配置 |
| 本交付包路径 | `E:\workspace\独立站\morrishk-site-upgrade-review\reviewer_packets\WO-INT-01\` |
| 本交付包状态 | `CONTRACT_PROPOSED`（疑似未提交时见本地工作区；固定 Commit 由交付方另行提供/以 `git log -1 -- reviewer_packets/WO-INT-01` 为准；不把本包表述为已获 Reviewer 通过） |

## 1. 工单与前置决定

| 来源 | 路径/位置 | 版本/Commit | 核验要点 | 标签 |
|---|---|---|---|---|
| 本工单原文 | Owner 本轮下发 `WO-INT-01 v1.0` | v1.0；工单原状态 `PROPOSED_NOT_APPROVED`、`NOT_GRANTED` | 范围/交付物/验收标准/12 项决策 | `VERIFIED`（原文） |
| 本轮只读执行授权 | Owner 2026-12-28 交互确认“批准启动（仅只读与契约设计）” | 对话/任务上下文 | 仅 §3.1，不授权任何实施 | `VERIFIED`（交互记录） |
| 前置评审口径澄清 | Owner 2026-12-28 交互确认“以 Owner 决定为准” | 对话/任务上下文 | 使用 `OWNER_ACCEPTED_WITH_DISCLOSURE`，保留“尚无正式 PR Review 记录”；不把原文 `PASS_WITH_DISCLOSURE` 当正式 Reviewer 结论 | `VERIFIED`（交互记录） |
| 前置盘点审核包 | 审核仓库 `reviewer_packets/20261228_WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01/`（9 报告 + REVIEW_REQUEST + SHA256 清单） | 分支 `review/20261228-wo-morrishk-dsbit-end-to-end-integration-assessment-01`；commit `2fcb41cc8b2129d0243836f6333079bc12e72114` | Owner 验收 `OWNER_ACCEPTED_WITH_DISCLOSURE`；不自动批准 WO-INT-01~10；披露 `products=0` 为历史检查等 | `VERIFIED`（commit/验收记录）；其内运行时数字 `REPORTED_NOT_INDEPENDENTLY_VERIFIED` |

## 2. 审核仓库历史冻结/决定材料（均通过 `git show <commit>:<path>` 只读读取）

| 主题 | 路径（相对审核仓库根） | 固定 Commit | 关键内容/核验点 | 标签 |
|---|---|---|---|---|
| `product.read` v3 草案 | `reviewer_packets/20261203_PRODUCT_READ_CONTRACT_DRAFT_v3/PRODUCT_READ_CONTRACT_DRAFT_v3_20261203.md` | `cd120ef1de542a2a3bd9b4f17a2c0708e989028c` | v3 草案；2026-12-03 5 项定点复核通过后冻结 | `VERIFIED`（提交说明/冻结记录引用）；正文本轮未逐行重读 |
| `product.read` v3 冻结 | `reviewer_packets/20261203_PRODUCT_READ_CONTRACT_FREEZE/PRODUCT_READ_CONTRACT_FREEZE_20261203.md` | `f1626dc4ed9a5f4eae713aabe9fae7c0006dbc79` | 2026-12-03 冻结 v3 单契约（8 字段 + 403 错误结构）；明确不等于五道 Gate 总闸通过 | `VERIFIED` |
| `product.read` v4 草案 | `reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md` | `7d237049b9772f134e90417574fc825e89ecbc0b` | v4 冻结文本 SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`；400/401/403 + 挑战头 + AC-1~AC-12 | `VERIFIED`（冻结记录及摘要核对） |
| v4 冻结决定 | `reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/OWNER_DECISION_PRODUCT_READ_CONTRACT_v4_FREEZE_20261212.md` | `7d237049b9772f134e90417574fc825e89ecbc0b` | Owner 2026-12-12 11:11 冻结；披露 r4 两处文字修改未再经 Reviewer 最终确认；仅单契约冻结，不授实现/部署 | `VERIFIED` |
| P1-2 Q1 401/403 决定 | `reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/OWNER_DECISION_P1-2_Q1_401_403_20261212.md` | `7d237049b9772f134e90417574fc825e89ecbc0b` | Q1=B：认证失败 401，授权/资源层按 D-28 403；Q10a/Q10b=`dsbit-business-api`；需走正式契约变更 | `VERIFIED` |
| P1-2 认证设计 v1.2 | `reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/P1-2_AUTH_DESIGN_product_read_20261212.md` | `7d237049b9772f134e90417574fc825e89ecbc0b` | 现状/风险/401-403 方向/JWT vs opaque/待决 Q1~Q12；明确设计不授权实施 | `VERIFIED` |
| Q2a TTL 决定 | `reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/OWNER_DECISION_P1-2_Q2a_TTL_20261212.md` | `b944df376c95c4b1c78ab00735ab1ed67eec1f03` | Q2a Access Token TTL=300s；Q2b refresh token OPEN | `VERIFIED` |
| Q2c/Q5 决定 | `reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/OWNER_DECISION_P1-2_Q2c_Q5_20261212.md` | `b944df376c95c4b1c78ab00735ab1ed67eec1f03` | Q2c 失效时限 ≤TTL=300s、无需撤销名单；Q5=A 认证存储单独申请；不授权 AS/密钥/Client/凭据/认证代码 | `VERIFIED` |
| Q3/Q4 决定 | `reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/OWNER_DECISION_P1-2_Q3_Q4_20261212.md` | `b944df376c95c4b1c78ab00735ab1ed67eec1f03` | Q3a 暂不决定（当时）、Q3b RFC 6749 §5.2、Q4 JWT；不授权 JWT 签发/密钥部署/验证代码 | `VERIFIED` |
| D-15 审计设计 v1.1 | `reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/P1-3_AUDIT_DESIGN_product_read_20261212.md` | `b944df376c95c4b1c78ab00735ab1ed67eec1f03` | A1–A9（含 A2 摘要、A3 200 不回传、A5 fail-open+告警、A9 422 不纳入）；设计 v1.1 未再经 Reviewer 最终复核；不授权实现/存储 | `VERIFIED`（文件内容）；原 D-15 决定原文本轮未直接打开，`REPORTED_NOT_INDEPENDENTLY_VERIFIED`（经设计引述） |
| Q3a/Q10c/Q10d 决定 | `reviewer_packets/20261224_P1-2_Q3A_Q10C_Q10D_DECISION_PACKET/OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md` | `88842022f66484440d27a08c7e13edcf07c6fc25` | Q3a 选 Keycloak（各环境独立实例/认证数据库）；Q10c 技术值确认（生效待 IQ-10/IQ-22 书面确认）；Q10d 确认 JWT 参数；JWKS 故障外显另定；不授权实施/凭据 | `VERIFIED` |
| WP-02 实施授权 | `reviewer_packets/20261224_OWNER_IMPLEMENTATION_AUTHORIZATION_WP02/OWNER_IMPLEMENTATION_AUTHORIZATION_WP02_PRODUCT_READ_20261224.md` | `dd2366f960a23a73bbd3ad6bb1eb82dc7f4eb51f` | 2026-12-24 Owner 授权 WP-02 真实可运行实现（含 D-15 最小审计、本地 127.0.0.1、隔离测试库）；明确不授权 Keycloak/真实凭据/生产/evidence/契约修改 | `VERIFIED` |
| D-28 原始决定 | `reviewer_packets/20261201_OWNER_DECISION_D28/OWNER_DECISION_D28_20261201.md` | `6b531e5c3c98edb04ffff47532585a3e2f4a27d4` | Owner 2026-12-01 决定 B：资源层统一 403 防枚举；仅单租户最小对接简化；不依赖/不解决 D-24/D-34；不授权实现/冻结/部署 | `VERIFIED` |

> 说明：部分历史提交在调查时不在当前检出分支树中，但 Git 对象可读（已实际执行 `git show` 成功）。其他未列出的历史文件/分支未逐项核对，不构成本包证据。

## 3. 审核仓库当前工作树文档（候选设计/就绪登记）

| 文件 | 仓库相对路径 | 用途 | 标签 |
|---|---|---|---|
| 候选 Business API v1 | `12_dsbit_business_api_integration_design/API_CONTRACT_CANDIDATE_v1.md` | 状态 `CANDIDATE_NOT_FROZEN`；16 操作（13 必需+3 可选）；5 个候选 scope；15 业务端点；候选 DTO/错误/分页；提及 Evidence 为“证据引用与短原文”、不含 PDF 二进制 | `VERIFIED`（文件内容） |
| 集成设计 v1 | `12_dsbit_business_api_integration_design/Ds Bit ↔ Morrishk Business API Integration Design v1.md` | 候选设计/最小 scope 提案（如 `product.read product.category.read product.evidence.read product.version.read`，为提案非冻结/非批准）；内部 Evidence 域模型字段（`evidence_id`/`raw_text`/`page_number` 等仅内部设计） | `VERIFIED`（文件内容）；提案状态 `PROPOSED` |
| Session B Scope 授权就绪 | `27_sessionb_phase3_freeze_signoff_readiness/SCOPE_AUTHORIZATION_READINESS.md` | 5 scope × 15 端点 = 75 组合；候选授权 75/75、`CONFIRMED_AUTHORIZATION=0/75`、正式可执行 0/75；SA-1 未发生；R-OA-05 PROPOSED | `VERIFIED`（登记文件口径） |
| Session B 完整 75 行矩阵 | `26_sessionb_phase2_isolated_api_plan/SECURITY_AND_SCOPE_TEST_PLAN.md` §3（由 `27_.../SCOPE_AUTHORIZATION_READINESS.md` 引用） | 本包完整矩阵按 `12_` 候选操作/scope 映射与 `27_` 汇总重建；本包未逐行打开 26_ 原文 | 汇总 `VERIFIED`；逐行原文 `REPORTED_NOT_INDEPENDENTLY_VERIFIED` |

## 4. Ds Bit API 源码固定基线（只读）

仓库：`E:\workspace\.scratch\dsbit-admin-03-dev`；分支 `feat/wo-admin-parser-run-review-01`；固定提交 `a97fda181a38a502976a3ec544e56c78bbaff1d2`；调查时 clean。

| 文件/位置 | 用途/核验点 | 标签 |
|---|---|---|
| `src/icpdf/api/models.py` | `BrandStatus`、`MpnStatus`、`IdentityStatus`、`ProductReadResponse` 8 字段、`uid/pbk1` validator、`ErrorDetail` 封闭 4 code、`extra="forbid"`/`frozen=True` | `VERIFIED` |
| `src/icpdf/api/handlers.py` | 唯一路由 `@router.get("/product/read/{document_id}")`；请求分类→L1→L2→repository→输出再校验→审计→200 顺序；403(a)/(b)；400/401 固定响应与挑战头；500 空体内部边界；审计写入失败策略；`correlation_id=uuid4()` | `VERIFIED` |
| `src/icpdf/api/auth.py` | `PRODUCT_READ_SCOPE="product.read"`、`REALM="dsbit-business-api"`；固定 message/challenge 常量；`classify_auth_request` 规则（只接受 Authorization Bearer；重复头/语法/query/form/混用/坏 UTF-8 → 400；非 Bearer → 401 缺凭证）；`TokenVerifier` 端口；`TokenInvalidError` 无原因序列化 | `VERIFIED` |
| `src/icpdf/api/jwt_verifier.py` | 仅 RS256；`AUDIENCE="dsbit-business-api"`；`CLOCK_SKEW_SECONDS=0`；`MAX_TOKEN_LIFETIME_SECONDS=300`；issuer 校验/派生 JWKS URL；JKU/X5U/X5C 不信任；JWKS 缓存 TTL/冷却/单飞/3s；`kid` 必需；claims 校验（iss/aud/exp/iat/nbf/azp/scope）；`JwksUnavailableError` 传播不进 401 | `VERIFIED` |
| `src/icpdf/api/config.py` | 环境变量配置（`ICPDF_PRODUCT_READ_ISSUER`、`_DATABASE_URL`、`_AUDIT_LOG`、`_HOST` 必须 127.0.0.1、`_PORT` 默认 8000）；缺配置 fail-closed | `VERIFIED` |
| `src/icpdf/api/audit.py` | `JsonLineAuditSink` 与事件字段/禁止字段 | `VERIFIED` |
| `src/icpdf/api/repository.py` | `ProductReadRepository.get_by_document_id` 唯一读操作；`ProductNotFoundError`、`ProductReadAmbiguityError`；`SyntheticProductReadRepository` 仅测试 | `VERIFIED` |
| `src/icpdf/api/postgres_repository.py` | URL 校验（仅 loopback + dbname=`icpdf_wp02_test`、拒 `service`）；`SET TRANSACTION READ ONLY`；`_READ_QUERY` 查 3 张 `product_read.*` 表；`LIMIT 2`、多行歧义抛错；`_row_to_response` 字段映射 | `VERIFIED` |
| `src/icpdf/api/app.py` | `create_app` 无默认 verifier/repository、默认 `audit_sink=None`；未注入 fail-closed 空体 500 | `VERIFIED` |
| `src/icpdf/api/server.py` | 本地入口 `python -m icpdf.api.server`；绑定 127.0.0.1；注入 Postgres repo、JwtTokenVerifier、JsonLineAuditSink；声明非生产部署 | `VERIFIED` |
| `.env.example` | 仅示例变量名；issuer 示例 `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api`（非实际生效配置/凭据）；audit `./product_read_audit.jsonl`；host `127.0.0.1`；port `8000` | `VERIFIED` |
| `src/icpdf/api/migrations/001_product_read_schema.sql` | 存在（本轮未执行/未改；未逐行读取） | 存在 `VERIFIED`；内容/应用状态 `UNKNOWN` |
| `tests/unit/test_product_read_*.py`、`tests/integration/test_product_read_*.py` 等 | 测试文件存在（如 jwt_verifier、api_contract、auth_contract、audit、postgres_repository、output_boundary、wp03/wp04 等）；**本轮未执行任何测试** | 文件存在 `VERIFIED`；测试结果 `UNKNOWN` |

## 5. Morrishk 源码固定基线（只读）

仓库（rev1 worktree）：`E:\workspace\.scratch\morrishk-site-wo-product-query-rev1`；分支 `feat/wo-web-product-query-local-01-rev1`；固定提交 `0146cee49adb88cf6cff203b5e8629358ea079a5`；调查时 clean。

| 文件/位置 | 用途/核验点 | 标签 |
|---|---|---|
| `config/api.php:94-96` | `productQueryProvider` 固定构造 `MockProductQueryProvider((string)(Yii::$app->params['mockScenario'] ?? 'normal'))` | `VERIFIED` |
| `service/products/ProductServiceFactory.php` | `provider !== 'mock' || dsbitReadEnabledFlag` 时返回 `providerBlocked=true` 的 `ProductViewService`，不构造 Mock 仓储回退；唯一 Provider 端口实现固定 `DisabledDsBitProductProvider` | `VERIFIED` |
| `service/dsbit/DisabledDsBitProductProvider.php` | 零 I/O，不持有 HTTP 客户端/不读上游凭据或地址；`readByDocumentId` 抛 `ProviderConfigException` | `VERIFIED` |

## 6. 前序报告与历史快照引用（未独立重核）

| 来源 | 用途 | 标签 |
|---|---|---|
| `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\wo_end_to_end_integration_assessment_20261228\`（9 份报告 + SHA256SUMS） | 前序只读盘点背景、T3/PDF/证据/旧后台摘要 | `REPORTED_NOT_INDEPENDENTLY_VERIFIED`（除被本包源码再次核实的事实） |
| 审核仓库 `reviewer_packets/20261228_WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01/` | 前序审核包存在性与 Owner 验收依据 | Commit `2fcb41cc…` `VERIFIED`；内容运行时数字 `REPORTED_NOT_INDEPENDENTLY_VERIFIED` |
| 前序 T3 验收（`a97fda18…`；`ar-20261228T065201-18149555` 等） | 说明 Admin 内部候选/证据/Artifact 状态与 Formal Parameter 边界（用户档案/前序报告） | `REPORTED_NOT_INDEPENDENTLY_VERIFIED`（本轮未重查运行数据） |

## 7. 本交付包文件清单

`reviewer_packets/WO-INT-01/`：

1. `WORK_ORDER.md`
2. `CURRENT_STATE_INVENTORY.md`
3. `API_CONTRACT_OPTIONS.md`
4. `AUTHENTICATION_SECURITY_OPTIONS.md`
5. `SCOPE_ENDPOINT_MATRIX.md`
6. `ERROR_VISIBILITY_MATRIX.md`
7. `DATA_EXPOSURE_MATRIX.md`
8. `OWNER_DECISION_MATRIX.md`
9. `IMPLEMENTATION_ACCEPTANCE_CRITERIA.md`
10. `OPEN_ISSUES_AND_DEPENDENCIES.md`
11. `EVIDENCE_INDEX.md`
12. `SHA256SUMS.txt`（覆盖上述 11 个交付文件；不含自身）

## 8. 独立复算与验证方式

1. 核对审核仓库历史决定：
   - `git -C E:\workspace\独立站\morrishk-site-upgrade-review show 7d237049b9772f134e90417574fc825e89ecbc0b:reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/OWNER_DECISION_PRODUCT_READ_CONTRACT_v4_FREEZE_20261212.md`
   - `git -C ... show b944df376c95c4b1c78ab00735ab1ed67eec1f03:reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/P1-3_AUDIT_DESIGN_product_read_20261212.md`
   - `git -C ... show 88842022f66484440d27a08c7e13edcf07c6fc25:reviewer_packets/20261224_P1-2_Q3A_Q10C_Q10D_DECISION_PACKET/OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md`
   - `git -C ... show dd2366f960a23a73bbd3ad6bb1eb82dc7f4eb51f:reviewer_packets/20261224_OWNER_IMPLEMENTATION_AUTHORIZATION_WP02/OWNER_IMPLEMENTATION_AUTHORIZATION_WP02_PRODUCT_READ_20261224.md`
   - `git -C ... show 6b531e5c3c98edb04ffff47532585a3e2f4a27d4:reviewer_packets/20261201_OWNER_DECISION_D28/OWNER_DECISION_D28_20261201.md`
2. 核对 Ds Bit 源码：`git -C E:\workspace\.scratch\dsbit-admin-03-dev rev-parse HEAD` 应为 `a97fda181a38a502976a3ec544e56c78bbaff1d2`，并读取 `src/icpdf/api/{models,handlers,auth,jwt_verifier,config,audit,repository,postgres_repository,app,server}.py`、`.env.example`；行号以该提交为准（本包引述路径/提交为主，不以行号作为唯一证据）。
3. 核对 Morrishk 源码：`git -C E:\workspace\.scratch\morrishk-site-wo-product-query-rev1 rev-parse HEAD` 应为 `0146cee49adb88cf6cff203b5e8629358ea079a5`，读取 §5 所列 3 文件。
4. 复算本交付包 SHA-256：
   - PowerShell：`Get-FileHash -Algorithm SHA256 <file>` 或 `certutil -hashfile <file> SHA256`；
   - 逐文件比对本目录 `SHA256SUMS.txt`（SHA-256 清单不含其自身；交付方提供固定 Commit 后，以该 Commit 树内文件内容复算）。
5. 范围核验：`git -C E:\workspace\独立站\morrishk-site-upgrade-review diff --cached --name-only` 应仅含 `reviewer_packets/WO-INT-01/` 下本工单文件；不得混入审核仓库既有脏工作区其他文件，不得触碰应用源码/数据库/环境配置/生产资源。

## 9. 证据边界声明

- 本包没有从运行中的服务、数据库、浏览器、Keycloak 或外部网络获取实时事实；未重跑测试；
- 未核验 `icpdf_extractor` 其他历史目录/分支、未核验 Morrishk 主仓库旧后台运行环境；
- 未读取 D-15 原始裁定文件和 D-29/D-45 等归档原文（除通过前述设计/决定记录引述外），相关状态以引述来源为限；
- 所有候选 Business API v1 内容、本包推荐方案、验收标准与阈值均为 `PROPOSED`，未经 Owner 批准与 Reviewer 正式复核不得视为契约或实施依据。