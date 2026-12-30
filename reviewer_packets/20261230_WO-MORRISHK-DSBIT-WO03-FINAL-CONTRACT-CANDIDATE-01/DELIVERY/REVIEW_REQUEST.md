# REVIEW REQUEST — WO-03 Final Contract Candidate R02

| 字段 | 内容 |
|---|---|
| 请求类型 | WO-03 最终合同候选独立复核（D-02/D-13/D-14 落地、F-01/F-02 修订、验收矩阵） |
| 关联工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01`（WO-02）后续：`WO-03` 合同冻结准备 |
| 日期 | 2026-12-30（Asia/Shanghai） |
| 文档状态 | **最终合同候选供审核**；API v1 合同冻结仍 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED` |
| 决策基线 | D-01～D-08、D-02 格式、D-13、D-14 均 `OWNER_DECIDED`（2026-12-30） |
| 上一版审核包 | 分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01`，提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d` |
| 当前审核分支 | `review/20261230-wo-morrishk-dsbit-wo03-final-contract-candidate-01`（新独立审核分支；以本次实际 Git 提交为准） |
| 审核包路径 | `reviewer_packets/20261230_WO-MORRISHK-DSBIT-WO03-FINAL-CONTRACT-CANDIDATE-01/` |
| 授权边界 | 仅形成/提交审核材料；未冻结合同、未批准 WO-03、未修改源码/数据库/OAuth/Keycloak/Scope/ACL、未部署、未 Push 业务源仓库 |

## 1. 本次提交文件

1. `D01-D14_OWNER_DECISION_RECORD.md`：D-01～D-08 原决策 + D-02 最终格式 + D-13/D-14 最终裁定；含状态边界。
2. `WO02_CLARIFICATION_R02.md`：C-01/C-02 保持；新增 F-01（WO-03 不暴露 Parser Run/解析/QC 字段）与 F-02（API-04 不返回 `file_sha256`）边界。
3. `WO03_FINAL_CONTRACT_CANDIDATE_API01-04.md`：最终合同候选，含投影白名单、D-13 版本模型、D-07/D-08/D-14 权限与错误模型、API-01～04 修订、合同冻结前清单。
4. `WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX.md`：未来 WO-03 实施合同验收矩阵（当前 `NOT_EXECUTED`）。
5. `CHANGE_LOG_R02.md`：相对 `4b1d80a...` 的逐项变更记录。
6. `REVIEW_REQUEST.md`（本文件）。
7. `SHA256SUMS.txt` / `SHA256SUMS_VERIFICATION.txt`（交付目录哈希与复算记录）。

## 2. 本次修订核对重点

### 2.1 审核发现 F-01/F-02

- **F-01**：API-03/04 是否已移除 `current_parser_run_id`、`parse_status`、`qc_status`；是否不再以任何替代字段暴露 Parser Run/解析/QC 摘要；Parser Run 摘要/历史 Run 列表是否仍归 WO-04。
- **F-02**：API-04 是否已移除 `file_sha256`；内部哈希是否仅作为 Ds Bit 内部追溯/未来 pin 锚点；是否未通过其他字段变相暴露。
- 检查示例 JSON 与字段表是否同步移除，避免正文与示例不一致。

### 2.2 D-02 最终格式

- `product_business_key` 是否固定为 `prd_` + 26 位大写 Crockford Base32；是否写明 128-bit CSPRNG、Admin 生成、永久不变、不从 MPN/PartNumber/内部 ID 派生、历史受控可审计回填、与 v4 `uid/pbk1` 分离。
- API-02/03 路径校验是否只做格式校验、不解析业务语义；malformed 是否 400 `INVALID_REQUEST`。

### 2.3 D-13 版本模型与可见性

- 版本不可变、替换创建新版本、历史不物理删除、当前版本由 `current_version_id` 指向、撤回/失效不自动提升旧版本、`ARCHIVED` 独立属性是否完整。
- 前台默认当前有效版本 / Admin BFF 可只读历史是否落实到 API-03/04 与权限模型；`include_history` 默认与限制是否清楚；前台请求历史是否 403(b) 且不泄露存在性。
- 正式来源 pin 五元组是否完整；是否明确 `parser_run_id` 为未来内部 pin、不作为 WO-03 API 字段。
- `is_archived` 是否独立于 `version_state`，未把 `ARCHIVED` 混入五态枚举。

### 2.4 D-14 错误合同

- 是否完全移除 `[D-14 PROVISIONAL]`；资源不存在/对象级不可见是否统一 403(b) `FORBIDDEN`（无 challenge）；Scope 不足是否 403(a) `FORBIDDEN` + `insufficient_scope` challenge。
- 404 是否仅用于 `ROUTE_NOT_FOUND`；400/401/403/500/503/504 错误码是否封闭；统一 envelope 是否均含 `correlation_id`；500 是否非空且不泄露内部信息；409/429 是否明确不纳入首期。
- 内部审计/测试是否明确区分 403(a)/403(b)。

### 2.5 合同完整性与状态边界

- API-01～04 是否仍仅覆盖产品、文档、版本读取；是否无上传/解析触发/内容下载/Evidence/Candidate/Review/Formal 接口；是否无 Parser Run 摘要/历史 Run 列表/Artifact 元数据。
- API-01/02 是否无 `description`；`product_label` 是否明确 Ds Bit 规范字段；C-02 两层语义是否保持且不误入 WO-03。
- v4 `product.read` 是否未被扩大；新 Scope 是否精确匹配；D-03 具体投影实现是否仍未指定。
- 状态是否仍为 `NOT_FROZEN`、`NOT_GRANTED`、`PROPOSED_NOT_APPROVED`；是否未把本审核包表述为已冻结合同或已实施。

## 3. 固定输入基线

| 对象 | 基线 |
|---|---|
| WO-02 审核包 | 分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`；提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；`OWNER_ACCEPTED_WITH_DISCLOSURE` |
| WO-03 合同准备审核包 | 分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01`；提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d`；`PASS_WITH_DISCLOSURE`；合同冻结条件未满足 |
| D-01～D-08 / D-02 格式 / D-13 / D-14 | `OWNER_DECIDED`（2026-12-30） |
| Ds Bit | `E:\workspace\.scratch\dsbit-admin-03-dev` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`（clean，未改动） |
| Parser Stage B-1 | `E:\workspace\icpdf-extractor-stage-b1` @ `55852f126d50971c67c42f0c2613ae585217adfd`（clean，未改动） |
| Morrishk foundation | `E:\workspace\独立站\morrishk-site-foundation-wt` @ `058d4c3111a7a7820ddec56d02197d5f1cdfab78`（既有未提交/未跟踪项保留未动） |
| Morrishk rev1 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` @ `0146cee49adb88cf6cff203b5e8629358ea0795`（clean；未合并） |

## 4. 提交方声明与请求结论

- 本次仅形成设计/合同候选/验收矩阵材料；未执行源码、数据库、OAuth/Keycloak、Scope/ACL、投影、Provider、PDF 上传/解析、Candidate/Evidence/QC/Review/Formal 数据或生产变更。
- 真实 DB/Keycloak/生产运行态未连接核验（`NOT_VERIFIED`）；测试矩阵 `NOT_EXECUTED`。
- 请 Reviewer 独立复核并给出 `PASS` / `PASS_WITH_DISCLOSURE` / `FAIL` 结论；如通过，仅表示同意进入 Owner 合同冻结审议/最终合同审核，不构成合同冻结、实施授权或 WO-03 启动。
- 请明确列出：仍存在的合同冻结前修改项、是否满足进入 Owner 冻结合同审议的条件、是否存在越权或误导性已实现/已冻结构表述。
- 请核对：D-02/D-13/D-14 是否与 Owner 裁定逐项一致；F-01/F-02 是否彻底落实；D-13/D-14 是否纳入版本模型、权限模型、错误码表和测试验收条件。