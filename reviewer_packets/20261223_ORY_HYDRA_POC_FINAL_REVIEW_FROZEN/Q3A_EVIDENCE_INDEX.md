# Q3a 证据索引

| 项 | 值 |
|---|---|
| 工单 | `WO-Q3A-REASSESS-001` |
| 文档状态 | `PENDING_OWNER_REVIEW` |
| 日期 | `2026-12-23` |
| 权威基线 | `esanwu-bot/morrishk-site-upgrade-review` `main@acab0473d64dd5a4e9eac621625e04de16924584`（PR #3 合并后） |
| 证据性质说明 | 本索引仅用于本报告结论追溯；不改变被引用文件的原始状态 |

## 1. 本地证据清单

| 编号 | 文件/路径 | 版本、commit 或日期 | 证据日期 | 支持的结论 | 限制/备注 |
|---|---|---|---|---|---|
| `EV-01` | `reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/OWNER_DECISION_P1-2_Q3_Q4_20261212.md` | 2026-12-12 11:33 决定记录；仓库 `main@acab0473` | 2026-12-12 | Q3a=D（暂缓）；Q3b=RFC 6749 §5.2；Q4=JWT 仅为技术方向；不授权签发/密钥/验签/AS；Q3a 暂缓不等于否决自建最小 AS | 转录文件，非新裁定；Q3a 的后续变更需另行 Owner 书面决定 |
| `EV-02` | `reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/OWNER_DECISION_P1-2_Q2c_Q5_20261212.md` | 2026-12-12 11:34 决定记录；`main@acab0473` | 2026-12-12 | Q2c ≤ TTL（300s）；Q5=A 单独申请；Q2b OPEN；无认证存储授权；Q3a 仍 D；Q10d OPEN | Q2c “JWT 自然过期/不需要 S4”是条件性历史假设，2026-12-22 正式登记已明确不是批准机制 |
| `EV-03` | `reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/OWNER_DECISION_P1-2_Q2a_TTL_20261212.md` | 2026-12-12 11:29 决定记录；`main@acab0473` | 2026-12-12 | Q2a=300s（Access Token，不含 client_secret）；缩短 TTL 提高 AS 可用性要求；不授权认证实现/AS/存储/部署 | 后续 Q2a/Q2c 于 2026-12-22 才完成正式登记 |
| `EV-04` | `reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/OWNER_DECISION_P1-2_Q1_401_403_20261212.md` | 2026-12-12 10:51 决定记录；`main@acab0473` | 2026-12-12 | Q1=B（认证失败 401，授权/资源 403，RFC 6750 挑战头）；需正式契约变更；不授权认证编码 | 与 AS 选型不直接冲突；说明 RS 契约需保持独立于 AS Token 端点错误格式 |
| `EV-05` | `reviewer_packets/20261212_Q8_AUTH_FRAMEWORK_2db6ffb/OWNER_DECISION_P1-2_Q8_SCOPE_20261212.md` | 2026-12-12 14:04 决定记录；`main@acab0473` | 2026-12-12 | Q8a 仅 RS 侧认证框架 + 抽象校验接口；Q8b 不新增依赖；Q8c 暂不写算法相关代码，不引入密钥加载/公钥获取/验签逻辑 | 不授权 AS/真实验签/存储/审计/部署 |
| `EV-06` | `reviewer_packets/20261212_Q8_AUTH_FRAMEWORK_2db6ffb/OWNER_DECISION_P1-2_Q8_D1-D3_20261212.md` | 2026-12-12 14:31 决定记录；`main@acab0473` | 2026-12-12 | 无注入校验器时 fail-closed 返回空体 500；RS 框架已实现但无真实验签；禁止回退到测试替身或放行 | 说明 AS 选型前 RS 当前只能使用测试替身 |
| `EV-07` | `reviewer_packets/20261212_Q8_AUTH_FRAMEWORK_818bcad_FOLLOWUP/OWNER_DECISION_Q8_PUSH_20261212.md` | 2026-12-12 17:09 决定记录；`main@acab0473` | 2026-12-12 | Q8=A RS 框架推送；推送不构成部署、对外暴露、Token 验签（Q10c/Q10d OPEN）、AS（Q3a D）/凭证/存储/审计/Morrishk 实际调用授权 | 仅为推送记录，不是生产就绪证明 |
| `EV-08` | `reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/P1-2_AUTH_DESIGN_product_read_20261212.md` | v1.2，2026-12-12；`main@acab0473` | 2026-12-12 | 单调用方 Client Credentials 架构；G1–G11 历史依据；L1/L2/L3 不变量；K1 跨项约束；JWT/opaque 依赖对比；AS 存储依赖 S1–S4；issuer/audience/alg 待决 | 部分历史材料引用状态标注未核对；文件自身声明不是裁定；其中历史 TTL/opaque 等旧提案已被后续 Owner 决定替代 |
| `EV-09` | `reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md` | v4 草案，2026-12-12；`main@acab0473` | 2026-12-12 | Q10a realm=`dsbit-business-api`；Q10b audience 同为 `dsbit-business-api`；Q10c/Q10d 仍 OPEN；audience 决定不代表 scope 授予 | 草案/冻结相关文本；不是 AS 实现或凭据授权 |
| `EV-10` | `reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/OWNER_DECISION_PRODUCT_READ_CONTRACT_v4_FREEZE_20261212.md` | 冻结决定，2026-12-12；`main@acab0473` | 2026-12-12 | 契约 v4 冻结不裁定 Q2–Q5、Q9、Q10c/Q10d/Q11/Q12，不授予 scope；Q10b 仅确定 audience 标识 | 不将 v4 冻结误解为认证整体批准 |
| `EV-11` | `reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/P1-3_AUDIT_DESIGN_product_read_20261212.md` | v1.1，2026-12-12；`main@acab0473` | 2026-12-12 | 审计字段 `caller_client_id` 只取已验证 Token 的 client_id；禁止记录 token/secret；审计实现/存储未授权；D-15 范围 | 审计设计不授权实现；token 校验细节（如 SIG_INVALID/AUD_MISMATCH）待 Q10c/Q10d 核对 |
| `EV-12` | `14_phase0_authority_adjudication/OWNER_DECISION_IQ11_IQ21_IQ12.md` | 2026-12-22；`main@acab0473` | 2026-12-22 | IQ-11 B：Ds Bit 团队负责 OAuth 客户端注册与 client_secret 轮换，不含 JWT 签名密钥，细节仍 OPEN；IQ-21 A + 三限制仅政策方向；IQ-12 仅 Q2a/Q2c 子项登记；Q2c 历史假设不是批准机制；不变边界 | 本文件是正式登记依据；不授权任何实际凭据/AS/JWT/存储/部署 |
| `EV-13` | `12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md` | v1.4，2026-12-22；`main@acab0473` | 2026-12-22 | IQ-10 问题/现状/选项（B `dsb.<domain>/api/v1`）与 IQ-22 A/B/C；IQ-11/12/21 当前状态与边界；Q3a 相关背景（无 OAuth2 实现，静态桩） | IQ-10 裁定记录表在 v1.4 仍待填/矩阵 `OPEN`/`PARTIALLY_CONFIRMED`；实际环境未核验；不改写该文件 |
| `EV-14` | `12_dsbit_business_api_integration_design/Ds Bit ↔ Morrishk Business API Integration Design v1.md` | v1.3，文档日期见文件头；`main@acab0473` | 历史设计基线 | OAuth2 Client Credentials、Ds Bit 同时为 AS/RS、每环境独立 client、Token 端点 Basic 认证、环境 Base URL 占位、§14.2 审批边界 | **限制**：§4.3 仍为历史 opaque/900s/60s 撤销提案，§4.2 5 个 scope、§4.3 与后续 Owner 决定（JWT、300s、Q2c、Scope v2 两 scope）不一致；只能作为历史方案/背景，不能覆盖更新决定 |
| `EV-15` | `14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md` | 2026-12-22 更新；`main@acab0473` | 2026-12-22 | IQ-10 `PARTIALLY_CONFIRMED`、IQ-11/21 已登记但 Reviewer PENDING、IQ-12 部分、IQ-22 `PARTIALLY_CONFIRMED`；状态口径与兼任确认说明 | 矩阵部分内容先于 IQ-10 Owner 方向确认/后续 RQ；以最新 Owner 书面决定为准，不自行升级 |
| `EV-16` | `14_phase0_authority_adjudication/DECISION_REGISTER.md` | `main@acab0473`；PR #3 合入的正式登记版本 | 2026-12-22 | IQ-11/IQ-21 正式登记、IQ-12 子项登记、Reviewer PENDING、Q3a/Q10c/Q10d/Q5/Q8c 不变边界 | 报告不修改该文件；不将 Reviewer PENDING 改写成通过 |
| `EV-17` | `reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/WO-IQ11_CLIENT_SECRET_ROTATION_SIGNOFF_DRAFT.md` | 责任方确认稿，2026-12-22；`main@acab0473` | 2026-12-22 | IQ-11 责任范围仅 client 注册与 `client_secret` 轮换，明确不含 JWT 签名密钥管理/轮换（Q10d OPEN）；轮换窗口/执行/审计/保管仍 OPEN | 责任方 `wuxiaoxian` 兼任安全+运维，非独立双人交叉确认；不授权实际操作 |
| `EV-18` | `reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/WO-IQ21_NONPROD_CREDENTIALS_SIGNOFF_DRAFT.md` | 责任方确认稿，2026-12-22；`main@acab0473` | 2026-12-22 | IQ-21 非生产凭证政策 A + 三限制；仅政策方向，不授权凭据操作/AS/部署；同一人兼任客户业务负责人+安全 | 不是实际凭据授权；本地/staging 实际执行需另批 |
| `EV-19` | `reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/WO-IQ12_TTL_300S_REGISTER_DRAFT.md` | 2026-12-22；`main@acab0473` | 2026-12-22 | Q2a=300s/Q2c≤TTL（300s）登记；Q2c 自然过期仅条件性历史假设；限流/环境区分/Q2b OPEN；不改变 Q3a/Q10c/Q10d/Q5/Q8c | 不授权 AS/JWT/存储/凭据 |
| `EV-20` | `reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE_ADDENDUM/REVIEWER_VERDICT_IQ10_20261222.md` | 2026-12-22；`main@acab0473` | 2026-12-22 | IQ-10 选项 B 仅确认方向，环境隔离/IQ-22 依赖未解决；边界保持 Q3a=D、Q10c/Q10d OPEN、Q5/Q8c 无授权 | Reviewer 补充结论；正式登记状态以 Owner 后续文件为准；本报告不修改 |
| `EV-21` | `E:\workspace\icpdf-extractor` `src/icpdf/api/auth.py`、`tests/integration/_product_read_auth_doubles.py` | 仓库 HEAD `818bcadfbf056337df2c2c598c24ac6689415c46`（2026-12-12） | 2026-12-12 | RS 侧认证框架和测试替身存在；注释/实现明确 Q10c/Q10d OPEN、无真实验签器 | 无 AS/Token 签发/真实校验代码；不得把测试替身当生产认证 |
| `EV-22` | 项目目录 `WO_IQ10_IQ22_ENVIRONMENT_TOPOLOGY.md`、`WO_IQ10_IQ22_DEPLOYMENT_DEPENDENCY.md`、`WO_IQ10_IQ22_OWNER_DECISION_BRIEF.md` | 2026-12-22 生成（项目目录 `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat`） | 2026-12-22 | IQ-10 环境隔离/域名拓扑无完整证据；IQ-22 无获批部署方案；G0 是冻结预备环境不是生产、无 `/api/v1`；Base URL 命名冲突；不能升级 IQ-10/IQ-22 | 基于当时只读证据；后续 RQ 未收集，状态保持 |
| `EV-23` | 项目目录 `WO_IQ10_IQ22_RQ_GAPS_AND_CONFLICTS.md`、`WO_IQ10_IQ22_RQ_STATUS_RECOMMENDATION.md`、`WO_IQ10_IQ22_RQ_COLLECTION_FORM.md` | 2026-12-22 生成；RQ 收集包 | 2026-12-22 | RQ-01~RQ-09 均未获书面答复（0/9）；环境隔离、G0 共用、非生产隔离、staging 存在性等保持 OPEN；无据不升级 | 本报告只沿用事实缺口，不代替责任方作答 |
| `EV-24` | 项目目录/仓库 `reviewer_packets/20261222_P1-2_IQ_FINAL_REVIEW_FROZEN/*`、PR #3 合并记录 | 合并提交 `acab0473d64dd5a4e9eac621625e04de16924584`（tree `88b102748ca2e1ab5dd1b5ea35bc6352de356572`），2026-12-23 | 2026-12-23 | IQ-11/IQ-21/IQ-12（Q2a/Q2c）登记文件已干净合入 `main`；PR #2 关闭但保留历史；原冻结分支 `b449f6c` 未删除；Reviewer PENDING 不变 | 这是仓库治理状态证据，不构成 AS/OAuth/JWT/凭据/部署授权 |
| `EV-25` | 项目目录 `OWNER_DECISION_IQ10_IQ22_RQ_CLOSEOUT_20261222.md`（用户消息提及） | 当前项目目录**未找到该文件** | — | 不能作为本报告已复核证据 | `NOT_FOUND`：不得推测其内容或状态；如需引用须提供文件或路径 |

## 2. 外部规范性参考（技术分析参考，不是本地治理登记）

| 编号 | 标准/资料 | 用途 | 限制 |
|---|---|---|---|
| `STD-01` | RFC 6749《The OAuth 2.0 Authorization Framework》§4.4 Client Credentials、§5.2 Error Response、§2.3.1 Client Authentication | Client Credentials 流程、client_secret_basic、Token 端点错误格式 | 通用标准；不取代本项目 Q3b/Q4/Q10c/Q10d 等决定 |
| `STD-02` | RFC 6750《The OAuth 2.0 Authorization Framework: Bearer Token Usage》§3/§3.1 | Bearer 挑战头与 401/403 语义背景 | Q1 已决定采用 401/403 方向并需正式契约变更；具体契约以 v4 流程为准 |
| `STD-03` | RFC 7662《OAuth 2.0 Token Introspection》 | Opaque Token 的 introspection 依赖与 RS-AS 运行关系分析 | 仅作为 opaque 方案对比依据；本报告不建议改用 opaque |
| `STD-04` | RFC 7009《OAuth 2.0 Token Revocation》 | Token 撤销端点与撤销传播分析 | 是否采用撤销端点/撤销名单由 K1/Q2c 决定 |
| `STD-05` | RFC 7517《JSON Web Key (JWK)》 | JWT 验签公钥/JWKS 分发与 `kid` 轮换背景 | 具体算法/JWKS 参数由 Q10d 决定 |
| `STD-06` | RFC 8414《OAuth 2.0 Authorization Server Metadata》 | AS 元数据/发现端点评估 | 是否启用、issuer 值待 Q10c；不授权实施 |

## 3. 证据覆盖与缺口

- 已覆盖：Q3a/Q4/Q2a/Q2c/Q5/Q8/Q10a/Q10b 的 Owner 决定与边界；IQ-11/IQ-21/IQ-12 的正式登记与责任方确认；IQ-10/IQ-22 的环境/网络缺口；现有 RS 框架状态；审计设计边界。
- **未覆盖/未验证**：
  1. `Q10c` issuer 正式值：无书面裁定。
  2. `Q10d` 签名算法/JWKS/clock-skew/密钥长度：无书面裁定。
  3. `K1` 撤销传播机制：无书面裁定；Q2c 自然过期仅为条件性历史假设。
  4. JWT 签名密钥管理与轮换责任人：未指定，IQ-11 明确不含。
  5. Q5 认证存储：无授权，无具体存储设计/DDL/实例。
  6. IQ-10/IQ-22：域名、环境隔离、G0 复用、网络路径与部署方案未完成；RQ-01~RQ-09 无书面答复。
  7. AS 产品 PoC/性能/资源消耗/安全评审：本次未安装或测试任何 AS，因此所有产品能力评价仅为文档级技术分析。
  8. `OWNER_DECISION_IQ10_IQ22_RQ_CLOSEOUT_20261222.md`：当前项目目录未找到，未纳入证据支持。
- 结论限制：本索引不能用于声称 Q3a 已决定、AS 已选型、JWT 已可实施或任何凭据/部署已获授权。