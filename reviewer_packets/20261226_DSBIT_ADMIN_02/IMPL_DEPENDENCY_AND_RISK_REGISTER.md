# R06 依赖与风险登记（IMPL_DEPENDENCY_AND_RISK_REGISTER）

| 项 | 值 |
|---|---|
| 文档编号 | `R06` |
| 所属工单 | `WO-DSB-ADMIN-02` v1.0（固定提交 `be3763f3d7b43b93d6cc63f2b3c1aee66d20dbd1`；Reviewer `PASS_WITH_DISCLOSURE`；Owner 2026-12-26 批准执行，批准范围仅 `R01`～`R07` 文档编制） |
| 文档状态 | 依赖/风险登记（索引与说明）；**不修改 WP-A 权威登记册状态、不构成任何批准或授权** |
| 证据标注 | `【A 事实】` / `【B 决策】` / `【C 待确认】` / `【D 新待决策】` |
| 台账口径 | 引用 WP-A 既有 `OD-WPA-*`/`EC-*`/`CQ-*` 编号与 D11 `R-ADM-01`～`13`；**不另建平行台账**；本工单仅在 D11 风险系列上追加 `R-ADM-14`～`18`（实施准备阶段） |

---

## 1. 说明

1. 本文件是 `WO-DSB-ADMIN-02` §2 第 6 项（`R06`）的交付物：登记与实施准备相关的依赖与风险，供 Owner 决策与后续实施工单引用。
2. 权威来源：WP-A 的 `WPA_DECISION_AND_BLOCKER_REGISTER.md`、`WPA_EXTERNAL_CONFIRMATION_REGISTER.md`、`WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md`；本文件只做“与本实施准备相关项的索引与影响说明”，不复制、不修改其状态。
3. 状态快照截至规划基线 `2c59ddb` 与 `WO-DSB-ADMIN-02` 固定提交 `be3763f`：`OD-WPA-05`～`15` 共 11 项 `PROPOSED_PENDING_OWNER_SIGNATURE`；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`（0 份外部回复）；`OD-DSB-ADMIN-01`～`04` 待 Owner 决策。
4. 未签决策与未回复 `EC-*` 不得作为“已满足”；`R04` 中对应任务不得自行取默认值。

---

## 2. Owner 待决策（`OD-DSB-ADMIN-01`～`04`）

| 编号 | 事项（简） | 状态 | 决策权/外部输入 | 阻塞工作包 | 阻塞阶段 | 决策包落点 |
|---|---|---|---|---|---|---|
| `OD-DSB-ADMIN-01` | 管理员认证、角色权限、审计字段与保留期 | `【D】` 待 Owner 决策 | Owner；外部输入 `EC-OPS-03`/`EC-OPS-04` | `W1`、`W6`（强前置）；`W2`～`W5`/`W7`/`W8`（设计输入） | B（契约）、C、E | `R01` §3 |
| `OD-DSB-ADMIN-02` | 首期单租户假设与 D-29 出处 | `【D】` 待 Owner 决策 | Owner；无外部 EC | `W1`、`W8`（设计输入） | B（表述） | `R01` §4 |
| `OD-DSB-ADMIN-03` | 低置信度 MPN 规则与身份唯一性边界 | `【D】` 待 Owner 决策 | Owner；外部输入 `EC-DSB-05`/`06`、`OD-WPA-06`/`07` | `W3`（强前置）；`W8`（设计输入） | B、C | `R01` §5 |
| `OD-DSB-ADMIN-04` | 部署环境、技术栈与运行归属 | `【D】` 待 Owner 决策 | Owner；外部输入 `EC-DSB-04`、`EC-OPS-01`/`05` | `W8`（强前置）；`W6`（告警/值班） | B（责任人）、F（定稿） | `R01` §6 |

---

## 3. WP-A 既有待签 Owner 决策（`OD-WPA-05`～`15`）

> 状态均为 `PROPOSED_PENDING_OWNER_SIGNATURE`（截至 `2c59ddb`）；权威定义见 WP-A 决策登记册，本表仅列实施准备影响。

| 编号 | 事项（简） | 影响工作包 | 影响阶段 | 说明 |
|---|---|---|---|---|
| `OD-WPA-05` | 详情定位键与公开 URL 方案 | `W2`、`W3`、`W7` | B、C | `product_business_key` 编码/定位；D08 `product_identity` 字段 |
| `OD-WPA-06` | MPN 规范化规则统一 | `W3` | B、C | 归一展示、`normalizer_version`、复核队列 |
| `OD-WPA-07` | 多文档消歧与 `ProductLocator`/SYN-012 修订授权 | `W3`、`W4` | B、C | 文档关联/主文档选择（`PG-ADMIN-304`） |
| `OD-WPA-08` | 价格/库存权威来源与询价制策略 | `W2`、`W8` | B、C | 后台是否维护/展示价格库存字段；D08 不设已批准字段 |
| `OD-WPA-09` | 真实发布公开策略与最小 Scope 原则 | `W5`、`W7`、`W4` | B、C、D | 发布闸门、暂停/撤回可见性、最小 Scope |
| `OD-WPA-10` | 上游状态码到站点对外映射与防枚举 | `W5`、`W7` | B、D、E | 撤回后详情返回码（410/404） |
| `OD-WPA-11` | 依赖故障（含空体 500）与重试/熔断策略 | `W6`、`W7` | C、D、E | 后台异常重试参数与上游不可用提示 |
| `OD-WPA-12` | 产品撤回传播 SLA 目标与缓存失效模式 | `W5`、`W6`、`W7` | B、D、E | 暂停/撤回/恢复传播与缓存失效、对账 |
| `OD-WPA-13` | 本地 Keycloak 开发参数偏差处置 | `W1` | B、C | 若后台认证选 OIDC，开发环境参数边界 |
| `OD-WPA-14` | 凭证保管/轮换维护窗口与生产回滚禁 Mock | `W1`、`W6`、`W7` | B、E、F | 后台与 API Client 凭据管理边界 |
| `OD-WPA-15` | IQ 治理签署闭环与决策效力顺序 | `W7`、`W3` | B | 候选 v1 未冻结、IQ-01 待签的效力边界 |

> 已签 `OD-WPA-01`～`04`（Option A、Mode R、Option U2、方案 B 七项参数）作为已生效边界引用，不列为待办。

---

## 4. Ds Bit / 运维外部书面确认（21 份 `EC-*`，全部 `PREPARED_NOT_SENT`）

> 未外发、0 份外部回复；外发须 Owner 明确授权。本表仅列实施准备相关项。

| 编号 | 确认事项（简） | 影响工作包 | 影响阶段 | 状态 |
|---|---|---|---|---|
| `EC-DSB-01` | 接口范围、契约版本、参数、游标语义、`items` 字段、交付计划 | `W5`、`W7` | B、D | `PREPARED_NOT_SENT` |
| `EC-DSB-02` | 候选 v1 Phase 0 阻断项与冻结证明 | `W7` | B | `PREPARED_NOT_SENT` |
| `EC-DSB-03` | 三环境 Base URL、前缀与网关映射 | `W7`、`W8` | D、F | `PREPARED_NOT_SENT` |
| `EC-DSB-04` | RS 权威 commit/分支合并基线与反代部署方案 | `W8` | B、F | `PREPARED_NOT_SENT` |
| `EC-DSB-05` | 四键关系/编码、多文档唯一性与跨表冲突 | `W3`、`W4`、`W8` | B、C | `PREPARED_NOT_SENT` |
| `EC-DSB-06` | `MpnNormalizer` 正式规范、版本与测试向量 | `W3` | B、C | `PREPARED_NOT_SENT` |
| `EC-DSB-07` | 响应 Schema、身份状态模型、发布枚举收敛、可提供字段 | `W2`、`W3`、`W4`、`W5`、`W7` | B、C | `PREPARED_NOT_SENT` |
| `EC-DSB-08` | RS 最终防枚举状态码/挑战头与 `X-Request-Id` 规则 | `W5`、`W7` | D、E | `PREPARED_NOT_SENT` |
| `EC-DSB-09` | JWKS/DB/审计故障响应格式、`Retry-After` 与限流现状 | `W6`、`W7` | D、E | `PREPARED_NOT_SENT` |
| `EC-DSB-10` | RS 最终校验 Scope 全集与端点映射 | `W1`、`W7` | B、E | `PREPARED_NOT_SENT` |
| `EC-DSB-11` | Token Endpoint 直连 Keycloak OIDC 拓扑确认 | `W1` | B、C | `PREPARED_NOT_SENT` |
| `EC-DSB-12` | 产品撤回事件/增量同步机制与传播 SLA | `W5`、`W7` | B、D、E | `PREPARED_NOT_SENT` |
| `EC-DSB-13` | 分类技术治理与分类端点范围 | —（首期分类已下线，转后续跟踪） | — | `PREPARED_NOT_SENT` |
| `EC-DSB-14` | 具名 Ds Bit 接口/联调对接人与响应窗口 | 全部（阶段 B/D 资源） | B、D | `PREPARED_NOT_SENT` |
| `EC-OPS-01` | 入口反代与 Morrishk 出口网络放通 | `W8` | B、F | `PREPARED_NOT_SENT` |
| `EC-OPS-02` | 限流配额与 `Retry-After` 参数 | `W6`、`W7` | D、E | `PREPARED_NOT_SENT` |
| `EC-OPS-03` | 非生产 RS 审计日志位置、保留期与联合查询流程 | `W6`、`W2`、`W8` | B、E、F | `PREPARED_NOT_SENT` |
| `EC-OPS-04` | Keycloak 各环境 Realm/Client Scope 计划与 Secret 轮换 Runbook | `W1`、`W6`、`W7` | B、C、E | `PREPARED_NOT_SENT` |
| `EC-OPS-05` | IQ-10/IQ-22 完整书面确认（RQ-01～09、Q10c 前置） | `W1`、`W6`、`W8` | E、F | `PREPARED_NOT_SENT` |
| `EC-PM-01` | PM 分类与参数种子、IQ-04/IQ-05 业务裁定 | `W6`、`W8` | C | `PREPARED_NOT_SENT` |
| `EC-PM-02` | IQ-20 MPN 模糊查找业务裁定 | `W3`、`W7` | B | `PREPARED_NOT_SENT` |

---

## 5. WP-A 准入快照（引用，不修改）

| 项 | 状态（截至 `2c59ddb`） |
|---|---|
| P0 分母 | 15（`CQ-17` 按 `OD-WPA-04` 移出 P0，转 P1） |
| P0 满足数 | 1/15（仅 `CQ-21` 记 `MET_O_ONLY`） |
| 其余 P0（14 项） | `UNMET`（`PARTIAL` 计入未满足）：`CQ-01`～`CQ-11`、`CQ-13`、`CQ-15`、`CQ-18`、`CQ-20`；其中 `CQ-02` 条件已触发仍 `UNMET`；`CQ-01`/`CQ-13` 仅 `PARTIAL` |
| P1/P2 | `CQ-12`、`CQ-14`、`CQ-16`、`CQ-17`、`CQ-19`、`CQ-22` 未闭合（`OPEN`/转后续跟踪） |
| `product.read` | `NOT_READY`（v4 仅单文档 8 字段；候选 v1 未冻结） |
| WP-02 | `NOT_AUTHORIZED` |
| 实施准入 | `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL` |

> 本工单（实施准备）**不改变**上述准入结论；`R01`～`R07` 完成也不代表实施准入通过。

---

## 6. 依赖 → 工作包 → 阶段 索引（核对用）

| 依赖组 | 主要编号 | 影响工作包 | 影响阶段 |
|---|---|---|---|
| 认证/权限/审计 | `OD-DSB-ADMIN-01`、`EC-OPS-03`、`EC-OPS-04`、`EC-DSB-10`、`EC-DSB-11`、`OD-WPA-13`、`OD-WPA-14` | `W1`、`W6` | B、C、E、F |
| 单租户/范围 | `OD-DSB-ADMIN-02` | `W1`、`W8` | B |
| 身份/归一/唯一性 | `OD-DSB-ADMIN-03`、`OD-WPA-05`/`06`/`07`、`EC-DSB-05`/`06`、`EC-PM-02` | `W3`、`W4`、`W8` | B、C |
| 字段/状态枚举 | `EC-DSB-07`、`OD-WPA-09`、`OD-WPA-15` | `W2`、`W3`、`W4`、`W5`、`W7` | B、C |
| 发布/撤回/缓存 | `OD-WPA-09`/`10`/`12`、`EC-DSB-01`/`02`/`08`/`12`、`EC-OPS-02` | `W5`、`W6`、`W7` | B、D、E |
| 异常/重试/监控 | `OD-WPA-11`、`EC-DSB-09`、`EC-OPS-02`、`EC-OPS-03` | `W6`、`W7` | D、E、F |
| 部署/环境/存储/归属 | `OD-DSB-ADMIN-04`、`EC-DSB-03`/`04`、`EC-OPS-01`/`05`、`OD-WPA-01` | `W8`、`W6`、`W7` | B、F |
| 资源/对接人 | `EC-DSB-14` | 全部 | B、D |
| 参数/种子 | `EC-PM-01` | `W6`、`W8` | C |
| WP-A 准入 | `CQ-01`～`CQ-22`（P0/P1/P2） | 全部 | B 起 |

---

## 7. 风险清单

### 7.1 既有风险（引用 D11 §6 `R-ADM-01`～`13`，不改写）

| 编号 | 风险（简） | 关联 |
|---|---|---|
| `R-ADM-01` | 外部确认长期未发送（21 份 `EC-*` 全 `PREPARED_NOT_SENT`） | `EC-DSB-*`、`EC-OPS-*` |
| `R-ADM-02` | 候选 v1 未冻结却被当作实施契约 | `CQ-02`/`OD-WPA-15` |
| `R-ADM-03` | 三套状态口径未收敛 | `CQ-09`/`CQ-10` |
| `R-ADM-04` | 低置信度 MPN 规则缺失 | `OD-DSB-ADMIN-03` |
| `R-ADM-05` | 单租户假设依据不足（D-29 出处未找到） | D12 §6.1 |
| `R-ADM-06` | 管理后台认证/权限/审计未定 | `OD-DSB-ADMIN-01` |
| `R-ADM-07` | 撤回/缓存 SLA 未定 | `OD-WPA-12`/`CQ-15` |
| `R-ADM-08` | 后台审计字段超 D-15 现有范围 | D06 §4.3 |
| `R-ADM-09` | 部署环境/技术栈/运行归属未定 | `OD-DSB-ADMIN-04` |
| `R-ADM-10` | 重复提交/并发操作导致状态错乱 | D09、D11 §5 |
| `R-ADM-11` | 上游异常时误显示成功 | `OD-WPA-02`、D07 |
| `R-ADM-12` | 规划文件间字段/状态漂移 | D10 `AC-PLAN-14` |
| `R-ADM-13` | 文档来源/引用不可核验（D-15 远端主机为 codeup） | D12 §6.4 |

### 7.2 本工单新增：实施准备阶段风险（`R-ADM-14`～`18`）

| 编号 | 风险 | 影响 | 可能性 | 缓解建议 | 关联 |
|---|---|---|---|---|---|
| `R-ADM-14` | 实施准备材料（`R01`～`R07`）被误读为开发授权或阶段 B/C 批准 | 越界开发、审计与合规风险 | 中 | 全部交付物保留状态声明与效力边界；`R05` 明确“本文件不构成授权”；实施须 Owner 逐批次批准；推送/执行分离 | `R05` §1/§8；`G-06` |
| `R-ADM-15` | `OD` 决策权与外部确认混淆（如把 Ds Bit 确认当作批准，或把 Owner 决策当作需外部同意） | 决策程序混乱、越权或停滞 | 中 | `R01` §2 统一口径：四项 OD 决策权均为 Owner；`EC-*` 仅为输入；后续文档统一写法 | `R01` §2；`OD-DSB-ADMIN-03`；`EC-DSB-05`/`06` |
| `R-ADM-16` | 实施基础缺口（代码仓库、技术栈、环境、存储、团队等 10 项缺失 / 8 项待确认）导致任务书无法落地 | 阶段 B/C 返工或停滞 | 高 | 按 `R02` 问题清单 `FC-Q-01`～`15` 由 Owner/Ds Bit 补齐；补齐前任务书保持“待定”标注 | `R02` §2/§4；`FC-04`～`06`/`09`/`10`/`13`/`15`/`16`/`20` |
| `R-ADM-17` | 合成数据方案与测试替身不足，阶段 D/E 无法在不连真实系统的前提下验证 | 集成/撤回/异常语义无法验收 | 中 | 阶段 B 前确定合成数据生成与存放（`FC-15`）；测试替身须经批准并在报告中声明“未联通真实 API” | `FC-15`；`EC-DSB-01`/`02`；`R04` 通用测试维度 |
| `R-ADM-18` | 任务书/工作包与 D01～D12 追溯漂移（编号、角色、阶段、验收项不一致） | Reviewer 退回、实施与验收口径不一致 | 低 | `R03` §5/§6 与 `R04` §4 建立页面/验收全覆盖追溯；变更走修订记录并重算 SHA-256；提交 Reviewer 复核 | `R-ADM-12`；`R03` §6；`R04` §4 |

---

## 8. 状态声明

- 本文件仅登记依赖与风险，不修改任何 `OD-*`/`EC-*`/`CQ-*` 状态，不构成任何批准或授权。
- 当前状态：`OD-DSB-ADMIN-01`～`04` 待 Owner 决策；`OD-WPA-05`～`15` 待签；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`；候选 Business API v1 `CANDIDATE_NOT_FROZEN`；实施授权 `NOT_GRANTED`；真实环境授权 `NOT_GRANTED`；`EC-*` 外发 `NOT_GRANTED`；阶段 B～F 未授权；WP-A 准入 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`。
