# 独立复核请求：WO-03 Final Contract Candidate R02

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-30（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261230_WO-MORRISHK-DSBIT-WO03-FINAL-CONTRACT-CANDIDATE-01/` |
| 审核分支 | `review/20261230-wo-morrishk-dsbit-wo03-final-contract-candidate-01`（基于 `origin/main` `acab0473d64dd5a4e9eac621625e04de16924584`；独立 worktree，不触碰审核仓库主检出脏工作区） |
| 上一版审核包 | 分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01`；提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d`；`PASS_WITH_DISCLOSURE`（合同冻结条件未满足） |
| WO-02 基线 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`；提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；`OWNER_ACCEPTED_WITH_DISCLOSURE` |
| Owner 决策 | D-01～D-08、D-02 最终格式、D-13、D-14 均 `OWNER_DECIDED`（2026-12-30）；D-09～D-12、D-15、D-16 仍 `OWNER_DECISION_REQUIRED` |
| 当前状态 | API v1 合同冻结 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED`；数据库投影/迁移、OAuth/Keycloak/Scope/ACL、源码、生产写入、部署、业务源仓库远程 Push 均 `NOT_GRANTED` |
| 本包性质 | 最终合同候选审核材料；不是冻结合同，不是实施授权 |
| 审核方式 | 仅只读复核本审核包及引用的固定基线；不得修改审核包、源码、数据库、配置、Keycloak、ACL、存储或执行部署/推送 |

## 1. 审核包结构

```text
20261230_WO-MORRISHK-DSBIT-WO03-FINAL-CONTRACT-CANDIDATE-01/
├── .gitattributes                    # ** -text（保持文件字节不变）
├── REVIEW_REQUEST.md                 # 本请求（审核包根）
├── SHA256SUMS.txt                    # 根哈希：本文件 + DELIVERY/ 8 个文件（共 9 项）
├── SHA256SUMS_VERIFICATION.txt       # 根哈希独立复算记录
└── DELIVERY/
    ├── D01-D14_OWNER_DECISION_RECORD.md
    ├── WO02_CLARIFICATION_R02.md
    ├── WO03_FINAL_CONTRACT_CANDIDATE_API01-04.md
    ├── WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX.md
    ├── CHANGE_LOG_R02.md
    ├── REVIEW_REQUEST.md             # 交付目录审核请求
    ├── SHA256SUMS.txt                # 交付目录 6 项哈希
    └── SHA256SUMS_VERIFICATION.txt   # 交付目录 6/6 复算记录
```

## 2. 固定输入基线

| 对象 | 基线 |
|---|---|
| WO-02 已接受交付 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`；提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；`OWNER_ACCEPTED_WITH_DISCLOSURE` / `PASS_WITH_DISCLOSURE` |
| WO-03 合同准备审核包 | 审核分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01`；提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d`；`PASS_WITH_DISCLOSURE`；审核发现 F-01/F-02 |
| Owner 决策 | D-01～D-08 `OWNER_DECIDED`；D-02 最终格式 `OWNER_DECIDED`；D-13 `OWNER_DECIDED`；D-14 `OWNER_DECIDED`（均 2026-12-30） |
| Handoff-01 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-handoff-01`；提交 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`；`OWNER_ACCEPTED_WITH_DISCLOSURE` |
| Ds Bit Admin / API | `E:\workspace\.scratch\dsbit-admin-03-dev`；`a97fda181a38a502976a3ec544e56c78bbaff1d2`；clean（未改动） |
| Parser Stage B-1 | `E:\workspace\icpdf-extractor-stage-b1`；`55852f126d50971c67c42f0c2613ae585217adfd`；clean（未改动） |
| Morrishk foundation | `E:\workspace\独立站\morrishk-site-foundation-wt`；`058d4c3111a7a7820ddec56d02197d5f1cdfab78`；既有未提交/未跟踪项保留未动 |
| Morrishk rev1 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1`；`0146cee49adb88cf6cff203b5e8629358ea0795`；clean；未合并/未改动 |

## 3. 复核范围与重点

1. **Owner Decision Record（D-01～D-14）**：
   - D-01～D-08 是否保持 `OWNER_DECIDED` 且未误写为实施授权；
   - D-02 最终格式是否固定为 `prd_` + 26 位大写 Crockford Base32、128-bit CSPRNG，并保留既有禁止派生/历史回填约束；
   - D-13 是否完整包含版本不可变、替换创建新版本、历史保留、当前版本指针、五态枚举、撤回/失效不自动提升、前台默认当前有效、Admin 只读历史、`ARCHIVED` 独立属性和正式来源五元组 pin；
   - D-14 是否完整包含 403(a)/403(b)、全部错误码、统一 envelope + `correlation_id`、500 非空/不泄露、409/429 暂不纳入；
   - 状态边界是否正确：合同冻结 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED`；数据库/OAuth/Keycloak/Scope/源码/部署/业务源仓库 Push 均 `NOT_GRANTED`。
2. **WO-02 Clarification R02**：
   - C-01 是否保持：API-01/02 无来源不明的 `description`，`product_label` 为 Ds Bit 规范字段，本地 Description 独立；
   - C-02 是否保持：原始 QC 文件原样保留/哈希可追溯，对外摘要仅 code/count/安全展示；
   - F-01/F-02 是否明确：WO-03 API-01～04 不返回 Parser Run/解析/QC 摘要字段，API-04 不返回 `file_sha256`；C-02 对外摘要仅未来 WO-04 API-05。
3. **最终合同候选 API-01～04**：
   - 是否仅覆盖产品、文档、版本只读闭环；是否未扩展到 Parser Run 摘要/历史 Run/Artifact 元数据/上传/解析/内容/Evidence/Candidate/Review/Formal；
   - API-01/02 是否无 `description`、无 Parser Run/QC 字段、无内部 ID/商业字段/路径；D-02 格式与路径校验是否一致；
   - API-03 `current_version` 是否仅当前有效版本、无 `current_parser_run_id`/`parse_status`/`qc_status`/`file_sha256`、含独立 `is_archived`；
   - API-04 是否无 `file_sha256`/`parse_status`/`qc_status`/`current_parser_run_id`；`include_history` 默认/Admin 只读历史/前台 403(b) 是否落实；无当前版本是否 `items=[]`；
   - D-13 是否落实于版本模型、API-03/04 字段与历史可见性；D-14 是否落实于全部端点的 400/401/403(a)/403(b)/404/500/503/504 语义；v4 `product.read` 是否未被扩大；
   - 合同是否仍为 `FINAL_CONTRACT_CANDIDATE / NOT_FROZEN`；所有 API 是否仍为未实现设计。
4. **验收矩阵与变更记录**：
   - `WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX.md` 是否覆盖 F-01/F-02、D-02、D-13、D-14 和权限/安全；是否明确 `NOT_EXECUTED`；
   - `CHANGE_LOG_R02.md` 是否逐项说明相对 `4b1d80a...` 的变更，且未把候选表述为已冻结/已实施。
5. **授权与变更检查**：确认未修改源码、数据库、OAuth/Keycloak/Client/Secret/Scope/ACL、配置、投影、Provider、PDF/解析数据、Candidate/Evidence/QC/Review/Formal 数据；未执行部署或业务源仓库 Push；旧审核提交未改写。

## 4. 提交方声明

- 本包仅新增于审核仓库独立分支；不纳入审核仓库主检出其他未提交/未跟踪项；不修改 WO-02 提交 `522ea06f...`、WO-03 合同准备提交 `4b1d80a...` 或既有审核包字节。
- 所有 API-01～04 均为 `FINAL_CONTRACT_CANDIDATE / NOT_FROZEN`，未实现；D-02/D-13/D-14 决策已落地，但合同冻结仍须 Owner 独立批准。
- 未连接真实 PostgreSQL/Keycloak/生产环境；真实投影、Provider、正式参数模型和生产状态为 `NOT_VERIFIED`/`NOT_IMPLEMENTED`；测试矩阵为 `NOT_EXECUTED`。
- 请 Reviewer 独立复核并给出 `PASS` / `PASS_WITH_DISCLOSURE` / `FAIL` 结论；通过仅表示可进入 Owner 最终合同冻结审议，不构成合同冻结、WO-03 启动或任何实施授权。