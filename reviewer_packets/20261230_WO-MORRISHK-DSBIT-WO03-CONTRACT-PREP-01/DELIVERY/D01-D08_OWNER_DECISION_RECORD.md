# OWNER DECISION RECORD — D-01～D-08

| 字段 | 内容 |
|---|---|
| 记录日期 | 2026-12-30（Asia/Shanghai） |
| 关联工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| Owner 决策状态 | **`OWNER_DECIDED`**（2026-12-30，D-01～D-08） |
| 决策性质 | 业务合同/安全语义设计方向确认；**不是源码、数据库、OAuth/Keycloak 或 WO-03 实施授权** |
| WO-02 基线 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`；审核提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；Owner `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| 记录文件性质 | 本地正式决策记录；不改写已冻结审核包，不自动触发任何实施动作 |

## 1. Owner 确认内容（D-01～D-08）

| 决策 | Owner 状态 | Owner 确认内容 |
|---|---|---|
| **D-01** | `OWNER_DECIDED` | **Morrishk 与 Ds Bit 分层数据所有权，显式映射，不自动覆盖、不双向同步。** Morrishk 负责价格、库存、分类、店铺展示、可售状态、本地媒体等商业运营字段；Ds Bit 负责规范产品身份、品牌身份、PDF 文档、版本、解析运行及解析结果。共享/语义相近字段需明确映射，不自动覆盖；保留已接受的 Morrishk Admin Stage 2-C 产品管理成果。 |
| **D-02** | `OWNER_DECIDED` | **Ds Bit 生成不可变 opaque `product_business_key`，历史数据受控回填。** 方向采用 `prd_` 前缀加 26 位 Crockford Base32；该格式先作为设计选择，待 API 合同冻结时固定具体格式。不得使用 `PartNumber` 派生；不得暴露内部 `PRD-...`；不得与现有 v4 `uid/pbk1` 混用；历史产品通过独立、可审计的回填流程建立映射；key 不因 MPN 或品牌修正而变化。 |
| **D-03** | `OWNER_DECIDED` | **Ds Bit 内部受控只读投影（架构原则）。** 由 Ds Bit 控制数据投影和查询；只暴露明确批准的白名单字段；具备数据版本、刷新策略、一致性说明和审计；保留 `product_read` 现有 v4 隔离，不强行合并数据域；Morrishk 不直连 PostgreSQL、不复制数据库凭据。**Owner 仅决定“采用受控只读投影”架构原则；具体采用独立 Schema、物化投影还是服务层查询，留待后续实施设计比较，不在本次决策中指定技术实现。** |
| **D-04** | `OWNER_DECIDED` | **Ds Bit Admin 是唯一 ID 生成主体。** 新 Document ID 由 Ds Bit Admin 生成不可变 opaque ID；历史 Document ID 保留、不重新分配；Version ID 沿用 Admin 已有生成机制；`document_version` 只作为显示标签、不作为主键；Parser 内部 ID 不暴露为 Business API 资源 ID。 |
| **D-05** | `OWNER_DECIDED` | **Ds Bit Admin 独占 link/unlink。** 一个产品最多一个有效 `PRIMARY` 文档；可有多个 `SUPPORTING` 文档；同一文档可被多个产品引用，但每次关联都必须有审计记录；Morrishk 只读，不修改关联；unlink 不得丢失历史审计；未来如需历史查询，增加可查询的关联历史记录。 |
| **D-06** | `OWNER_DECIDED` | **分阶段实施。** `WO-03` 实施 API-01～04（产品列表/详情、产品关联文档、文档版本）；`WO-04` 再处理 API-05～06（Parser Run 摘要、六类 Artifact 元数据），并补充**历史 Run 列表接口**。`WO-03` 不实现解析历史查询；`WO-04` 同时明确按版本查询 Run 的分页、排序和状态过滤规则。首期不开放上传、解析触发、文件内容下载、Evidence 或正式参数接口。 |
| **D-07** | `OWNER_DECIDED` | **Scope 与 v4 语义保持。** 保留现有 v4 `product.read`，不扩大其含义。新增三个独立 Scope：`product.catalog.read`（产品列表/详情）、`product.document.read`（文档、文档版本、约定范围内的解析摘要）、`product.artifact.read`（六类产物元数据）。首期不授权 `evidence.read`、Artifact Content、Candidate/Review、Formal Parameter；Document Version 继承 Document 权限、不额外拆 Scope；所有 Scope 精确匹配，不允许通配授权。 |
| **D-08** | `OWNER_DECIDED` | **按环境和实际 BFF 调用用途隔离 OAuth Client。** 开发、测试、生产相互隔离；前台 BFF 和 Admin BFF 按实际权限需求使用不同 Client；浏览器 SPA 不持有 Ds Bit Client Secret；不共享其他系统的 Client；Secret 只保存在服务端密钥管理设施中，支持轮换；Token TTL 沿用现有短期策略，建议不超过 300 秒，实际值以安全评审和 Keycloak 配置为准；继续沿用 Q10d 的 RS256、Issuer、Audience、JWKS 缓存、未知 kid 冷却、3 秒验证超时及 fail-closed 等要求。**前台 Client 是前台服务端 BFF 的身份，不是给浏览器发放 Secret；若前台与后台实际使用相同服务端调用主体，可再评估是否需要拆分，不为了形式增加不必要 Client。** |

## 2. 本次决策包含的两项合同澄清

Owner 要求根据 D-01～D-08 一并修订 WO-02 的两项披露；修订内容作为合同冻结前澄清单独记录在 `WO02_CLARIFICATION_R01.md`，不修改已冻结审核包：

1. **Description 字段来源**：首期 API-01、API-02 不再返回含义不明的通用 `description`；仅返回 Ds Bit `product_label` 及规范身份字段。Morrishk 本地 `Description` 由本地权威管理，不与 Ds Bit 字段混合/自动覆盖；如未来确需返回 Ds Bit 描述，使用带来源含义的字段名（如 `dsbit_description`）并重新评审。
2. **QC warnings 原始/对外边界**：Ds Bit 原始 QC 文件原样保留、哈希可追溯、不修改；Business API 对外摘要只返回批准的 warning `code`、`warning_count` 及安全处理的展示信息（如 `display_message`），不返回路径、内部结构或诊断细节；`PASS_WITH_WARNINGS` 状态与 warning 数量不得改写。

## 3. 状态边界（决策后保持不变）

| 事项 | 当前状态 |
|---|---|
| D-01～D-08 | `OWNER_DECIDED` |
| D-09～D-16（未在本次确认的其余决策） | `OWNER_DECISION_REQUIRED`（其中 D-13、D-14 需在 WO-03 合同冻结前明确；D-09 在 WO-04 前；D-10/D-11 可在 WO-05 前；D-12 在 WO-06 前独立审议；D-15 在前台集成分支建立前；D-16 在真实 Provider/真实数据验收前） |
| Business API v1 合同冻结 | `NOT_GRANTED` |
| 数据库投影及迁移 | `NOT_GRANTED` |
| OAuth / Keycloak / Scope 配置变更 | `NOT_GRANTED` |
| `WO-03` | `PROPOSED_NOT_APPROVED` |
| `WO-04`～`WO-07` | `PROPOSED_NOT_APPROVED` |
| 集成编码、源码修改、生产写入、部署、远程 Push 源码 | `NOT_GRANTED` |
| 正式参数 | 当前保持 0；无模型/表/API；`Formal Parameter` 发布未授权 |
| 暂时不决定的事项 | `evidence.read` 是否开放；Candidate/Review 是否对外；Formal Parameter 模型与发布审批流程；Artifact Content 下载；PDF 上传与解析触发权限；生产真实数据启用 |

**明确声明**：本次 D-01～D-08 确认是业务合同/安全设计方向决策，不是 WO-03 或任何后续实施授权；WO-03 仍需独立工单批准、合同冻结与实施授权。

## 4. 后续动作（建议，不自动执行）

1. 依据本记录修订 WO-02 的 Description 来源冲突与 QC warnings 原始/脱敏边界；
2. 更新 WO-03 输入基线与 API-01～04 合同草案，补齐 `D-13`、`D-14` 等待决项后提交合同冻结评审；
3. 形成 WO-03 正式实施工单草案（保持 `PROPOSED_NOT_APPROVED`，不自动批准）；
4. 源码、数据库投影、OAuth/Keycloak 和新 Scope 配置修改仍须单独实施授权，不得提前执行。

## 5. 参考

- WO-02 审核包：`esanwu-bot/morrishk-site-upgrade-review` 分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`，提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`。
- 同目录 `OWNER_ACCEPTANCE_RECORD.md`（接受与披露记录）。
- WO-03 合同准备材料：`D01-D08` 决策落地后的 `WO02_CLARIFICATION_R01.md` 与 `WO03_INPUT_BASELINE_AND_API01-04_CONTRACT_DRAFT.md`（独立审核包中提供）。