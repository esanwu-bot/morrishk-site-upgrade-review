# Reviewer 复核请求（WO-DSB-ADMIN-01 规划交付物 D01～D12 送审）

| 项 | 值 |
|---|---|
| 请求对象 | 独立 Reviewer |
| 请求性质 | **规划交付物复核**：确认按 Owner 批准执行的 D01～D12 是否满足 `WO-DSB-ADMIN-01` v1.1 的规划范围、证据分层与边界要求，是否保持“仅规划、非开发授权”边界 |
| 审查目标 | 包含本文件的提交 `HEAD`（由 `git rev-parse HEAD` 确定；其父提交为 `8959473ae7456793964ed80a2d1b427871005b02`） |
| 审核分支 | `review/20261226-dsbit-admin-planning-01`（基于 `2c59ddb` 新建；不改写 WP-A 分支及提交链，不改写 `8959473`、`2c59ddb`、`1630379`、`6602de0`） |
| 审核仓库 | `esanwu-bot/morrishk-site-upgrade-review` |
| 目录 | `reviewer_packets/20261226_DSBIT_ADMIN_01/` |
| 请求日期 | 2026-12-26 |
| 复核范围 | D01～D12 完整性；工单 §8 验收清单；证据分层标注；三张业务流程图；三套状态口径对照；IQ-01 / 候选 v1 / 低置信度 MPN 分层；`OD-WPA-04` 搜索边界；D-15 来源验证状态与引用范围；单租户假设标注；`OD-DSB-ADMIN-01`～`04` 新增待决策登记；D12 对 WP-A 编号的引用；SHA-256 与零 CR 校验；WP-A packet 隔离 |
| 明确不请求事项 | 不请求实施授权、不请求编码/建库/DDL/迁移、不请求连接真实数据库/Keycloak/OAuth Client/Business API、不请求读取旧站 MySQL、不请求部署或修改 Morrishk 应用仓库、不请求外发 21 份 `EC-*`、不请求签署 `OD-WPA-05`～`15` 或 `OD-DSB-ADMIN-01`～`04` |

---

## 1. 背景与授权链

1. `WO-DSB-ADMIN-01` v1.1 修订稿已固定于提交 `8959473ae7456793964ed80a2d1b427871005b02`（父 `2c59ddb25d661d623a0af5a672a59f6fcc303b58`）；Reviewer 对 `8959473` 复核结论为 `PASS_WITH_DISCLOSURE`，并建议 Owner 批准。
2. Owner 已明确批准：**直接以 `8959473` 为批准对象，按工单 v1.1 执行 D01～D12 规划交付物编写**；批准范围仅限规划，不包含任何实施活动。
3. Owner 指示将以下两项带入 D01～D12：
   - ① WP-ADMIN-07 开头措辞改为“在首期单租户规划假设成立的前提下（D-29 出处仍待确认，见 §3.3），角色建议如下：”（已落入 D06 §1）；
   - ② 搜索措辞改为“下线 Package、Stock、Price 筛选；排序采用上游默认排序”（已落入 D07 §6、D01、D09）。
4. Owner 要求将 **D-15 来源验证状态**带入 D01～D12：`icpdf-extractor/docs/WP02_PRODUCT_READ_LOCAL_IMPLEMENTATION.md`，commit `27e7227ac61a5beb0c6adf73d9284690f4235766`，分支 `feat/product-read-wp02-20261224`，文件 SHA-256 `da8fe392180118481e8ce33a6ba722f8d75cd48788d4330a45d7c52dbef9120a`，`origin` 为 `https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor` 而非 GitHub `esanwu-bot/icpdf-extractor`（已落入 D06 §4.3、D12 §6.4）。
5. 本次提交为规划交付物固定；推送须 Owner 另行明确“push 送审”指令；本请求不表示任何批准已自动扩展至实施。

---

## 2. 交付物清单（`reviewer_packets/20261226_DSBIT_ADMIN_01/`）

| 编号 | 文件 | 内容摘要 |
|---|---|---|
| — | `WO-DSB-ADMIN-01_revised_v1.1.md` | 修订后的规划工单（批准对象 `8959473`，本次未改写） |
| D01 | `D01_DSB_ADMIN_REQUIREMENTS.md` | 总体需求与业务边界；FR/NFR；单租户假设；证据分层 |
| D02 | `D02_DSB_ADMIN_MODULE_MAP.md` | 模块 M01～M10、导航、33 个页面清单、模块×角色摘要 |
| D03 | `D03_DSB_PRODUCT_LIFECYCLE.md` | 内部阶段 `L1`～`L9`、转换矩阵、状态机、流程图 1、三套状态口径对照草案（待确认） |
| D04 | `D04_DSB_PRODUCT_IDENTITY_WORKFLOW.md` | 依据分层（IQ-01 / 候选 v1 / 待确认业务规则 / 已签 OD）、身份状态模型、流程图 2、冲突规则 |
| D05 | `D05_DSB_PRODUCT_DOCUMENT_MODEL.md` | 产品—文档—版本实体与关系、文档状态、冲突/重复/撤回处理、`/evidence` 硬边界 |
| D06 | `D06_DSB_ADMIN_ROLE_PERMISSION.md` | 角色 `R1`～`R5`（含单租户假设措辞）、权限矩阵、登录授权方案 A/B/C、审计事件 `AUD-ADM-001`～`010`、D-15 关系与来源验证状态 |
| D07 | `D07_DSB_BUSINESS_API_INTEGRATION.md` | 已签边界 `OD-WPA-01`～`04`、后台状态↔API 可见性、WP-ADMIN-06 十问、流程图 3、搜索映射（含新措辞）、缓存/fail-closed |
| D08 | `D08_DSB_DATA_MODEL_PROPOSAL.md` | 单租户假设与多租户扩展点、逻辑实体、ER 示意、字段/唯一性建议、分类字段占位说明 |
| D09 | `D09_DSB_ADMIN_UI_PAGE_SPEC.md` | 通用页面规范、静态示意（标注“规划演示”）、关键页面规格、页面—状态—操作一致性校验 |
| D10 | `D10_DSB_ADMIN_ACCEPTANCE_CRITERIA.md` | 规划阶段验收 `AC-PLAN-01`～`18`；后续开发/测试验收标准（未授权）；门禁规则 |
| D11 | `D11_DSB_ADMIN_IMPLEMENTATION_PLAN.md` | 阶段 A～F、依赖与关键路径、资源建议、WP-ADMIN-08 异常处理/重试/监控、风险清单 |
| D12 | `D12_OPEN_DECISIONS_AND_DEPENDENCIES.md` | 新增 `OD-DSB-ADMIN-01`～`04`、WP-A 既有 `OD-WPA-05`～`15`/`EC-*`/`CQ-*` 索引、D-29/低置信度 MPN/审计字段/D-15 来源验证状态 |
| — | `REVIEW_REQUEST.md` | 本复核请求 |
| — | `.gitattributes` | `* -text`（防 CRLF 转换） |
| — | `SHA256SUMS.txt` | 除自身外全部 15 个交付文件的 SHA-256 清单 |

---

## 3. 建议复核命令

```bash
git fetch origin review/20261226-dsbit-admin-planning-01
git checkout <HEAD-SHA>
cd reviewer_packets/20261226_DSBIT_ADMIN_01
sha256sum -c SHA256SUMS.txt
python -c "import glob;print([f for f in glob.glob('*') if b'\r' in open(f,'rb').read()])"
grep -rn "OD-DSB-ADMIN-0[1-4]\|OD-WPA-04\|D-15\|D-29\|低置信度\|规划演示" D0*.md D1*.md
git diff --stat 2c59ddb..HEAD -- reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA
```

预期：15/15 哈希 OK；CR 列表为空；证据分层与编号一致；`OD-WPA-04` 边界一致、无“分类/Package/Stock/Price 筛选”重新引入；D-15 来源验证状态完整；WP-A packet 无变更。

---

## 4. 披露与状态边界

1. 本提交为**规划交付物**，不是 `OWNER_ACCEPTED`，不构成实施授权、真实环境授权、外发授权或推送授权；实施授权 `NOT_GRANTED`，真实环境授权 `NOT_GRANTED`。
2. Git 提交未做 GPG/SSH 签名（仓库未强制）。
3. 审查目标提交 SHA 以分支实际引用为准（文件无法自包含自身提交 SHA）。
4. 候选 Business API v1 仍 `CANDIDATE_NOT_FROZEN`；v4 `product.read` 仅单文档 8 字段；`OD-WPA-05`～`15` 待签；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`；WP-A 实施准入 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`（本工单不改变）。
5. 新增 `OD-DSB-ADMIN-01`～`04` 为待 Owner 决策；单租户为规划假设（D-29 出处待确认）；低置信度 MPN 无既定定义，未启用自动规则；D-15 仅引用最小化/脱敏原则，管理后台审计字段为新增设计。
6. 本次复核不涉及编码、数据库、Keycloak/OAuth、Business API 连接、旧站 MySQL、部署、EC 外发或任何 OD 签署。
