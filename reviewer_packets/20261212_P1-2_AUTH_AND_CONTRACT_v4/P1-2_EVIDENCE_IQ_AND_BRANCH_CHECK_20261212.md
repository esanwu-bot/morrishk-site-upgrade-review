# P1-2 认证方案证据补查：IQ-10/11/12/21 与分支裁定检索（只读）

| 字段 | 内容 |
|---|---|
| 日期 | 2026-12-12 |
| 整理方 | Local Handler（AWS Quick） |
| 性质 | **只读证据核查**。本次没有修改任何登记表、裁定或治理文件，没有改变任何状态，也没有产生任何授权 |
| 服务对象 | `P1-2_AUTH_DESIGN_product_read_20261212.md` v1.2 的 Q2、Q3、Q5、Q7 |

## 一、检索范围（核查边界）
1. **仓库**：`E:\workspace\独立站\morrishk-site-upgrade-review` 工作区，当前检出分支为 `review/20261127-f04-b5-v0-6`（`c3b6935`）。只检索了这个分支工作区中的 `*.md` 文件。
2. **git 历史**：
   - 检索了 `.git/logs/HEAD`（HEAD reflog）里的提交说明，关键词为 `IQ-10/11/12/21`、oauth、401、token、credential、authenticat。
   - 检索了 `.git/logs/refs/` 下所有本地分支 reflog 里的提交说明，关键词为 `IQ-xx`、oauth、401/403、token ttl、credential。
3. **相邻仓库**：`E:\workspace\独立站\morrishk-site\docs\phase2\10_OWNER_DECISION_REGISTER.md`，检索关键词 IQ-xx、OAuth、401、Token。
4. **没有覆盖的范围**：
   - 其他分支上**文件的内容**，只看了提交说明；
   - 7 个 worktree 的工作区，它们位于 `E:\workspace\.scratch\...`，不在允许访问的文件夹内；
   - 远端上没有 fetch 到本地的提交；
   - 29_ 登记表（`OWNER_DECISION_REGISTER.md`）所在的治理工作树 `docs/sessionb-owner-decision-register`（`.scratch/morrishk-owner-decision`）。

   因此，凡是写"未检索到"的地方，都**只表示在上述范围内没有检索到，不能当作"不存在"**。

**关于"29_ 登记表"：** 在可访问的范围内，**没有找到** `OWNER_DECISION_REGISTER.md`（29_）。它在治理工作树里，路径是 `E:\workspace\.scratch\morrishk-owner-decision`，不在允许访问的文件夹内。另外，按我检索到的材料，IQ 项**本来就不登记在 29_ 表中**。29_ 表登记的是 D-01 到 D-49；IQ 项的权威登记是 `14_phase0_authority_adjudication/DECISION_REGISTER.md`（见 `27_/IQ_SIGNOFF_REGISTER.md` 第 8 行，以及它所写的"权威登记"）。所以本次以 14_ 登记为准。

## 二、IQ 证据清单

| IQ | 问题 | 来源（文件:行） | 记录状态 | 是否有正式书面裁定 |
|---|---|---|---|---|
| IQ-10 | API 域名与环境拓扑 | `12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:45`；`14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md:28` | 12_：`OPEN`；14_ 矩阵：`PARTIALLY_CONFIRMED`（"G0 域名存在，非生产"），`BLOCKER_PHASE4`，依赖 IQ-22 | **未检索到**。"PARTIALLY_CONFIRMED" 是矩阵的事实调查口径，不是 Owner 裁定 |
| IQ-11 | OAuth 客户端注册与密钥轮换责任人 | `12_/INTEGRATION_OPEN_QUESTIONS.md:46`；`14_/PHASE0_OPEN_QUESTIONS_MATRIX.md:29` | 12_：`OPEN`；14_ 矩阵：`NOT_FOUND`（"无 OAuth"），"需组织决策"，`BLOCKER_PHASE4`，关联 IQ-21 | **未检索到** |
| IQ-12 | Token TTL 与限流配额 | `12_/INTEGRATION_OPEN_QUESTIONS.md:47`；`14_/PHASE0_OPEN_QUESTIONS_MATRIX.md:30`；`26_/BLOCKER_AND_DEPENDENCY_REGISTER.md:49`（"TTL 数值断言挂 IQ-12"） | 12_：`OPEN`；14_ 矩阵：`PROPOSED`（"数值为设计建议"），`BLOCKER_PHASE1`，依赖 IQ-10 | **未检索到** |
| IQ-21 | 是否允许非生产凭证 | `14_/DECISION_REGISTER.md:37`（裁定行为空）、`:40`、`:117`、`:131`、`:168`；`27_/DECISION_REGISTER.md:25`；`27_/IQ_SIGNOFF_REGISTER.md` §2（裁定栏为空） | **OPEN**。14_ 第 168 行把它列为"未裁定 Phase 0 问题"之一，27_ 签署登记的裁定栏为"决定：____ 日期：____" [@2b47c6] | **没有**。已检索到明确的"空"记录 |

**补充说明：**
- `27_/IQ_SIGNOFF_REGISTER.md` §3 规定："只有**书面**裁定进入 `DECISION_REGISTER.md` §2 对应行后才生效；口头/聊天'可以'不算"[@2b47c6]。这条要求适用于 IQ 项。
- IQ-10、IQ-11、IQ-12 在 12_ 和 14_ 两份材料里的状态写法不一样（OPEN 与 PARTIALLY_CONFIRMED / NOT_FOUND / PROPOSED）。两者是不同时间、不同口径的记录，**都不构成 Owner 裁定**。本次没有调和这两种口径。
- IQ-21 的决策责任方写的是"客户业务负责人 + 安全"（`14_:37`、`27_:25`），**不是本项目的 Owner 单方**。这一点会影响 Q3 和 Q9 的决策路径，请 Owner 留意。

## 三、分支裁定检索结果

| 检索项 | 结果 |
|---|---|
| HEAD reflog 中涉及认证的提交说明 | 命中 3 条，都**不是认证裁定**：<br>① `901790d` docs(owner-decision) D-24~D-49 scope framework，原文写的是"defer full Tenant/ACL/OAuth governance"；<br>② `8539f81` PRODUCT_READ_API_IMPLEMENTATION = AUTHORIZED，原文写的是"credentials … remain excluded"；<br>③ 两条 Design System "Token" 提交，指的是设计令牌，和认证无关 |
| 各本地分支 reflog 中涉及 IQ-10/11/12/21、OAuth、401/403、Token TTL、credential 的提交说明 | **未检索到** |
| `morrishk-site/docs/phase2/10_OWNER_DECISION_REGISTER.md` | **未检索到** IQ-xx、OAuth、401、Token |
| 401 / 403 认证错误处理的 Owner 裁定 | **未检索到**。在检索范围内，现有裁定只有 D-28（无权限、资源不存在、越权一律返回 403） |

## 四、对 P1-2 v1.2 的影响

| 问题 | 影响 |
|---|---|
| Q2（TTL、撤销） | IQ-12 只有 PROPOSED 或 OPEN，**没有 TTL 裁定**。历史方案里的 900s 仍然只是候选值。Q2 需要 Owner 新作决定，或者另行决定由谁作决定 |
| Q3（AS 由谁实现、部署在哪里） | IQ-10 没有生产拓扑的裁定，IQ-11 是 `NOT_FOUND`（"无 OAuth"）并且"需组织决策"。**AS 的实现主体和部署位置都没有任何既有依据**，Q3 需要从头决定 |
| Q5（存储授权路径） | IQ 项不涉及存储授权，结论不变：当前仍然只有阶段 A |
| Q7 | 已完成本次限定范围的核查。没有发现能让 Q2、Q3、Q5 免于 Owner 决策的既有裁定 |
| Q9（凭证管理） | IQ-11（轮换责任人）没有裁定；IQ-21（是否允许非生产凭证）为 OPEN，且决策方包括客户业务负责人和安全方 |
| Q1（401/403） | 没有检索到 D-28 以外的认证错误码裁定，第五节的选项比较保持不变 |

**v1.2 第二节对 IQ 的描述**（"IQ-21 OPEN；IQ-11 OPEN；IQ-12 PROPOSED"，以及"当前状态未核实"）：核查结果**与这些描述一致**，所以 v1.2 不需要改文字。可以在 §11 补一句"已完成限定范围核查，见本文件"。按 Owner 的要求，这次没有改 v1.2。

## 五、仍未覆盖的范围（证据边界）
- 29_ 登记表所在的治理工作树，以及另外 6 个 worktree，都在 `E:\workspace\.scratch\` 下，**不在允许访问的范围内**，本次没有读取。如果需要，可以：
  - 把 `E:\workspace\.scratch\morrishk-owner-decision` 加入允许访问的文件夹；或者
  - 请 WB 在该工作树里执行 `git grep -n -E "IQ-(10|11|12|21)|401|OAuth|TTL" -- '*.md'`，然后把输出贴回来（只读操作）。
- 其他分支上的文件内容，以及没有 fetch 的远端提交，都没有检索。

---

## 六、补查：29_ 治理工作树（2026-12-12 10:48，Owner 已将 `E:\workspace\.scratch\morrishk-owner-decision` 加入允许访问的文件夹）

**检索范围**：该工作树中的全部 `*.md` 文件，检索模式为 `IQ-(10|11|12|21)|401|OAuth|Token TTL|client_secret|WWW-Authenticate`，共命中 703 行。29_ 登记表的位置是 `29_sessionb_owner_decision_register/OWNER_DECISION_REGISTER.md`。

| 检查项 | 结果 |
|---|---|
| 29_ 登记表里的 IQ-10/11/12/21 | **没有命中**。登记表只登记 D-xx 项，和第一节的判断一致 |
| 29_ 登记表里与 OAuth 有关的项 | D-30、D-31、D-32、D-40、D-45（第 60–75 行及其详情段）都是 `PROPOSED_NOT_APPROVED / PENDING_OWNER`，与 v1.2 第三节"OPEN（延期）"的记录一致。`OWNER_DECISION_REVIEW_PACK.md` 第 85–102 行是这些项的选项说明，**不是裁定** |
| 401 / 403 / WWW-Authenticate 的认证裁定 | **没有检索到** |
| IQ-11 / IQ-12 / IQ-21 | `WP-D_GAP_INVENTORY_20261127.md:171` 写的是"IQ-11/12/21、B8、P1-2、P1-7 未裁"；`SESSION_B_CONTEXT_RECOVERY_REPORT.md:271` 写的是 IQ-21 "当前四行全空"；`16_contract_freeze_readiness/FREEZE_READINESS_REVIEW.md:161` 写的是 IQ-21 为 `OPEN` |
| IQ-12 | `16_/FREEZE_READINESS_REVIEW.md:227` 写的是 `expires_in` 被固化为 `const 900`，IQ-12 为 `PROPOSED`，要等裁定后修改 |

**需要注意的口径差异（不构成裁定）**：`15_phase1_mock_ui/ACCEPTANCE_PACKAGE.md:298` 把 IQ-21 标为 **`CONFIRMED`**。但同一份材料第 301 行把 IQ-21 列为"决策材料见……"的 Phase 0 四项之一，权威登记 `14_/DECISION_REGISTER.md:37/168`、`27_/IQ_SIGNOFF_REGISTER.md` §2、`16_/FREEZE_READINESS_REVIEW.md:161` 也都写的是 OPEN 或空。按照登记规则，"只有书面裁定进入 DECISION_REGISTER §2 对应行才生效"，**IQ-21 应以权威登记为准，即 OPEN**。15_ 里的 `CONFIRMED` 应该是指 Phase 0 事实调查口径下"问题已确认存在"，不是裁定。本次不调和这个差异，仅作记录。

**补查结论**：治理工作树中**没有**新的 IQ 裁定，也**没有**认证错误码裁定。第二节到第四节的结论**不变**。

**仍未覆盖的范围**：另外 6 个 worktree（commercial-signoff、p0-2-closeout、sessionb-review、wt-r43、wt-session-a、p0-2-a5-evidence）的工作区、其他分支上的文件内容，以及没有 fetch 的远端提交。
