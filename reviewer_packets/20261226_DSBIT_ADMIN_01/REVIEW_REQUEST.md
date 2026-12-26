# Reviewer 复核请求（WO-DSB-ADMIN-01 规划交付物 D01～D12 · 修订 R2 送审）

| 项 | 值 |
|---|---|
| 请求对象 | 独立 Reviewer |
| 请求性质 | **窄范围修订后复核**：针对固定提交 `a088e28` 的 `RETURN_FOR_REVISION` 结论，确认两项权限一致性问题（归档阶段/角色在 D03/D06/D09 的对应、D06 §1 对 R2 描述的“复核”歧义）及连带一致性是否完成；不推翻 D01～D12 规划方向 |
| 审查目标 | 包含本文件的提交 `HEAD`（由 `git rev-parse HEAD` 确定；其父提交为 `a088e28a4ce0eb9d60cbadb9d0c32f0e5c950d27`） |
| 审核分支 | `review/20261226-dsbit-admin-planning-01`（基于 `2c59ddb` 新建；不改写 `a088e28`、`1d1fea8`、`8959473`、`2c59ddb`、`1630379`、`6602de0`） |
| 审核仓库 | `esanwu-bot/morrishk-site-upgrade-review` |
| 目录 | `reviewer_packets/20261226_DSBIT_ADMIN_01/` |
| 请求日期 | 2026-12-26 |
| 复核范围 | `a088e28` 两项退回意见的逐项修订；D03 §2/§2.1/§5、D06 §1/§2、D02 §2/§4、D09 §5 的归档阶段与角色一致性；D06 §1 R2 描述；`SHA256SUMS.txt` 重算与零 CR；WP-A packet 隔离 |
| 明确不请求事项 | 不请求实施授权、不请求编码/建库/DDL/迁移、不请求连接真实数据库/Keycloak/OAuth Client/Business API、不请求读取旧站 MySQL、不请求部署或修改 Morrishk 应用仓库、不请求外发 21 份 `EC-*`、不请求签署 `OD-WPA-05`～`15` 或 `OD-DSB-ADMIN-01`～`04`、不请求改写原工单 v1.1 文件 |

---

## 1. 背景与修订链

1. `WO-DSB-ADMIN-01` v1.1 固定于 `8959473`（审批对象）；Owner 批准规划执行；D01～D12 首版固定于 `1d1fea8`。
2. Reviewer 对 `1d1fea8` 复核 `RETURN_FOR_REVISION`（权限矩阵不一致、分类占位字段、状态记录不一致）；执行方完成修订 R1 并提交 `a088e28a4ce0eb9d60cbadb9d0c32f0e5c950d27`（父 `1d1fea8`），按 Owner 指令推送送审。
3. Reviewer 对 `a088e28` 复核结论为 **`RETURN_FOR_REVISION`**：原三项退回意见已基本闭合（D02/D06 权限矩阵通过、分类维度退出首期通过、状态记录通过），但发现两处权限—生命周期—页面操作残余不一致：
   - **问题 A**：归档操作在 D03 §2 与 D09 §5 的生命周期页面矩阵未完整对应（`L2`/`L5`/`L7` 在 D03 列出归档但 D09 §5 未列；`L1`/`L8` 两处均有；D06 §2 M02 归档为 R1/R2 均有、R2 受限）；需明确归档是否受阶段限制及各阶段 R1/R2 权限。
   - **问题 B**：D06 §1 将 R2 描述为身份管理“提交/补充/复核”，与 D06 §2、D02、D03、D09 将身份确认/驳回分配给 R3 不一致，需消除“复核”歧义。
4. 本提交为 **修订 R2**：仅处理上述两项及连带一致性，不改变规划方向，不新增实施/环境/外发/推送授权。

---

## 2. 对 `a088e28` 退回意见的修订对照

| 序号 | 退回意见 | 修订落点 | 修订内容 |
|---|---|---|---|
| 1 | **问题 A：归档阶段/角色在 D03 §2 与 D09 §5 不一致，且需明确是否受阶段限制与 R1/R2 权限** | D03 §2、新增 §2.1、§5；D06 §2；D02 §2、§4；D09 §5 | ① **D03 §2 状态转换矩阵**角色明确化：`L1→L9` R2/R1；`L2→L9` 仅 R2；`L8→L9` R1/R2；`L7`/`L5→L9` 仅 R2；② **新增 D03 §2.1 归档策略**（与 D06 §2/D09 §5 对齐）：允许归档阶段 `L1`、`L2`、`L5`、`L7`、`L8`；不允许 `L3`、`L4`、`L6`（`L6` 须先暂停/撤回）；`R1` 仅 `L1`、`L8`；`R2` 仅 `L1`、`L2`、`L5`、`L7`、`L8`（即 D06 “受限”含义）；`R3`/`R4`/`R5` 无归档权限；归档为 D 操作非物理删除，须填原因并审计；③ **D03 §5** 归档行改为 R1 `✓（仅 L1、L8）`、R2 `✓（受限：仅 L1、L2、L5、L7、L8）`，注同步；④ **D06 §2** M02 归档行改为 `D（仅 L1、L8）` / `D（受限：仅 L1、L2、L5、L7、L8）`，新增归档边界说明；⑤ **D02 §2** 产品管理可见角色与写操作边界、**§4** M02 行同步阶段限制，并新增“归档阶段与角色边界”小段；⑥ **D09 §5** 补全：`L2` 增加归档（R2，放弃）、`L5` 增加归档（R2，未发布状态）、`L7` 增加归档（R2）；`L3`/`L4`/`L6` 明确“不可归档”（`L6` 须先暂停/撤回）；`L1`/`L8` 保持 R1/R2；表下注明确 R1 仅 `L1`/`L8` 出现归档按钮、R2 仅 `L1`/`L2`/`L5`/`L7`/`L8` 出现、`L3`/`L4`/`L6` 不出现归档按钮 |
| 2 | **问题 B：D06 §1 对 R2 描述含“复核”，与身份确认/驳回属 R3 不一致** | D06 §1 | R2 描述改为“产品资料维护、身份信息提交/补充、发起冲突裁决、文档关联、变更历史查看”；说明列明确“不默认拥有身份确认/驳回（属 R3）、审核通过/发布/撤回；归档仅限 `L1`/`L2`/`L5`/`L7`/`L8`” |
| 3 | 修订后更新 `SHA256SUMS.txt`、重新校验哈希/零 CR、更新 `REVIEW_REQUEST.md` | `SHA256SUMS.txt`、`REVIEW_REQUEST.md`、`STATUS_RECORD.md`、D01～D12 文档头 | ① `SHA256SUMS.txt` 重算为 **16 项**（覆盖 `.gitattributes`、D01～D12、`STATUS_RECORD.md`、`REVIEW_REQUEST.md`、`WO-DSB-ADMIN-01_revised_v1.1.md`，不含自身）；② 本请求重写为 R2 修订后复核请求；③ `STATUS_RECORD.md` 当前状态与修订记录更新为 R2；④ D01～D12 文档状态标“修订 R2，待 Reviewer 复核”；原工单 v1.1 仍未改写 |

---

## 3. 文件清单（`reviewer_packets/20261226_DSBIT_ADMIN_01/`，共 17 个文件）

| 编号/类型 | 文件 | 说明 |
|---|---|---|
| — | `WO-DSB-ADMIN-01_revised_v1.1.md` | 修订后的规划工单（审批对象 `8959473`，未改写） |
| D01 | `D01_DSB_ADMIN_REQUIREMENTS.md` | 总体需求与业务边界；FR/NFR；单租户假设；证据分层 |
| D02 | `D02_DSB_ADMIN_MODULE_MAP.md` | 模块、导航、页面清单；§4 权限摘要与 D06 对齐，含归档阶段/角色边界 |
| D03 | `D03_DSB_PRODUCT_LIFECYCLE.md` | 生命周期 `L1`～`L9`、转换矩阵、**§2.1 归档策略**、状态机、流程图 1、三套状态口径对照、§5 角色权限 |
| D04 | `D04_DSB_PRODUCT_IDENTITY_WORKFLOW.md` | 身份依据分层、状态模型、流程图 2、冲突规则 |
| D05 | `D05_DSB_PRODUCT_DOCUMENT_MODEL.md` | 产品—文档—版本模型、文档状态、`/evidence` 硬边界 |
| D06 | `D06_DSB_ADMIN_ROLE_PERMISSION.md` | 权威权限矩阵（M02 归档阶段限制、M05 异常处理行）、**§1 R2 描述已修订**、登录授权、审计事件、D-15 来源验证状态 |
| D07 | `D07_DSB_BUSINESS_API_INTEGRATION.md` | 已签边界、可见性、十问、流程图 3、搜索映射、缓存 fail-closed |
| D08 | `D08_DSB_DATA_MODEL_PROPOSAL.md` | 数据模型建议；分类维度彻底退出首期模型 |
| D09 | `D09_DSB_ADMIN_UI_PAGE_SPEC.md` | 页面规格与静态示意（规划演示）；§5 归档操作已按 D03 §2.1/D06 补全 |
| D10 | `D10_DSB_ADMIN_ACCEPTANCE_CRITERIA.md` | `AC-PLAN-01`～`18`、后续开发/测试 `AC-ADM-*`、状态声明 |
| D11 | `D11_DSB_ADMIN_IMPLEMENTATION_PLAN.md` | 阶段 A～F、资源、WP-ADMIN-08 异常处理、风险 |
| D12 | `D12_OPEN_DECISIONS_AND_DEPENDENCIES.md` | `OD-DSB-ADMIN-01`～`04`、WP-A 编号索引、D-29/低置信度/D-15 来源状态、§6.5 分类未来恢复 |
| 附件 | `STATUS_RECORD.md` | 审批对象、Owner 批准范围、当前状态与授权边界（已更新 R2） |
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
grep -rn "归档" D03_DSB_PRODUCT_LIFECYCLE.md D06_DSB_ADMIN_ROLE_PERMISSION.md D02_DSB_ADMIN_MODULE_MAP.md D09_DSB_ADMIN_UI_PAGE_SPEC.md
grep -n "R2.*产品管理员\|身份信息提交/补充\|发起冲突裁决" D06_DSB_ADMIN_ROLE_PERMISSION.md
grep -rn "classification_placeholder\|taxonomy_id\|category_id" D0*.md D1*.md || echo "NO_CLASSIFICATION_FIELDS"
git diff --stat 2c59ddb..HEAD -- reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA
```

预期：16/16 哈希 OK；CR 列表为空；D03 §2.1、D06 §2、D02 §4、D09 §5 对归档阶段（`L1`/`L2`/`L5`/`L7`/`L8` 允许，`L3`/`L4`/`L6` 不允许）与角色（R1 仅 `L1`/`L8`；R2 仅 `L1`/`L2`/`L5`/`L7`/`L8`）逐项一致；D06 §1 R2 描述不含“复核”；无分类字段标识残留；WP-A packet 无变更。

---

## 5. 披露与状态边界

1. 本提交为**规划交付物修订 R2**，不是 `OWNER_ACCEPTED`，不构成实施授权、真实环境授权、外发授权或推送授权；实施授权 `NOT_GRANTED`，真实环境授权 `NOT_GRANTED`。
2. 原工单 `WO-DSB-ADMIN-01_revised_v1.1.md` 未改写，其 §10 保留审批前历史状态字段（`PROPOSED_PENDING_OWNER_APPROVAL` / `NOT_STARTED` / `NOT_GRANTED`）；当前状态以 `STATUS_RECORD.md` 为准。
3. Git 提交未做 GPG/SSH 签名（仓库未强制）；审查目标提交 SHA 以分支实际引用为准（文件无法自包含自身提交 SHA）。
4. 候选 Business API v1 仍 `CANDIDATE_NOT_FROZEN`；v4 `product.read` 仅单文档 8 字段；`OD-WPA-05`～`15` 待签；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`；WP-A 实施准入 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`（本工单不改变）。
5. 新增 `OD-DSB-ADMIN-01`～`04` 为待 Owner 决策；单租户为规划假设（D-29 出处待确认）；低置信度 MPN 无既定定义，未启用自动规则；D-15 仅引用最小化/脱敏原则，管理后台审计字段为新增设计；D-15 来源内容未由执行方复制代码正文。
6. 本次复核不涉及编码、数据库、Keycloak/OAuth、Business API 连接、旧站 MySQL、部署、EC 外发或任何 OD 签署。
