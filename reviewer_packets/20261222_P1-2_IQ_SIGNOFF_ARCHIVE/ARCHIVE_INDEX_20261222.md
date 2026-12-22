# P1-2 上游责任方确认稿归档包索引（2026-12-22）

| 字段 | 内容 |
|---|---|
| 任务名称 | P1-2 上游责任方确认稿归档与权威登记准备（2026-12-22） |
| 归档包路径 | `reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/` |
| 归档基线 | `18afee9ecf5d8f924a01600e4af194abb649f65c`（`review/20261212-q8-auth-framework`） |
| 归档分支 | `review/20261222-p1-2-iq-signoff-archive` |
| 归档日期 | 2026-12-22 |
| 统一状态 | `RESPONSIBLE_PARTY_CONFIRMED / PENDING_OFFICIAL_REGISTRATION` |
| 整理方 | Local Agent（按责任方 `wuxiaoxian` 2026-12-22 确认与代填授权整理） |
| 范围边界 | 仅材料归档、哈希核验与登记草案；**不修改既有决策文件、不正式登记、不授权实施** |

## 1. 四份责任方确认稿

原稿来源：`E:\workspace\.scratch\wo_iq_forms\`；以下本包副本与原稿逐字节一致。

| 工单编号 | 文件名 | 字节大小 | SHA256 | 责任方 | 确认角色（确认人 `wuxiaoxian` 兼任） | 确认日期 | 选择结果 | 状态 | 未决项（原样保留） |
|---|---|---:|---|---|---|---|---|---|---|---|
| WO-IQ10 | `WO-IQ10_DOMAIN_TOPOLOGY_SIGNOFF_DRAFT.md` | 4,719 | `a395b15c3288b2ba53955ea7a9ec6aaa56f1c01d72a2e8cd4acd239687e15d72` | 运维 + 安全 | 运维、安全 | 2026-12-22 | **B**：复用 `dsb.<domain>/api/v1`；补充说明：无 | `RESPONSIBLE_PARTY_CONFIRMED / PENDING_OFFICIAL_REGISTRATION` | —（责任方未提出其他未决项） |
| WO-IQ11 | `WO-IQ11_CLIENT_SECRET_ROTATION_SIGNOFF_DRAFT.md` | 6,465 | `422ffc67c2210a001898e740bce4c9ffca483cb743c0c66f6dd9b7104b17dd0c` | 安全 + 运维 | 安全、运维 | 2026-12-22 | **B**：Ds Bit 团队全权负责（仅 `client_secret`） | `RESPONSIBLE_PARTY_CONFIRMED / PENDING_OFFICIAL_REGISTRATION` | 轮换窗口 / 双活窗口、轮换执行方式、审计记录要求、凭据保管要求未提供，待责任方另行补充 |
| WO-IQ21 | `WO-IQ21_NONPROD_CREDENTIALS_SIGNOFF_DRAFT.md` | 6,271 | `830de209e9103fdc85239949699bf24f03f77d45ae3309a4c4671b5326c65f73` | 客户业务负责人 + 安全 | 客户业务负责人、安全 | 2026-12-22 | **A（双方一致）**：允许本地/预发非生产凭证，严格隔离，禁止指向生产数据 | `RESPONSIBLE_PARTY_CONFIRMED / PENDING_OFFICIAL_REGISTRATION` | 原设计文档建议中的附加条件未在本次勾选中另行确认；生产凭证仍明确禁止 |
| WO-IQ12 | `WO-IQ12_TTL_300S_REGISTER_DRAFT.md` | 9,526 | `44bfceeb4d34ec779e754e919199af7ad4838a629a7c89463a5eab6a0aed3d0c` | Ds Bit 负责人 + 运维 | Ds Bit 负责人、运维 | 2026-12-22 | **同意登记** `Q2a=300s` / `Q2c=≤TTL（300s）`；限流配额与环境区分**另行提交** | `RESPONSIBLE_PARTY_CONFIRMED / PENDING_OFFICIAL_REGISTRATION` | 限流配额与环境区分另行提交 |

## 2. 归档时保留的边界与特别说明

1. **WO-IQ10 的 B 不等于 Q10c 已选定**：
   - B（复用 `dsb.<domain>/api/v1`）是 API 域名与环境拓扑项的责任方确认方案，**不代表 Q10c（issuer）已经正式选定**。
   - `dsb.<domain>/api/v1` 还需核对它究竟是 **API Base URL** 还是 **OAuth issuer 标识**；二者不能直接混为一谈。
   - `Q10c = OPEN`、`Q10d = OPEN` 保持不变。

2. **WO-IQ21 的“双方一致”为同一人兼任两个签字角色**：
   - 客户业务负责人与安全两个角色均由 `wuxiaoxian` 确认；本包如实保留该事实。
   - **不得表述为两个独立人员完成了交叉确认**。
   - 该确认仅限非生产凭证许可，**不构成部署授权或生产授权**。

3. **WO-IQ11 仅限 `client_secret`**：
   - 选择 B（Ds Bit 团队全权负责）仅指 OAuth 客户端注册与 `client_secret` 轮换。
   - **不包含 Q10d 的 JWT 签名密钥管理与轮换**；`Q10d` 仍为 `OPEN`。
   - 轮换窗口、执行方式、审计记录要求、凭据保管要求仍待责任方补充。

4. **WO-IQ12 仅登记已确认子项**：
   - 仅确认 `Q2a=300s`（Access Token TTL，不适用于 `client_secret`）与 `Q2c=≤TTL（300s）` 的登记。
   - 限流配额与环境区分**另行提交**；**不得因 TTL 子项登记而将整个 IQ-12 标记为 `CLOSED`**。
   - 目标行位：`PHASE0_OPEN_QUESTIONS_MATRIX.md:30`；`DECISION_REGISTER.md`（`b944df3`）无 IQ-12 行。本包不改写正式登记文件。

5. **当前授权边界保持不变**：
   - `Q3a = D（暂缓）`
   - `Q10c = OPEN`
   - `Q10d = OPEN`
   - `Q5 认证存储 = 无授权`
   - `Q8c JWT 验签实现 = 无授权`

## 3. 本包文件清单

| 文件 | 说明 |
|---|---|
| `WO-IQ10_DOMAIN_TOPOLOGY_SIGNOFF_DRAFT.md` | WO-IQ10 责任方确认稿原件（字节不变） |
| `WO-IQ11_CLIENT_SECRET_ROTATION_SIGNOFF_DRAFT.md` | WO-IQ11 责任方确认稿原件（字节不变） |
| `WO-IQ21_NONPROD_CREDENTIALS_SIGNOFF_DRAFT.md` | WO-IQ21 责任方确认稿原件（字节不变） |
| `WO-IQ12_TTL_300S_REGISTER_DRAFT.md` | WO-IQ12 责任方确认稿原件（字节不变） |
| `ARCHIVE_INDEX_20261222.md` | 本归档索引 |
| `REGISTRATION_DRAFT_IQ10_IQ11_IQ21_IQ12_20261222.md` | 权威登记草案（**未写入正式登记文件**） |
| `IQ10_IQ11_IQ21_IQ12_REGISTRATION_COMPLETION_REPORT_20261222.md` | 归档与登记准备完成报告 |
| `INDEPENDENT_REVIEW_CHECKLIST_20261222.md` | 独立 Reviewer 检查清单（待复核） |
| `SHA256SUMS.txt` | 本包文件 SHA256 清单 |

## 4. 既有正式文件状态

- 本归档包为独立回收包，未覆盖 `OWNER_DECISION_*`、`P1-2_AUTH_DESIGN_product_read_20261212.md`、`PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md` 或任何既有决策文件。
- 未修改 `14_phase0_authority_adjudication/DECISION_REGISTER.md`、`14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md`、`12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md`。
- 权威登记仍待 Owner 或授权维护人按 `DECISION_REGISTER.md:18-23` 的记录规则处理；本包仅提供归档与登记草案。