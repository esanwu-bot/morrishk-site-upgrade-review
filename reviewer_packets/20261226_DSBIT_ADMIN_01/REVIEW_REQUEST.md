# Reviewer 复核请求（WO-DSB-ADMIN-01 规划交付物 D01～D12 · 修订 R1 送审）

| 项 | 值 |
|---|---|
| 请求对象 | 独立 Reviewer |
| 请求性质 | **修订后复核**：针对固定提交 `1d1fea8` 的 `RETURN_FOR_REVISION` 结论，确认三项修订（权限矩阵统一、分类维度彻底退出首期数据模型、状态记录闭合）及连带一致性是否完成；不推翻 D01～D12 规划方向 |
| 审查目标 | 包含本文件的提交 `HEAD`（由 `git rev-parse HEAD` 确定；其父提交为 `1d1fea8b6cdb244ca2dcf94dcf0b60eb46a7b00d`） |
| 审核分支 | `review/20261226-dsbit-admin-planning-01`（基于 `2c59ddb` 新建；不改写 `1d1fea8`、`8959473`、`2c59ddb`、`1630379`、`6602de0`） |
| 审核仓库 | `esanwu-bot/morrishk-site-upgrade-review` |
| 目录 | `reviewer_packets/20261226_DSBIT_ADMIN_01/` |
| 请求日期 | 2026-12-26 |
| 复核范围 | `1d1fea8` 三项退回意见的逐项修订；D02/D06/D03/D09 权限一致性；D08/D02/D09/D12 分类边界；`STATUS_RECORD.md` 与原工单 §10 历史状态字段的关系；`SHA256SUMS.txt` 重算与零 CR；WP-A packet 隔离 |
| 明确不请求事项 | 不请求实施授权、不请求编码/建库/DDL/迁移、不请求连接真实数据库/Keycloak/OAuth Client/Business API、不请求读取旧站 MySQL、不请求部署或修改 Morrishk 应用仓库、不请求外发 21 份 `EC-*`、不请求签署 `OD-WPA-05`～`15` 或 `OD-DSB-ADMIN-01`～`04`、不请求改写原工单 v1.1 文件 |

---

## 1. 背景与授权链

1. `WO-DSB-ADMIN-01` v1.1 修订稿固定于 `8959473ae7456793964ed80a2d1b427871005b02`；Reviewer 复核结论 `PASS_WITH_DISCLOSURE`；Owner 于 2026-12-26 批准直接以 `8959473` 为批准对象，按工单 v1.1 执行 D01～D12 规划交付物编写，并要求带入两处措辞与 D-15 来源验证状态。
2. 执行方完成 D01～D12 并提交固定提交 `1d1fea8b6cdb244ca2dcf94dcf0b60eb46a7b00d`（父 `8959473`），按 Owner 明确“push 送审”指令推送至审核分支。
3. Reviewer 对 `1d1fea8` 复核结论为 **`RETURN_FOR_REVISION`**，提出三项修订意见（两项 P1 阻断、一项 P2 状态记录）及最小修订范围；未推翻 D01～D12 规划方向。
4. 本提交为 **修订 R1**：仅处理上述退回意见及连带一致性，不改变规划方向，不新增实施/环境/外发/推送授权。

---

## 2. 对 `1d1fea8` 退回意见的修订对照

| 序号 | 退回意见 | 修订落点 | 修订内容 |
|---|---|---|---|
| 1 | **D02 与 D06 权限矩阵不一致（P1 阻断）**；M05 异常队列查看/重试/人工处理边界需明确；交叉检查 D03、D09；确保 R1 不自动获得发布/撤回权限 | D06 §2、D02 §2～§4、D03 §5、D09 §4～§5 | ① **D06 为唯一权威**：新增 M05 行 `异常队列查看`（R1～R5 均 R）、`失败重试（衔接任务/系统失败）`（仅 R4 A）、`人工处理并记录结果/原因`（仅 R4 A），并注明 D02 §4 为本表摘要、以 D06 为准、R1 不因管理员身份自动获得发布/暂停/撤回/恢复发布；② **D02 §4 重新生成**并与 D06 逐项一致：M01 全员只读；M02 R1 只读+归档(D)、R2 C/U+归档(受限)；M03 R1 只读、R2 提交/修改+发起冲突裁决、R3 确认/驳回+冲突裁决、R4 无权限；M04 R1 只读、R2 C/U、R4 撤回联动；M05 全员只读查看、重试/人工处理仅 R4；M06 R1 只读、R4 发布/暂停/撤回/恢复发布、R2 恢复发起、R3 恢复审核；M07 R1 受控只读；M08/M09/M10 仅 R1；新增 M05 异常处理权限边界小表；③ **D02 §2 导航表**改为“可见角色与写操作边界（权威见 D06）”；§3 页面清单增加权限约束注记；④ **D03 §5** 创建/编辑草稿、提交身份确认、提交审核改为仅 R2，归档 R1/R2（R2 受限），并注明与 D06 对齐、R1 无业务写权限（归档除外）；⑤ **D09** 各页面权限按 D06 标注：产品列表/创建/编辑仅 R2 写（R1 只读+归档），身份管理 R1/R2/R3/R5 可见、R4 无权限，文档 R2 写、R4 撤回联动，异常队列查看全员只读、重试/人工处理仅 R4，发布/暂停/撤回仅 R4、恢复为 R2 发起/R3 审核/R4 发布；§5 状态—操作表补充角色并注明 R1 任何阶段不出现发布/撤回按钮 |
| 2 | **D08 分类字段占位与 `OD-WPA-04` 冲突（P1 阻断）**；删除 `classification_placeholder`；删除首期分类透传描述；未来恢复仅放 D12；复查 D02/D08/D09 残留分类入口 | D08 §1、§5.1、§8、§10；D02 §3、§5；D09 §1、§4.2、§4.7；D12 §6.5 | ① **D08 §5.1 删除原分类占位字段**；§8 重写为“分类维度彻底退出首期数据模型”：不建分类树/映射/筛选所需表、字段或索引；不设分类字段或分类占位字段；**不承接、不存储、不透传、不展示、不映射**上游分类字段；§1 第 5 条与 §10 红线同步；② **D02 §5 第 5 条**删除“保留字段占位说明”，改为首期不保留分类字段/占位字段，未来恢复仅登记 D12；§3 注明页面清单不含分类维护/筛选/展示入口；③ **D09** §1 增加“首期页面不提供分类维护、分类筛选、分类展示或分类映射入口”；`PG-ADMIN-402` 将“分类展示”改为“分组展示”避免歧义；④ **D12 新增 §6.5**“分类维度未来恢复（后续范围，不进入首期模型）”，关联 `OD-WPA-04`/`CQ-17`/`EC-DSB-13`/`EC-PM-01`；⑤ D01/D07 既有 `OD-WPA-04` 边界表述保持一致（D07 §6 分类行明确“首版下线（不维护映射）…不调用、不展示”） |
| 3 | **工单状态与规划执行状态记录不一致（P2）**：原工单 §10 仍 `PROPOSED_PENDING_OWNER_APPROVAL`/`NOT_STARTED`，但 REVIEW_REQUEST/D01～D12/D11 称已批准/已满足；不改写原工单，补明确状态记录或说明 | 新增 `STATUS_RECORD.md`；`REVIEW_REQUEST.md` §1/§4；D01～D12 文档头；D10 §5；D11 §1/阶段 A；D12 §8 | ① 新增 **`STATUS_RECORD.md`**：说明 `8959473` 为审批对象、原工单 §10 状态字段为审批前历史记录且不改写；列明当前状态：Owner 已批准**规划执行**、规划交付物**尚未 `OWNER_ACCEPTED`**、实施授权 `NOT_GRANTED`、真实环境授权 `NOT_GRANTED`、`EC-*` 未外发、阶段 B～F 未授权；② **D01～D12 文档头**统一改为“审批对象固定提交 `8959473`；Owner 2026-12-26 已批准规划执行；规划交付物尚未 `OWNER_ACCEPTED`”，文档状态标“修订 R1”；③ **D11 §1/阶段 A** 明确阶段 A 规划执行已获批准、规划交付验收尚未完成、阶段 B～F 未授权；阶段 A 交付物增加 `STATUS_RECORD.md`，出口标准增加 Owner 验收尚未完成；④ **D10 §5、D12 §8** 同步状态口径；⑤ 原工单 `WO-DSB-ADMIN-01_revised_v1.1.md` **未改写**（含 §10 历史字段） |
| 4 | 修订后重算 `SHA256SUMS.txt` 并重新校验哈希与零 CR | `SHA256SUMS.txt` | 重算为 **16 项**（新增 `STATUS_RECORD.md`；覆盖 `.gitattributes`、D01～D12、`STATUS_RECORD.md`、`REVIEW_REQUEST.md`、`WO-DSB-ADMIN-01_revised_v1.1.md`，不含自身）；归档解包与 `core.autocrlf=true` 克隆均校验 16/16 OK、零 CR |

---

## 3. 文件清单（`reviewer_packets/20261226_DSBIT_ADMIN_01/`，共 17 个文件）

| 编号/类型 | 文件 | 说明 |
|---|---|---|
| — | `WO-DSB-ADMIN-01_revised_v1.1.md` | 修订后的规划工单（审批对象 `8959473`，本次未改写） |
| D01 | `D01_DSB_ADMIN_REQUIREMENTS.md` | 总体需求与业务边界；FR/NFR；单租户假设；证据分层 |
| D02 | `D02_DSB_ADMIN_MODULE_MAP.md` | 模块、导航、页面清单；§4 权限摘要已与 D06 逐项对齐 |
| D03 | `D03_DSB_PRODUCT_LIFECYCLE.md` | 生命周期 `L1`～`L9`、转换矩阵、状态机、流程图 1、三套状态口径对照、§5 角色权限已对齐 D06 |
| D04 | `D04_DSB_PRODUCT_IDENTITY_WORKFLOW.md` | 身份依据分层、状态模型、流程图 2、冲突规则 |
| D05 | `D05_DSB_PRODUCT_DOCUMENT_MODEL.md` | 产品—文档—版本模型、文档状态、`/evidence` 硬边界 |
| D06 | `D06_DSB_ADMIN_ROLE_PERMISSION.md` | **权威权限矩阵**（含新增 M05 异常处理权限行）、登录授权方案、审计事件、D-15 来源验证状态 |
| D07 | `D07_DSB_BUSINESS_API_INTEGRATION.md` | 已签边界、可见性、十问、流程图 3、搜索映射（`OD-WPA-04`）、缓存 fail-closed |
| D08 | `D08_DSB_DATA_MODEL_PROPOSAL.md` | 数据模型建议；已删除分类占位字段，§8 分类彻底退出首期模型 |
| D09 | `D09_DSB_ADMIN_UI_PAGE_SPEC.md` | 页面规格与静态示意（规划演示）；页面权限已按 D06 标注 |
| D10 | `D10_DSB_ADMIN_ACCEPTANCE_CRITERIA.md` | `AC-PLAN-01`～`18`、后续开发/测试 `AC-ADM-*`、状态声明 |
| D11 | `D11_DSB_ADMIN_IMPLEMENTATION_PLAN.md` | 阶段 A～F、资源、WP-ADMIN-08 异常处理、风险、阶段 A 状态修正 |
| D12 | `D12_OPEN_DECISIONS_AND_DEPENDENCIES.md` | `OD-DSB-ADMIN-01`～`04`、WP-A 编号索引、D-29/低置信度/D-15 来源状态、§6.5 分类未来恢复 |
| 附件 | `STATUS_RECORD.md` | **新增**：审批对象、Owner 批准范围、当前状态与授权边界 |
| — | `REVIEW_REQUEST.md` | 本复核请求 |
| — | `.gitattributes` | `* -text`（防 CRLF 转换） |
| — | `SHA256SUMS.txt` | 除自身外全部 16 个文件的 SHA-256 清单 |

---

## 4. 建议复核命令

```bash
git fetch origin review/20261226-dsbit-admin-planning-01
git checkout <HEAD-SHA>
cd reviewer_packets/20261226_DSBIT_ADMIN_01
sha256sum -c SHA256SUMS.txt
python -c "import glob;print([f for f in glob.glob('*') if b'\r' in open(f,'rb').read()])"
grep -rn "classification_placeholder\|taxonomy_id\|category_id" D0*.md D1*.md || echo "NO_CLASSIFICATION_FIELDS"
grep -rn "M06 发布管理\|M05 异常队列查看\|失败重试（衔接任务/系统失败）\|人工处理并记录结果/原因" D02_DSB_ADMIN_MODULE_MAP.md D06_DSB_ADMIN_ROLE_PERMISSION.md
grep -rn "OWNER_ACCEPTED\|PROPOSED_PENDING_OWNER_APPROVAL\|NOT_GRANTED" STATUS_RECORD.md REVIEW_REQUEST.md
git diff --stat 2c59ddb..HEAD -- reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA
```

预期：16/16 哈希 OK；CR 列表为空；D01～D12 无分类字段标识残留；D02 §4 与 D06 权限逐项一致；`STATUS_RECORD.md` 明确“Owner 已批准规划执行 / 交付物尚未 `OWNER_ACCEPTED` / 实施与真实环境 `NOT_GRANTED`”，并说明原工单 §10 历史字段未改写；WP-A packet 无变更。

---

## 5. 披露与状态边界

1. 本提交为**规划交付物修订 R1**，不是 `OWNER_ACCEPTED`，不构成实施授权、真实环境授权、外发授权或推送授权；实施授权 `NOT_GRANTED`，真实环境授权 `NOT_GRANTED`。
2. 原工单 `WO-DSB-ADMIN-01_revised_v1.1.md` 未改写，其 §10 保留审批前历史状态字段（`PROPOSED_PENDING_OWNER_APPROVAL` / `NOT_STARTED` / `NOT_GRANTED`）；当前状态以 `STATUS_RECORD.md` 为准。
3. Git 提交未做 GPG/SSH 签名（仓库未强制）；审查目标提交 SHA 以分支实际引用为准（文件无法自包含自身提交 SHA）。
4. 候选 Business API v1 仍 `CANDIDATE_NOT_FROZEN`；v4 `product.read` 仅单文档 8 字段；`OD-WPA-05`～`15` 待签；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`；WP-A 实施准入 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`（本工单不改变）。
5. 新增 `OD-DSB-ADMIN-01`～`04` 为待 Owner 决策；单租户为规划假设（D-29 出处待确认）；低置信度 MPN 无既定定义，未启用自动规则；D-15 仅引用最小化/脱敏原则，管理后台审计字段为新增设计；D-15 来源内容本轮未由执行方外发或复制代码正文。
6. 本次复核不涉及编码、数据库、Keycloak/OAuth、Business API 连接、旧站 MySQL、部署、EC 外发或任何 OD 签署。
