# WO-03 Contract Candidate Change Log — R02

| 字段 | 内容 |
|---|---|
| 文件 | `CHANGE_LOG_R02.md` |
| 日期 | 2026-12-30 |
| 基线 | WO-03 合同准备审核提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d`（分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01`） |
| 变更性质 | 合同候选修订；**不冻结合同、不批准 WO-03 实施、不修改业务源仓库** |
| 当前状态 | API v1 合同冻结 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED`；数据库/OAuth/Keycloak/Scope/源码/部署/生产写入/业务源仓库远程 Push 均 `NOT_GRANTED` |

## 1. 变更总览

| 编号 | 来源 | 修订内容 | 影响文件 |
|---|---|---|---|
| R02-01 | Owner 裁定 D-02 | `product_business_key` 最终固定为 `prd_` + 26 位大写 Crockford Base32，128-bit CSPRNG；Admin 生成、永久不变；不由 MPN/PartNumber/内部 ID 派生；历史受控审计回填 | `D01-D14_OWNER_DECISION_RECORD.md`、`WO03_FINAL_CONTRACT_CANDIDATE_API01-04.md`、`WO02_CLARIFICATION_R02.md` |
| R02-02 | Owner 裁定 D-13 | 正式纳入版本不可变、替换创建新版本、历史保留、前台默认当前有效版本、Admin BFF 可只读历史、撤回/失效不自动提升旧版本、`ARCHIVED` 独立属性、正式来源 pin | 同上 + `WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX.md` |
| R02-03 | Owner 裁定 D-14 | 废止 `[D-14 PROVISIONAL]`；资源不存在/对象级不可见统一 403(b) `FORBIDDEN`（无 challenge）；Scope 不足 403(a) `FORBIDDEN`（带 `insufficient_scope` challenge）；固定 400/401/403/404/500/503/504 错误码；统一 envelope + `correlation_id`；500 非空 body；409/429 不进首期 | 同上 |
| R02-04 | 审核发现 F-01 | 从 API-03/04 移除 `current_parser_run_id`、`parse_status`、`qc_status`；WO-03 不提前暴露 Parser Run/解析/QC 摘要；Parser 摘要/历史 Run 列表留给 WO-04 | `WO02_CLARIFICATION_R02.md`、`WO03_FINAL_CONTRACT_CANDIDATE_API01-04.md`、测试矩阵 |
| R02-05 | 审核发现 F-02 | 从 API-04 移除 `file_sha256`；哈希保留在 Ds Bit 内部版本完整性与未来正式来源追溯；WO-03 对外不返回 | 同上 |
| R02-06 | 权限模型 | 明确 `product.catalog.read`/`product.document.read` 端点映射；v4 `product.read` 不扩展；Admin BFF 历史视图按 D-08 Client 用途校验；前台请求历史 403(b) | 最终合同 §5、测试矩阵 |
| R02-07 | 验收条件 | 新增合同验收测试矩阵（标识、字段、D-13、D-14、通用安全），明确当前未执行测试 | `WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX.md`、最终合同 §11 |

## 2. 逐文件修订明细

### 2.1 `D01-D08_OWNER_DECISION_RECORD.md` → `D01-D14_OWNER_DECISION_RECORD.md`

- 保留 D-01～D-08 的全部 `OWNER_DECIDED` 内容与边界。
- 将 D-02 的“格式待合同冻结固定”更新为最终裁定：`prd_` + 26 位大写 Crockford Base32、128-bit CSPRNG；旧表述仅作历史，不再作为当前合同输入。
- 新增 D-13 完整版本/历史/pin 裁定表。
- 新增 D-14 完整错误合同表与 403(a)/403(b) 区分规则。
- 更新状态边界：D-02 格式/D-13/D-14 为 `OWNER_DECIDED`；合同冻结仍 `NOT_GRANTED`；WO-03 仍 `PROPOSED_NOT_APPROVED`。
- 记录最终合同审核包整理为 `AUTHORIZED_TO_PREPARE`（仅形成材料，不授权实施）。

### 2.2 `WO02_CLARIFICATION_R01.md` → `WO02_CLARIFICATION_R02.md`

- C-01 保持：API-01/02 移除 `description`；`product_label` 为 Ds Bit 规范字段；本地 Description 不混合。
- C-02 保持两层语义：原始 QC 文件原样保留/哈希可追溯；对外摘要仅 code/count/安全展示。
- 新增 R02/F-01：WO-03 API-01～04 不返回 `current_parser_run_id`、`parse_status`、`qc_status`；C-02 对外摘要结构仅适用于未来 WO-04 API-05。
- 新增 F-02：API-04 不返回 `file_sha256`；内部保留完整性锚点。
- 明确旧提交中冲突表述以 R02/最终合同候选为准，旧提交字节不变。

### 2.3 `WO03_INPUT_BASELINE_AND_API01-04_CONTRACT_DRAFT.md` → `WO03_FINAL_CONTRACT_CANDIDATE_API01-04.md`

- 文档状态：`CONTRACT_DRAFT_FOR_FREEZE_REVIEW / NOT_FROZEN` → `FINAL_CONTRACT_CANDIDATE_FOR_OWNER_REVIEW / NOT_FROZEN`；仍非冻结。
- 决策基线：新增 D-02 格式、D-13、D-14，移除“D-13/D-14 待决”“D-02 格式待定”的阻断描述。
- 投影白名单：删除 `file_sha256`、`parse_status`、`qc_status`、`current_parser_run_id`；新增 `is_archived`；`current_version` 仅当前有效版本。
- 新增 §4 版本模型：五态枚举、归档独立属性、不可变/替换、当前版本指针、撤回不自动提升、历史保留、正式来源 pin。
- 新增 §5 权限模型：Scope 映射、v4 隔离、Admin BFF 历史视图调用方用途、对象级可见性。
- 重写 §6.3 错误合同：移除 `[D-14 PROVISIONAL]`；落实 D-14 最终 400/401/403(a)/403(b)/404/500/503/504；统一 envelope + `correlation_id`；500 非空；409/429 不纳入首期。
- API-01/02：示例 `product_business_key` 改为 D-02 合法示例；API-02 明确 key 正则校验；仍无 `description`。
- API-03：`current_version` 删除 parser/QC/哈希字段，增加 `is_archived`；明确 `current_version` 仅来自当前有效版本，无当前有效版本时 `null`。
- API-04：删除 `file_sha256` 及所有 parser/QC 字段；增加 `include_history` 参数与默认/历史可见性规则；历史仅 Admin BFF，前台请求历史 403(b)；无当前版本时默认 `items=[]`。
- 新增 §11 验收测试矩阵、§12 合同冻结前检查清单。
- 保留 C-01/C-02 约束；明确 D-03 具体投影实现不在本文件指定。

### 2.4 新增 `WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX.md`

- 将最终合同 §11 提取为独立验收矩阵，供审核核对。
- 明确状态 `CONTRACT_ACCEPTANCE_PLAN / NOT_EXECUTED`，避免被误读为测试通过。

### 2.5 `REVIEW_REQUEST.md`（本包根/交付目录）

- 更新审核请求为 R02 最终合同候选审核；列明固定提交、修订重点、验收矩阵和状态边界。
- 请求 Reviewer 核对 F-01/F-02、D-02/D-13/D-14 落地与是否仍满足合同冻结条件；不请求实施授权。

## 3. 与旧提交的关系

- 旧分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01` 的提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d` 保持不变。
- 旧 WO-02 分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01` 的提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3` 保持不变。
- 本 R02 仅在新独立审核分支/新审核包中提交，不修改业务源仓库、不修改既有审核提交。
- 最终审核包的新提交号由审核仓库 Git 提交产生，不在本文件自引用写入；审核请求中记录固定输入基线，Git 提交与哈希清单在审核仓库中可核验。

## 4. 状态未变声明

以下事项在本轮修订中均未授权、未实施、未连接验证：

- Business API v1 合同冻结：`NOT_GRANTED`
- WO-03 实施：`PROPOSED_NOT_APPROVED`
- 数据库投影/迁移、OAuth/Keycloak/Scope/ACL 配置：`NOT_GRANTED`
- 集成编码、源码修改、生产写入、部署：`NOT_GRANTED`
- 业务源仓库远程 Push：`NOT_GRANTED`
- 真实 PostgreSQL/Keycloak/生产环境：`NOT_VERIFIED`（未连接）
- 正式参数：保持 0，无模型/表/API