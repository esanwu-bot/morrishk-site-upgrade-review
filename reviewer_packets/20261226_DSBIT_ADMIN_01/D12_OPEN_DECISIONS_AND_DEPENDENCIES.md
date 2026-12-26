# D12 待 Owner 决策与 Ds Bit 外部确认事项（OPEN_DECISIONS_AND_DEPENDENCIES）

| 项 | 值 |
|---|---|
| 文档编号 | `D12` |
| 所属工单 | `WO-DSB-ADMIN-01` v1.1（审批对象固定提交 `8959473ae7456793964ed80a2d1b427871005b02`；Owner 2026-12-26 已批准规划执行；规划交付物尚未 OWNER_ACCEPTED） |
| 文档状态 | 规划草案（修订 R1，待 Reviewer 复核）；**本文件仅为待决策/待确认事项登记与建议，不构成任何批准、外发或实施授权** |
| 证据标注 | `【A 事实】` / `【B 决策】` / `【C 待确认】` / `【D 新待决策】` |
| 台账口径 | 引用 WP-A 既有 `OD-WPA-*`/`EC-*`/`CQ-*` 编号；新增管理后台待决策项以 `OD-DSB-ADMIN-01` 起编号；**不另建平行台账** |

---

## 1. 说明

1. **权威台账**：WP-A 的 `WPA_DECISION_AND_BLOCKER_REGISTER.md`、`WPA_EXTERNAL_CONFIRMATION_REGISTER.md`、`WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 为既有编号的权威来源；本文件只做“与本管理后台工单相关项的索引与影响说明”，不复制、不修改其状态。
2. 截至规划基线（`2c59ddb`）：Owner 已签 `OD-WPA-01`～`OD-WPA-04`；`OD-WPA-05`～`OD-WPA-15` 共 11 项仍 `PROPOSED_PENDING_OWNER_SIGNATURE`；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`（未外发、0 份外部书面回复）；P0 门禁分母 15，满足 1/15（仅 `CQ-21` 记 `MET_O_ONLY`），`CQ-17` 按 `OD-WPA-04` 移出 P0 转 P1；真实实施准入 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`。
3. 本文件新增的 `OD-DSB-ADMIN-01`～`04` 均为**待 Owner 决策**，未签署；在签署前，D01～D11 中涉及它们的方案均为“建议/备选”，不得实现、不得写成已批准。
4. `EC-*` 外发须 Owner 明确授权；本工单不授权任何外发、不连接真实环境、不修改 Morrishk 代码。

---

## 2. 新增待 Owner 决策事项（`OD-DSB-ADMIN-01`～`04`）

### 2.1 `OD-DSB-ADMIN-01` 管理后台认证、角色权限与操作审计

| 项 | 内容 |
|---|---|
| 问题 | 管理后台采用何种管理员认证方式、角色模型与权限矩阵、审计事件字段与保留期？ |
| 建议选项 | 认证：A 本地账号+MFA / B 接入 Ds Bit/Keycloak OIDC / C 混合（主 OIDC + 受控应急账号）；角色：D06 的 `R1`～`R5` 建议（可合并，不得默认全员拥有发布/撤回）；审计：D06 `AUD-ADM-001`～`010` 与字段清单（操作人、时间、类型、对象、前后关键字段脱敏、原因、关联 ID、结果、来源 IP 可选）；保留期：待 `EC-OPS-03` 后确定 |
| 建议倾向 | 仅作讨论起点：认证优先评估 B（与现有 Keycloak/`EC-OPS-04` 规划对齐），并保留受控应急路径（C）需安全确认；审计采用最小必要字段 + 脱敏 + 追加写入；是否强制职责分离（审核员与发布管理员不兼任）请 Owner 明确 |
| 影响 | 决定 D06 权限矩阵能否落地、D09 用户/角色/审计页面规格、D08 审计存储与保留、D10 `AC-ADM-020`～`026` 是否可执行 |
| 依赖 | `EC-OPS-04`（Realm/Client Scope/轮换）、`EC-OPS-03`（审计位置/保留/联查）；D-15 现有范围仅 RS 请求级最小 JSONL 审计（见 §6.4） |
| 状态 | 【D】待 Owner 决策；**不得假定已批准** |

### 2.2 `OD-DSB-ADMIN-02` 首期单租户假设与 D-29 出处

| 项 | 内容 |
|---|---|
| 问题 | 首期是否按单租户设计？原草案所称“D-29 单租户决策”的原始出处是什么？ |
| 现状 | 【C】现有审核仓库与 `icpdf-extractor` 可检索文档中未找到 D-29 原文/提交/哈希；D01 §5、D06 §1、D08 §2 已按“规划假设（D-29 出处待补）”处理 |
| 建议选项 | ① Owner 提供 D-29 原始出处（文件/提交/哈希）→ 升级为既有决策引用；② 无法提供则 Owner 确认“首期单租户”为规划假设并纳入后续决策记录；③ 若未来需多租户，仅保留扩展点，另行立项 |
| 影响 | 决定 D01 §5、D06 角色边界、D08 §2 数据模型扩展点表述；不影响首期功能清单本身 |
| 依赖 | 无外部 EC；Owner 决策 |
| 状态 | 【D】待 Owner 确认 |

### 2.3 `OD-DSB-ADMIN-03` 低置信度 MPN 规则与身份唯一性边界

| 项 | 内容 |
|---|---|
| 问题 | 是否存在“低置信度 MPN”概念？其定义、阈值、判定输入与人工复核流程是什么？唯一性约束是否仅对“已确认且有效身份”生效？ |
| 现状 | 【A】IQ-01（已登记原则，待签署）仅有“Brand 缺失/无法确认/归一冲突 → 待确认，不自动合并”；候选 v1 §4.2 有 `CONFIRMED`/`PENDING_BRAND`/`PENDING_CONFLICT`/`INVALID`；现有决策登记与候选契约均**无“低置信度”定义或阈值** |
| 建议选项 | ① 不引入“低置信度”自动判定，仅保留 IQ-01 待确认条件（推荐作为保守基线）；② 引入但由 Ds Bit/业务定义可解释规则与阈值，且仅作“进入人工复核队列”的提示，**不得自动确认或自动合并**；③ 暂缓，待 `EC-DSB-05`/`06` 书面确认后再定 |
| 影响 | 决定 D04 是否启用 `PENDING_REVIEW`、D09 `PG-ADMIN-202` 页面范围、D08 身份唯一性约束、D10 `AC-ADM-005` |
| 依赖 | `EC-DSB-05`（四键/唯一性/跨表冲突）、`EC-DSB-06`（`MpnNormalizer` 规范与测试向量）、`OD-WPA-06`/`07` |
| 状态 | 【D】待 Owner/Ds Bit 确认；**未定前不启用自动规则** |

### 2.4 `OD-DSB-ADMIN-04` 部署环境、技术栈与运行归属

| 项 | 内容 |
|---|---|
| 问题 | 管理后台部署在哪个环境（非生产/生产）、采用何种技术栈/存储、由谁运行维护与值班？ |
| 建议选项 | ① 与 Ds Bit 现有后端技术栈一致（利于团队维护，需 `EC-DSB-04`/`EC-OPS-01` 确认环境与网络）；② 独立后台应用（边界清晰，需新增运维归属与部署方案）；③ 暂缓至阶段 B 前确定（仅明确责任人） |
| 影响 | 影响 D08 存储选型与部署建议、D09 环境标识 `PG-ADMIN-903`、D11 阶段 F、D12 运行归属；不改变业务需求本身 |
| 依赖 | `EC-DSB-04`（RS 基线/部署方案）、`EC-OPS-01`（反代/网络）、`EC-OPS-05`（运维安全书面确认）；`OD-WPA-01`（已签 Option A，仅约束 Morrishk 侧） |
| 状态 | 【D】待 Owner 决策；规划只提建议，不选定 |

---

## 3. WP-A 既有待签 Owner 决策（`OD-WPA-05`～`OD-WPA-15`）与本工单关联

> 状态均为 `PROPOSED_PENDING_OWNER_SIGNATURE`（截至 `2c59ddb`）；权威定义见 WP-A 决策登记册，本表仅列管理后台影响。

| 编号 | 事项（简） | 对本工单的影响 | 本工单落点 |
|---|---|---|---|
| `OD-WPA-05` | 详情定位键与公开 URL 方案 | 后台身份键 `product_business_key` 编码/定位；D08 `product_identity` 字段 | D04、D08 |
| `OD-WPA-06` | MPN 规范化规则统一 | 后台身份归一展示、`normalizer_version`、复核队列；D09 `PG-ADMIN-201`/`202` | D04、D09 |
| `OD-WPA-07` | 多文档消歧与 `ProductLocator`/SYN-012 修订授权 | 文档关联/主文档选择；D05、D09 `PG-ADMIN-304` | D05、D09 |
| `OD-WPA-08` | 价格/库存权威来源与询价制策略 | 后台是否维护/展示价格库存字段；D08 §8 不设已批准字段 | D08 |
| `OD-WPA-09` | 真实发布公开策略与最小 Scope 原则 | 发布闸门、暂停/撤回可见性、后台发布检查项；D07 §3～§4 | D03、D07、D09 |
| `OD-WPA-10` | 上游状态码到站点对外映射与防枚举 | 撤回后详情返回码（410/404）；D07 §4 第 5 问 | D07、D12 |
| `OD-WPA-11` | 依赖故障（含空体 500）与重试/熔断策略 | 后台异常重试参数与上游不可用提示；D11 §5 | D11 |
| `OD-WPA-12` | 产品撤回传播 SLA 目标与缓存失效模式 | 暂停/撤回/恢复的传播与缓存失效；后台提示与对账；D07 §7 | D07、D09、D11 |
| `OD-WPA-13` | 本地 Keycloak 开发参数偏差处置 | 若后台认证选 OIDC，开发环境参数边界 | D06 |
| `OD-WPA-14` | 凭证保管/轮换维护窗口与生产回滚禁 Mock | 后台与 API Client 凭据管理边界；D09 `PG-ADMIN-801`/`802` | D06、D09 |
| `OD-WPA-15` | IQ 治理签署闭环与决策效力顺序 | 候选 v1 未冻结、IQ-01 待签署对本规划的效力边界 | D04、D12 |

> 已签 `OD-WPA-01`～`04` 的边界（Option A、Mode R、Option U2、方案 B 七项参数）已分别在 D01/D07/D08/D09 引用，不再列为待办。

---

## 4. Ds Bit / 运维外部书面确认事项（`EC-*`，21 份全部 `PREPARED_NOT_SENT`）

> **未外发、0 份外部回复**；外发须 Owner 明确授权。本表仅列与 Ds Bit 管理后台相关的确认点与影响。

| 编号 | 确认事项（简） | 与管理后台的关系 | 状态 |
|---|---|---|---|
| `EC-DSB-01` | 接口范围、契约版本、参数、游标语义、`items` 字段、交付计划 | 发布/详情/搜索对接；`PG-ADMIN-506` 对账方式 | `PREPARED_NOT_SENT` |
| `EC-DSB-02` | 候选 v1 Phase 0 阻断项与冻结证明 | 候选冻结前不得视为已生效契约 | `PREPARED_NOT_SENT` |
| `EC-DSB-03` | 三环境 Base URL、前缀与网关映射 | 后台/API 环境标识与对接地址（阶段 D/F） | `PREPARED_NOT_SENT` |
| `EC-DSB-04` | RS 权威 commit/分支合并基线与反代部署方案 | 后台部署环境与运行基线（`OD-DSB-ADMIN-04`） | `PREPARED_NOT_SENT` |
| `EC-DSB-05` | 四键关系/编码、多文档唯一性与跨表冲突 | 身份键、文档唯一性、冲突处理 | `PREPARED_NOT_SENT` |
| `EC-DSB-06` | `MpnNormalizer` 正式规范、版本与测试向量 | 身份归一展示与复核 | `PREPARED_NOT_SENT` |
| `EC-DSB-07` | 响应 Schema、身份状态模型、发布枚举收敛、可提供字段 | 后台字段清单、发布/身份枚举收敛、文档 schema | `PREPARED_NOT_SENT` |
| `EC-DSB-08` | RS 最终防枚举状态码/挑战头与 `X-Request-Id` 规则 | 撤回/不可用对外码与关联 ID（D07、D11） | `PREPARED_NOT_SENT` |
| `EC-DSB-09` | JWKS/DB/审计故障响应格式、`Retry-After` 与限流现状 | 上游异常分类与重试策略（D11） | `PREPARED_NOT_SENT` |
| `EC-DSB-10` | RS 最终校验 Scope 全集与端点映射 | 管理后台权限与 API scope 分离（D06、D09） | `PREPARED_NOT_SENT` |
| `EC-DSB-11` | Token Endpoint 直连 Keycloak OIDC 拓扑确认 | 若后台/API 采用 OIDC 的端点拓扑 | `PREPARED_NOT_SENT` |
| `EC-DSB-12` | 产品撤回事件/增量同步机制与传播 SLA | 撤回/暂停传播、缓存失效、对账（D07、D11） | `PREPARED_NOT_SENT` |
| `EC-DSB-13` | 分类技术治理与分类端点范围 | 首版分类已下线（`OD-WPA-04`），转后续阶段跟踪 | `PREPARED_NOT_SENT` |
| `EC-DSB-14` | 具名 Ds Bit 接口/联调对接人与响应窗口 | 阶段 B/D 对接资源（D11 §4） | `PREPARED_NOT_SENT` |
| `EC-OPS-01` | 入口反代与 Morrishk 出口网络放通 | 后台部署网络与环境（`OD-DSB-ADMIN-04`） | `PREPARED_NOT_SENT` |
| `EC-OPS-02` | 限流配额与 `Retry-After` 参数 | 重试/退避参数（D11 §5） | `PREPARED_NOT_SENT` |
| `EC-OPS-03` | 非生产 RS 审计日志位置、保留期与联合查询流程 | 后台审计保留与联查（`OD-DSB-ADMIN-01`） | `PREPARED_NOT_SENT` |
| `EC-OPS-04` | Keycloak 各环境 Realm/Client Scope 计划与 Secret 轮换 Runbook | 后台认证、API Client 展示与轮换流程 | `PREPARED_NOT_SENT` |
| `EC-OPS-05` | IQ-10/IQ-22 完整书面确认（RQ-01～09、Q10c 前置） | 运维/安全前提（阶段 F） | `PREPARED_NOT_SENT` |
| `EC-PM-01` | PM 分类与参数种子、IQ-04/IQ-05 业务裁定 | 首版分类下线，不涉及分类种子；参数字典展示（`PG-ADMIN-901`） | `PREPARED_NOT_SENT` |
| `EC-PM-02` | IQ-20 MPN 模糊查找业务裁定 | 后台 MPN 查询是否仅精确（建议仅精确，与 `OD-WPA-04` 一致） | `PREPARED_NOT_SENT` |

---

## 5. WP-A 准入矩阵状态快照（引用，不修改）

| 项 | 状态（截至 `2c59ddb`） |
|---|---|
| P0 分母 | 15（`CQ-17` 按 `OD-WPA-04` 裁剪移出 P0，转 P1） |
| P0 满足数 | 1/15（仅 `CQ-21` 记 `MET_O_ONLY`） |
| 其余 P0（14 项） | `UNMET`（`PARTIAL` 计入未满足）：`CQ-01`～`CQ-11`、`CQ-13`、`CQ-15`、`CQ-18`、`CQ-20`；其中 `CQ-02` 条件已触发仍 `UNMET`；`CQ-01`/`CQ-13` 仅 `PARTIAL` |
| P1/P2 | `CQ-12`、`CQ-14`、`CQ-16`、`CQ-17`、`CQ-19`、`CQ-22` 未闭合（`OPEN`/转后续跟踪） |
| `product.read` | `NOT_READY`（v4 仅单文档 8 字段；候选 v1 未冻结） |
| WP-02 | `NOT_AUTHORIZED` |
| 实施准入 | `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL` |

> 本工单（管理后台规划）**不改变**上述准入结论；规划交付完成也不代表实施准入通过。

---

## 6. 补充待确认项（v1.1 新增）

### 6.1 D-29 出处

- 现状：原草案称“D-29 单租户决策”，在审核仓库与 `icpdf-extractor` 现有可检索文档中未找到原文/提交/哈希。
- 处理：降级为“规划假设（待确认）”（`OD-DSB-ADMIN-02`）；D01 §5、D06 §1、D08 §2 已按假设标注；Owner 提供原始出处后再升级为既有决策引用。
- 影响：若 D-29 实际存在且内容不同（例如非单租户或多租户要求），需回改 D01/D06/D08/D12 相关表述。

### 6.2 低置信度 MPN 规则

- 现状：现有决策登记/候选契约无“低置信度”定义、阈值或原文依据；IQ-01 仅有“Brand 缺失/无法确认/归一冲突 → 待确认”。
- 处理：列为待确认业务规则（`OD-DSB-ADMIN-03`）；D04 中 `PENDING_REVIEW` 明确标【D】且未签前不启用；D09 `PG-ADMIN-202` 不启用低置信度自动规则。
- 影响：若 Owner 决定引入，须补充定义、输入、阈值、复核流程、审计与误判处理，并重新评估 D04/D08/D09/D10。

### 6.3 管理后台审计字段与保留期

- 现状：D-15 仅覆盖 RS 请求级最小 JSONL 审计（`operation`、`correlation_id`、`outcome`、`reason`、`status_code`、`timestamp`、`client_ip`、固定白名单 `request_parameter_names`、认证后 `caller_client_id` 等）；管理后台所需的操作人、前后关键字段、原因等**属于新增设计**。
- 处理：随 `OD-DSB-ADMIN-01` 待 Owner 决策；保留期关联 `EC-OPS-03`；D06 §4.3 已明确“不声称已由 D-15 批准”。

### 6.4 D-15 来源验证状态与快照建议

- 文件：`icpdf-extractor/docs/WP02_PRODUCT_READ_LOCAL_IMPLEMENTATION.md`
- 提交：`27e7227ac61a5beb0c6adf73d9284690f4235766`（分支 `feat/product-read-wp02-20261224`）
- 文件 SHA-256：`da8fe392180118481e8ce33a6ba722f8d75cd48788d4330a45d7c52dbef9120a`
- 远端可达性：`icpdf-extractor` 的 `origin` 为 `https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor`，**并非 GitHub `esanwu-bot/icpdf-extractor`**；Reviewer 在 GitHub 按该 SHA 查找无法解析属主机不匹配。
- 建议：在后续审核包中保留 D-15 相关文件的来源摘录快照（或可核验的离线摘要 + 哈希清单），供无法访问 codeup 的 Reviewer 核对；本规划包不复制 `icpdf-extractor` 代码正文（避免越界与体积膨胀），仅登记来源与哈希。该快照是否纳入后续 packet 由 Owner/Reviewer 决定。

### 6.5 分类维度未来恢复（后续范围，不进入首期模型）

- 【B】`OD-WPA-04` 方案 B：首期**整体下线分类维度**（首页/搜索页/列表页/详情页/数据与接口）；`CQ-17` 已按该决策移出 P0 分母并转 P1 后续跟踪。
- 处理（修订 R1）：首期数据模型**不设分类字段、不设分类占位字段、不做分类透传/映射**（D08 §8）；首期页面/导航不提供分类维护、分类筛选或分类展示入口（D02、D09）。
- 未来若需恢复分类维度，须由 Owner 重新决策（关联 `OD-WPA-04`、`CQ-17`、`EC-DSB-13`、`EC-PM-01`），并另行评估数据模型、接口与页面影响；本文件仅作后续事项登记，不预先承诺任何字段或入口。

---

## 7. 决策依赖关系与建议顺序

```mermaid
flowchart TD
    O1["OD-WPA-05/06/07/08/09/10/11/12/13/14/15<br/>待 Owner 签署"] --> B["阶段 B 契约冻结"]
    D1["OD-DSB-ADMIN-01 认证/权限/审计"] --> B
    D2["OD-DSB-ADMIN-02 单租户/D-29 出处"] --> B
    D3["OD-DSB-ADMIN-03 低置信度 MPN"] --> B
    D4["OD-DSB-ADMIN-04 部署/技术栈/归属"] --> F["阶段 F 上线审批"]
    E1["EC-DSB-01/02/05/06/07 等书面确认<br/>（须 Owner 授权外发）"] --> B
    E2["EC-DSB-12/EC-OPS-02/03 等"] --> D["阶段 D/E 验证"]
    B --> C["阶段 C 开发授权"]
    C --> D
    D --> E["阶段 E 安全/权限/撤回验证"]
    E --> F
```

**建议决策顺序（供 Owner 参考）**：
1. 先处理**不依赖外部确认**的 `OD-DSB-ADMIN-02`（单租户假设）与 `OD-DSB-ADMIN-03`（低置信度规则基线），减少文档待确认项；
2. 同步审阅 `OD-DSB-ADMIN-01`（认证/权限/审计），其认证选项需参考 `EC-OPS-04`，但角色与审计字段可先由 Owner 定原则；
3. 决定是否授权外发相关 `EC-*`（至少 `EC-DSB-01`/`02`/`05`/`06`/`07`/`12`、`EC-OPS-03`/`04`）以推进阶段 B；
4. `OD-DSB-ADMIN-04` 可在阶段 B 前确定责任人、阶段 F 前定稿。

---

## 8. 状态声明

- 本文件所列 `OD-DSB-ADMIN-01`～`04` 均为**待 Owner 决策**，未签署；`OD-WPA-05`～`15` 为 WP-A 既有待签项；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`，未外发。
- 状态口径见 `STATUS_RECORD.md`：`WO-DSB-ADMIN-01` v1.1（固定提交 `8959473`）为审批对象，Owner 已批准**规划执行**；D01～D12 为规划交付物，尚未 `OWNER_ACCEPTED`；实施授权与真实环境授权均为 `NOT_GRANTED`。
- 本工单仅完成规划交付；**不构成** `OWNER_ACCEPTED`、实施授权、真实环境授权、外发授权或推送授权。
- 规划交付物推送需 Owner 另行明确“push 送审”指令。
