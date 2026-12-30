# 独立复核请求：WO-03 Contract Preparation（D-01～D-08 Landed）

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-30（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261230_WO-MORRISHK-DSBIT-WO03-CONTRACT-PREP-01/` |
| 审核分支 | `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01`（基于 `origin/main` `acab0473d64dd5a4e9eac621625e04de16924584`；独立 worktree，不触碰审核仓库主检出脏工作区） |
| 关联 WO-02 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01`；审核分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`；审核提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；`OWNER_ACCEPTED_WITH_DISCLOSURE` |
| Owner 决策 | D-01～D-08 `OWNER_DECIDED`（2026-12-30）；D-09～D-16 仍 `OWNER_DECISION_REQUIRED` |
| 当前状态 | WO-03 `PROPOSED_NOT_APPROVED`；API v1 合同冻结 `NOT_GRANTED`；数据库投影/迁移 `NOT_GRANTED`；OAuth/Keycloak/Scope 配置 `NOT_GRANTED`；集成编码/生产变更 `NOT_GRANTED` |
| 本包性质 | 依据 Owner 决策形成的正式决策记录、WO-02 两项澄清、WO-03 输入基线与 API-01～04 合同草案（未冻结） |
| 审核方式 | 仅只读复核本审核包及引用的固定基线；不得修改审核包、源码、数据库、配置、Keycloak、ACL、存储或执行部署/推送 |

## 1. 审核包结构

```text
20261230_WO-MORRISHK-DSBIT-WO03-CONTRACT-PREP-01/
├── .gitattributes                    # ** -text（保持文件字节不变）
├── REVIEW_REQUEST.md                 # 本请求（审核包根）
├── SHA256SUMS.txt                    # 根哈希：本文件 + DELIVERY/ 6 个文件（共 7 项）
├── SHA256SUMS_VERIFICATION.txt       # 根哈希独立复算记录
└── DELIVERY/
    ├── D01-D08_OWNER_DECISION_RECORD.md
    ├── WO02_CLARIFICATION_R01.md
    ├── WO03_INPUT_BASELINE_AND_API01-04_CONTRACT_DRAFT.md
    ├── REVIEW_REQUEST.md             # 交付目录原始请求
    ├── SHA256SUMS.txt                # 交付目录 4 项哈希
    └── SHA256SUMS_VERIFICATION.txt   # 交付目录 4/4 复算记录
```

## 2. 固定输入基线

| 对象 | 基线 |
|---|---|
| WO-02 已接受交付 | 审核仓库分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`；提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；交付目录 10/10、根 13/13；Owner `OWNER_ACCEPTED_WITH_DISCLOSURE`；审核结论 `PASS_WITH_DISCLOSURE` |
| Owner 决策 | D-01～D-08 `OWNER_DECIDED`（2026-12-30）；D-09～D-16 `OWNER_DECISION_REQUIRED` |
| Handoff-01 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-handoff-01`；提交 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`；`OWNER_ACCEPTED_WITH_DISCLOSURE` |
| Ds Bit Admin / API | `E:\workspace\.scratch\dsbit-admin-03-dev`；`feat/wo-admin-parser-run-review-01`；`a97fda181a38a502976a3ec544e56c78bbaff1d2`；clean（未改动） |
| Parser Stage B-1 | `E:\workspace\icpdf-extractor-stage-b1`；`feat/wo-stage-b1-single-pdf-e2e-20261227`；`55852f126d50971c67c42f0c2613ae585217adfd`；clean（未改动） |
| Morrishk foundation | `E:\workspace\独立站\morrishk-site-foundation-wt`；`feat/20261229-wo-morrishk-admin-02-stage2c-product-write`；`058d4c3111a7a7820ddec56d02197d5f1cdfab78`；既有未提交/未跟踪项保留未动 |
| Morrishk rev1 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1`；`feat/wo-web-product-query-local-01-rev1`；`0146cee49adb88cf6cff203b5e8629358ea079a5`；clean；未合并/未改动 |

## 3. 复核范围与重点

1. **D-01～D-08 正式记录**：
   - 是否与 Owner 确认内容一致：分层所有权（D-01）、Ds Bit 生成不可变 opaque key 且格式待冻结（D-02）、内部受控只读投影原则且技术实现留待比较（D-03）、Ds Bit Admin 唯一 ID 生成主体（D-04）、Admin 独占关联且最多一个有效 PRIMARY（D-05）、WO-03 仅 API-01～04 且 WO-04 补 API-05～06/历史 Run 列表（D-06）、v4 `product.read` 保持 + 三个新 Scope（D-07）、按环境和实际 BFF 用途隔离 Client（D-08）。
   - 是否明确 D-03 不提前指定独立 Schema/物化/服务层查询；D-08 前台 Client 是 BFF 服务端身份、浏览器不持 Secret、不必为形式拆 Client；是否未把决策误记为实施授权。
   - 状态边界是否正确：D-01～D-08 `OWNER_DECIDED`；D-09～D-16 `OWNER_DECISION_REQUIRED`；合同冻结/DB/Keycloak/WO-03 实施保持 `NOT_GRANTED`/`PROPOSED_NOT_APPROVED`。
2. **WO-02 澄清 R01**：
   - C-01：API-01/02 是否已移除 `description`；是否保留 Ds Bit `product_label` 且标明来源；Morrishk 本地 `Description` 是否独立不混合；未来 Ds Bit 描述是否必须以 `dsbit_description` 或等价带来源字段经评审引入。
   - C-02：原始 QC 文件是否明确原样保留/哈希可追溯/不改写/不截断；API 对外是否只返回批准 warning `code`/`warning_count`/安全处理展示信息，不含路径/内部结构/诊断；`PASS_WITH_WARNINGS` 是否不得改写为 PASS。
   - 是否声明不修改已冻结 WO-02 审核包/提交/哈希。
3. **WO-03 输入基线与 API-01～04 合同草案**：
   - 是否仅覆盖 API-01（产品列表）、API-02（产品详情）、API-03（产品关联文档）、API-04（文档版本）；是否明确不含 API-05/06、历史 Run 查询、上传/解析触发/内容/Evidence/Formal。
   - API-01/02 是否无 `description`，字段白名单是否避免内部 ID/本地商业字段/路径；API-03 是否落实最多一个有效 PRIMARY、多个 SUPPORTING、来源字段保留；API-04 是否不暴露 Parser 内部 ID/路径。
   - 每个 API 是否包含 Method/Path、Scope、Path/Query 参数、Request、Response Schema/示例、分页/排序、过滤、资源不存在、无权访问、依赖不可用、数据版本/缓存、兼容性/版本策略。
   - 是否正确标注 D-13（版本替换/撤回/历史可见性）与 D-14（403/404 存在性策略及 v1 错误码）为合同冻结前必须解决；是否未把 `[D-14 PROVISIONAL]` 或设计草案声称为已冻结合同。
   - D-02 格式、D-03 投影实现选型、D-15 分支基线、D-16 真实数据门禁是否未被越权提前决定/执行。
4. **授权与变更检查**：确认未修改源码、数据库、OAuth/Keycloak/Client/Secret/Scope/ACL、配置、投影、Provider、PDF/解析数据、Candidate/Evidence/QC/Review/Formal 数据；未执行部署或源码仓库 Push。

## 4. 提交方声明

- 本包仅新增于审核仓库独立分支；不纳入审核仓库主检出其他未提交/未跟踪项；不修改 WO-02 已推送审核提交 `522ea06f...` 或审核包内容。
- 所有 API-01～04 均为 `DESIGN_PROPOSAL / NOT_FROZEN`，未实现；D-13/D-14 未决导致合同仍不可冻结。
- 未连接真实 PostgreSQL/Keycloak/生产环境；真实投影、Provider、正式参数模型和生产状态为 `NOT_VERIFIED`/`NOT_IMPLEMENTED`。
- 请 Reviewer 独立复核并给出 `PASS` / `PASS_WITH_DISCLOSURE` / `FAIL` 结论；通过仅表示可进入合同冻结/实施工单评审，不构成合同冻结、WO-03 启动或任何实施授权。