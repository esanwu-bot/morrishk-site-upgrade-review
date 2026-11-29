# Owner Decision Record — D-01 Brand 权威来源与注册表

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D01-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-01（§83-100 行）；裁定请求材料 `reviewer_packets/20261129_OWNER_DECISION_REQUEST_D01_D02_D03/OWNER_DECISION_REQUEST_D01_D02_D03_20261129.md`（commit `54e1c29`） |

---

## 1. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-01 |
| Original Decision Text | Brand 权威来源与注册表 |
| Decision Options | A 自由文本；B 注册表+别名+证据；C 直接用 PDF metadata |
| **Owner Decision** | **B — 注册表 + 别名 + 证据** |

### Owner Decision Rationale（原文转录）

> 裁定原则：
> 1. Brand 注册表作为权威来源。
> 2. PDF 文本及 PDF metadata 仅作为输入证据，不直接构成可信 Brand。
> 3. 别名映射必须有可追溯依据，不允许仅凭字符串相似度自动合并。
> 4. 未登记、证据不足或存在冲突的 Brand 保持未验证状态，不得据此确认 Product Identity。
> 5. 初期注册表覆盖率不足可以接受，不得为提高覆盖率而降低可信判定标准。

---

## 2. 对既有设计草案的约束落实

Owner 的五条裁定原则，对照 Phase 1 设计草案 1（`PHASE1_DESIGN_01_BUSINESS_KEY_GLOBAL_ID.md`）的 `ProductIdentity` 模型逐项映射：

| Owner 原则 | 对 `brand_trust_status`/`identity_status` 实现的约束 |
|---|---|
| 1. 注册表为权威来源 | `brand_trust_status=TRUSTED` 只能来自注册表登记结果判定，不能由其他来源直接赋值 |
| 2. PDF 文本/metadata 仅为证据，不构成可信 Brand | `brand_raw`（PDF 原始文本）、PDF metadata 均只能写入 `IdentityEvidence`/`brand_source` 证据字段，不得直接赋值给 `brand_trust_status=TRUSTED` 或 `brand_norm` 的最终确认状态 |
| 3. 别名映射须可追溯，禁止仅凭字符串相似度自动合并 | 后续 D-02（Brand 规范化/别名）裁定时，任何别名合并逻辑禁止设计为"相似度阈值自动合并"，必须要求显式的注册表登记依据 |
| 4. 未登记/证据不足/冲突 Brand 保持未验证，不得据此确认身份 | `identity_status` 不得在 `brand_trust_status != TRUSTED` 时进入 `RESOLVED`；此约束与草案 1 §3 约束 1 已有的设计方向一致，现在有了正式裁定依据 |
| 5. 覆盖率不足可接受，不得为覆盖率降低判定标准 | 实现时不得设计"宽松匹配"或"模糊接受"模式来提高 `TRUSTED` 命中率；覆盖不足的产品应保持 `brand_trust_status=MISSING`，不得降级处理 |

---

## 3. 效力边界

本裁定**仅解决 D-01 的业务方向**，明确排除以下事项：

1. 不代表 D-02（Brand 规范化/别名/合并/更名）已裁定——D-02 的别名映射具体规则仍为 `PENDING_OWNER`，待后续按裁定顺序处理；
2. 不代表 D-03（MPN 归一化规则）已裁定；
3. 不授权任何代码实施；
4. 不授权任何数据库表创建、迁移或数据写入；
5. 不改变 S2 有限实施授权现状（`NOT_ISSUED`）；
6. 不改变 B-1 执行授权现状（`NOT_GRANTED`）；
7. 不改变五道 Gate（`ARCHITECTURE_APPROVED`/`CONTRACT_FROZEN`/`P0_2_CLOSED`/`BUSINESS_API_IMPLEMENTATION_AUTHORIZED`/`PRODUCTION_READY`）现状，继续全部 `NO`；
8. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`，回填 29_ 登记表需要另行操作（见 §4）。

## 4. 不变事项清单

1. D-01 以外的其余 48 项 29_ 登记项（含 D-02、D-03）继续保持 `PENDING_OWNER`；
2. Phase 1 设计草案 1-5、Phase 0 盘点、既有 B5 冻结记录（commit `f469e1d`）均不受本裁定影响，不需要因本裁定重新修订；
3. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，与权威登记表的正式回填是两件事；
4. 裁定顺序维持 Owner 既定安排：D-01 已裁定，下一项为 D-02，不同时处理 D-02/D-03。

## 5. 后续建议（供参考，不构成裁定的一部分）

1. 若需将本裁定正式回填进 29_ `OWNER_DECISION_REGISTER.md`，建议在该表 D-01 行的 `Owner Decision`/`Owner Decision Rationale`/`Follow-up Action` 字段中登记，并生成正式 `DECISION_ID`；该操作由 Owner 决定是否、何时进行，执行方不自行修改权威登记表；
2. 下一步可推进 D-02（Brand 规范化/别名/合并/更名）的实质裁定；D-02 的三个选项已在裁定请求材料 §2.3 列出，且与本次 D-01 裁定方向（选 B，强调可追溯、禁止相似度自动合并）存在天然承接关系。
