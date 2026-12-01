# D-01 至 D-49 Owner Decision Review Pack

| 项 | 值 |
|---|---|
| 用途 | 供 Owner 按主题分批裁定；不是批准、不是契约冻结、不是实施授权 |
| 基线 | `051cafee6b294988b94775cdcc88c7d467e87a93`（父 `d9354a00074b0655b4e6738b9f8b79f70d4bddab`） |
| 状态 | 全部 49 项 `PROPOSED_NOT_APPROVED`；Owner Decision：25 项 `OWNER_DECIDED`（D-01/D-02/D-03/D-04/D-05/D-06/D-07/D-08/D-09/D-10/D-11/D-13/D-14/D-15/D-16/D-17/D-18/D-19/D-20/D-21/D-22/D-23/D-28/D-29/D-41），24 项 `PENDING_OWNER` |
| 使用方式 | 先看总表，再按 A–F 组逐项裁定；Owner Decision 写入 08/24 签署栏或正式裁定文件 |

> **不要用“建议接受”替代 Owner 决定。** Agent Recommendation 不是 Owner Decision；Reviewer 文档复核通过也不是。

## 1. 分批裁定总览

| 组 | 决策数 | 首期必需 | 延后/预留 | 本组关注点 |
|---|---:|---:|---:|---|
| A. 身份、Brand 与 Alias | 12 | 12 | 0 | Brand/MPN 自然键、别名作用域与冲突治理 |
| B. Global ID、注册表与兼容 | 7 | 7 | 0 | surrogate ID、唯一约束、旧 ID 兼容与历史键 |
| C. API、迁移与首期范围 | 5 | 5 | 0 | 16 操作/75 矩阵、路径参数、迁移与回滚 |
| D. 治理、审批与审计 | 8 | 8 | 0 | 执行/批准分离、客户断言、全局裁决与唯一写入入口 |
| E. Tenant/Site/OAuth 与访问控制 | 11 | 11 | 0 | 租户/站点/客户端绑定、ACL、证据可见性与 Token 上下文 |
| F. 明确延后 / 架构预留 | 6 | 0 | 6 | 确认延后边界，避免首期过度设计 |

## 2. 分组裁定材料

### A. 身份、Brand 与 Alias

| ID | 原始决策 / Owner 需决定 | Agent 推荐 | 风险 / 待确认 | 契约与门槛 | 证据缺口 |
|---|---|---|---|---|---|
| D-01 | Brand 权威来源与注册表；请选择：A 自由文本；B 注册表+别名+证据；C 直接用 PDF metadata | B | 需要治理与人工维护 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-02 | Brand 规范化/别名/合并/更名；请选择：A 简单大写去空格；B 注册表别名+更名映射；C 全人工 | B | 别名冲突/治理成本 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-03 | MPN 归一化规则；请选择：A 单一全局规则；B 通用+按 Brand/厂商 profile+版本；C 全人工 | B | profile 维护；规则版本迁移 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-04 | 变体/封装/版本是否进入身份键；请选择：A 仅 MPN+Brand；B +variant_key；C 全部独立产品 | B（variant_state 三态） | 变体定义不清导致边界争议 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-12 | 未知/缺失 Brand；请选择：A 拒绝；B PENDING_BRAND；C 归入 UNKNOWN 产品 | B | 待确认队列积压 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-13 | Brand 别名冲突；请选择：A 后写覆盖；B 冲突挂起+人工裁决；C 取最高频 | B | 裁决时效 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-14 | 身份数据来源优先级；请选择：A 解析优先；B 客户主数据优先+解析证据；C 人工优先 | B | 源冲突 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-16 | Brand Alias 作用域；请选择：A 仅 GLOBAL；B 仅 TENANT；C GLOBAL+TENANT | C | 租户别名泄露/覆盖全局 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-17 | Brand Alias 冲突/历史名；请选择：A 后写覆盖；B 冲突挂起+人工+有效期；C 取最高频 | B | 旧名断链/错并 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-18 | Brand/MPN Alias 是否共用注册表；请选择：A 共用；B 独立注册表 | B | 命名冲突/维护复杂 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-19 | MPN Profile 治理；请选择：A 单全局规则；B 通用+按 Brand/厂商 Profile+版本；C 全人工 | B | Profile 维护/版本升级 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-20 | 低置信度 MPN 能否正式确认；请选择：A 允许 CONFIRMED；B 拒绝；C PENDING+人工 | C | 待确认积压 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |

### B. Global ID、注册表与兼容

| ID | 原始决策 / Owner 需决定 | Agent 推荐 | 风险 / 待确认 | 契约与门槛 | 证据缺口 |
|---|---|---|---|---|---|
| D-05 | 全局 ID 方案；请选择：A 自然键直接作主键；B 内容哈希；C 注册表 surrogate+自然键；D 旧自增 ID | C | 需要注册表/迁移 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-06 | 合并/拆分/冲突裁决；请选择：A 自动合并；B 人工裁决+谱系+审计；C 不合并 | B | 裁决人力/时效 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-07 | 旧 `product_id=prod-doc` 兼容；请选择：A 破坏性替换；B 保留旧 ID+新增 product_uid+映射；C 仅视图层 | B | 双读/迁移复杂度 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-21 | 正式唯一约束适用状态；请选择：A 所有状态共享；B 仅 CONFIRMED+ACTIVE | B | 部分唯一索引/分表复杂度 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-22 | PENDING_* 键隔离；请选择：A 主表占键；B 独立待确认队列 | B | 队列/迁移复杂度 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-23 | 合并/拆分/normalizer 历史键；请选择：A 删除旧键；B 复用旧键；C alias+谱系保留 | C | 存储/查询复杂 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-44 | Brand Alias / MPN Alias 唯一约束与有效期；请选择：A 单一 `unique(alias_norm, scope, tenant_id)`；B 当前映射部分唯一 + 历史保留 + 任意区间不重叠 + 空键 advisory lock | B | 时间语义/并发冲突导致歧义映射 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |

### C. API、迁移与首期范围

| ID | 原始决策 / Owner 需决定 | Agent 推荐 | 风险 / 待确认 | 契约与门槛 | 证据缺口 |
|---|---|---|---|---|---|
| D-08 | API 暴露 `pbk1_`/`product_uid`；请选择：A 仅 pbk1；B 仅 uid；C 双字段（uid 主、pbk 兼容） | C | DTO/路径变更；不兼容风险 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-09 | 16 操作/75 矩阵修订范围；请选择：A 不改路径；B 改路径参数；C 新增身份管理操作 | B/C 组合，待契约评审 | 契约线形变更/版本化 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-10 | 迁移/幂等/并发/回滚；请选择：A 一次性迁移；B 分阶段+双读+回滚开关；C 不迁移 | B | 迁移窗口/一致性 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-11 | 多文档/多版本关系；请选择：A 一产品一文档；B 产品多文档+版本关系；C 每版本独立产品 | B | 版本语义/排序 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-29 | 单租户假设；请选择：A 明确单租户；B 直接多租户；C 首期单 Tenant+Site/Client 预留 | C（Morrishk-first） | 未来扩展返工 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |

### D. 治理、审批与审计

| ID | 原始决策 / Owner 需决定 | Agent 推荐 | 风险 / 待确认 | 契约与门槛 | 证据缺口 |
|---|---|---|---|---|---|
| D-15 | 审计与审批角色；请选择：A 执行者自审；B 执行/批准分离+审计；C 无审批 | B | 流程成本 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-27 | 客户确认与全局治理；请选择：A 单客户可改全局；B 客户确认仅本租户+全局独立治理；C 全局投票 | B | 治理流程成本 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-41 | Tenant Assertion 模型与首期 Morrishk 可提交范围；请选择：A 客户确认即写全局；B 客户断言仅本租户 + 四角色审批链；C 不允许客户提交 | B | 断言积压；与全局裁决状态混淆 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-42 | Global Identity Adjudication 角色、执行/批准分离与首期承担方；请选择：A 无独立裁决；B `identity.admin` 决策 + `identity.approver` 批准，principal 身份 + 两阶段事务；C 客户自审 | B | 角色缺位或身份伪造导致越权 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-43 | Global/Tenant/Site 三类归属与全局审计归属；请选择：A 所有行强制 tenant_id；B 三类归属 + CHECK + 复合外键 + 审计三作用域；C 仅应用层校验 | B | 归属混乱导致跨租户或伪造租户 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-47 | 稳定主体标识与角色域互斥；请选择：A 用 client_id+subject；B 服务端 `principal_id` + `client_subject_binding` + `principal_role.role_domain` 互斥；C 每请求人工核对 | B | 换 Client 绕过角色互斥/伪造审批人 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-48 | 审批状态字段一致性与两阶段事务；请选择：A 仅应用层校验；B DB CHECK + Tenant 前置独立提交 + Global 最终事务重校验；C 单一大事务 | B | 未批准写全局/半成品身份 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-49 | Global Product 唯一写入入口；请选择：A 导入可直接建；B 仅 Global APPROVED 最终事务可建，其余路径只写 pending；C 全部人工 | B | 导入/后台/管理员绕过审批 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |

### E. Tenant/Site/OAuth 与访问控制

| ID | 原始决策 / Owner 需决定 | Agent 推荐 | 风险 / 待确认 | 契约与门槛 | 证据缺口 |
|---|---|---|---|---|---|
| D-24 | 全局产品跨租户共享；请选择：A 完全全局；B 每租户独立；C 全局 Canonical+Tenant Access | C | 跨租户泄露/治理 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-25 | Tenant/Organization/ACL 模型；请选择：A 仅 tenant；B tenant+organization 层级；C 仅 organization | A（Organization 延后） | 未来组织层级需回填/迁移 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-26 | 私有 PDF/解析/证据边界；请选择：A 全部共享；B 默认私有+显式共享；C 全部私有 | B | 客户授权/合规 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-28 | 404/403 存在性泄露策略；请选择：A 一律 404；B 一律 403；C 按可见性分级 | C（需安全评审） | 存在性泄露/可诊断性 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-30 | OAuth Scope 与 Tenant ACL 组合；请选择：A 仅 scope；B 仅 ACL；C scope AND tenant ACL AND site binding AND resource policy | C（四因子） | 多重校验复杂度/性能 | 实现前 Owner 决定 | Owner 决定 + 实现级证据 |
| D-31 | Tenant/Site/OAuth Client 首期边界；请选择：A 仅 tenant；B tenant+site+client 三实体；C 仅 client | B | 实体多导致过度设计；少建则未来返工 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-32 | Site-to-Tenant Binding 与 OAuth Client 绑定；请选择：A token 只绑 tenant；B token 绑 tenant+site+client 且 site 属于 tenant；C 由 client 隐式推导 | B | 绑定校验遗漏导致跨租户 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-33 | Tenant Product Access 模型与访问级别；请选择：A 布尔可见；B QUERYABLE/EXECUTABLE 分级；C 完全继承合同 | B | 级别语义不清导致授权争议 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-34 | Resource Access Policy 与 allow/deny 语义；请选择：A 仅 ACL；B ACL+资源可见性(public/shared/private)；C 全部公开 | B | 私有证据泄露或过度过滤 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-45 | OAuth Token 可信上下文与 Client/Site 状态变化处理；请选择：A 信任请求体 tenant/site；B 服务端派生 + 运行期复核 + 禁用即拒绝 | B | 校验遗漏导致越权/伪造 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |
| D-46 | 首期 Evidence visibility 范围；请选择：A PRIVATE/SHARED/PUBLIC 全启用；B 首期仅 PRIVATE，其余预留；C 全部公开 | B | 跨租户证据泄露 | 契约/75 矩阵评审 | Owner 决定 + 实现级证据 |

### F. 明确延后 / 架构预留

| ID | 原始决策 / Owner 需决定 | Agent 推荐 | 风险 / 待确认 | 契约与门槛 | 证据缺口 |
|---|---|---|---|---|---|
| D-35 | Organization Tree；请选择：A 不建（延后）；B 现在建；C tenant 内轻量 org | A | 未来多组织需求需回填/迁移 | 首期不实现（延后/预留） | Owner 对延后边界确认 |
| D-36 | 复杂权限继承（角色/策略树）；请选择：A 不做（延后）；B 现在建；C 扁平角色 | A | 未来策略引擎需重做 | 首期不实现（延后/预留） | Owner 对延后边界确认 |
| D-37 | 计费/订阅；请选择：A 不做（延后）；B 现在设计；C 外部系统 | A（外部系统另行评估） | 商业模型未定，过早耦合 | 首期不实现（延后/预留） | Owner 对延后边界确认 |
| D-38 | 跨租户协作/共享；请选择：A 首期禁止（延后）；B 现在设计；C 仅公开数据共享 | A | 高安全风险；授权/撤回复杂 | 首期不实现（延后/预留） | Owner 对延后边界确认 |
| D-39 | 多 Site 运营；请选择：A 只启用一个 site；B 现在多 site；C 预留多 site+单站点启用 | C | 预留字段误用导致越权 | 首期不实现（延后/预留） | Owner 对延后边界确认 |
| D-40 | 第三方 OAuth Client / 多客户端治理；请选择：A 只自有 client；B 开放注册；C 预留 client 注册/治理 | A（C 为预留方向） | 客户端治理缺失导致凭证滥用 | 首期不实现（延后/预留） | Owner 对延后边界确认 |

## 3. 裁定后动作

1. Owner 在 08/24 签署栏或独立裁定文件填写结论、理由、日期。
2. 执行 Agent 只按 Owner 裁定更新登记表状态；不得把 Agent 推荐写成 OWNER_DECIDED。
3. 任何契约/实施动作仍需单独 Gate；本 Pack 不改变 ARCHITECTURE_APPROVED / CONTRACT_FROZEN / P0_2_CLOSED / BUSINESS_API_IMPLEMENTATION_AUTHORIZED / PRODUCTION_READY。
