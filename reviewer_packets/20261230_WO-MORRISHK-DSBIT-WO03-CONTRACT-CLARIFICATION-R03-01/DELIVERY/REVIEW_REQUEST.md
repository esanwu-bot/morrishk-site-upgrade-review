# REVIEW REQUEST — WO-03 Contract Clarification R03（F-03/F-04）

| 字段 | 内容 |
|---|---|
| 请求类型 | WO-03 最终合同候选 R03 窄范围独立复核（仅 F-03/F-04） |
| 日期 | 2026-12-30（Asia/Shanghai） |
| 基线 | R02 审核提交 `c577478ac4a00edde30fbe6bb45e323029385a1f`；审核结论 `PASS_WITH_DISCLOSURE`，保留披露 F-03/F-04 |
| 决策基线 | D-01～D-08、D-02 最终格式、D-13、D-14 均 `OWNER_DECIDED`（2026-12-30）；本次不重做决策 |
| 当前状态 | 文档状态 `FINAL_CONTRACT_CANDIDATE_R03 / NOT_FROZEN`；API v1 合同冻结 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED`；数据库/OAuth/Keycloak/Scope/ACL/源码/生产写入/部署/业务源仓库远程 Push `NOT_GRANTED` |
| 当前审核分支 | `review/20261230-wo-morrishk-dsbit-wo03-contract-clarification-r03-01`（基于 `c577478...`；新独立审核分支） |
| 审核包路径 | `reviewer_packets/20261230_WO-MORRISHK-DSBIT-WO03-CONTRACT-CLARIFICATION-R03-01/` |
| 审核方式 | 仅只读复核；不得修改审核包、源码、数据库、Keycloak、配置或执行部署/推送 |

## 1. 本次提交文件

1. `WO03_CONTRACT_CLARIFICATION_R03.md`：F-03 调用方隔离规则、F-04 规范编码规则及与 D-08/D-02 的关系说明。
2. `WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md`：在 R02 基础上仅修订 F-03/F-04 的最终合同候选。
3. `WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX_R03.md`：同步新增 F-03/F-04 验收测试矩阵（仍 `NOT_EXECUTED`）。
4. `CHANGE_LOG_R03.md`：相对 R02 提交 `c577478...` 的窄范围变更记录。
5. `REVIEW_REQUEST.md`（本文件）。
6. `SHA256SUMS.txt` / `SHA256SUMS_VERIFICATION.txt`（交付目录哈希与复算记录）。

## 2. 复核重点

### 2.1 F-03：`include_history` 调用方隔离

- 是否明确 **Admin BFF 必须使用独立、可识别的服务端 Client 身份**；前台 BFF 不得复用该身份。
- 是否明确权限只依据**签名验证后的 Token Client 身份 + 服务端 allowlist**，不接受请求参数、浏览器角色、前端声明或自报调用方名称。
- 是否明确**共用 Client 身份时无法区分前后台历史权限，不得以“实际调用主体相同”或“不为了形式增加 Client”为由保留当前历史授权规则**，必须重新设计授权边界；在此之前 fail-closed。
- 错误语义是否清楚：前台或非 Admin 调用 `include_history=true` 返回 403(b) `FORBIDDEN`（无 challenge）；Token 缺可验证 Client 身份 claim/Token 无效返回 401 `INVALID_TOKEN`；伪造参数/角色/自报身份不提权。
- 是否明确不授权 Keycloak/Client 配置变更。

### 2.2 F-04：128-bit Crockford Base32 规范编码

- 是否明确 128-bit 无符号整数、26 位固定宽度、MSB-first、130-bit 高位补 2 个零、首字符只能 `0`～`7`。
- 正则是否为 `^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`；字符集是否为大写 Crockford Base32（排除 I/L/O/U）。
- 是否拒绝小写、别名/替代解释、省略前导零、长度非 26、首字符超出 128-bit 范围的字符串；是否不做归一化。
- 边界向量是否正确：`v=0` → `prd_` + 26 个 `0`；`v=2^128-1` → `prd_7` + 25 个 `Z`。
- API-02/03 路径校验是否同步使用该规范编码；验收矩阵是否加入对应非法首字符/非法编码测试。

### 2.3 范围与状态边界

- 是否仅修订 F-03/F-04 相关合同文本与验收矩阵；是否未改变 D-01～D-14 已有裁定、C-01/C-02、F-01/F-02、API-01～04 范围、D-03 投影原则、D-05 关联规则和 v4 `product.read` 隔离。
- 是否仍为 `NOT_FROZEN`；API v1 合同冻结、WO-03 实施、数据库/OAuth/Keycloak/Scope/源码/部署/业务源仓库 Push 是否仍 `NOT_GRANTED`/`PROPOSED_NOT_APPROVED`。
- 是否未修改旧 R02 提交 `c577478...`、旧 WO-03 合同准备提交 `4b1d80a...`、WO-02 提交 `522ea06f...` 或业务源仓库。

## 3. 固定输入基线

| 对象 | 基线 |
|---|---|
| WO-02 审核包 | `review/20261230-wo-morrishk-dsbit-integration-contract-security-01` @ `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；`OWNER_ACCEPTED_WITH_DISCLOSURE` |
| WO-03 合同准备审核包 | `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01` @ `4b1d80a49f2b0120a50da85ac92b41d81d87df1d`；`PASS_WITH_DISCLOSURE` |
| WO-03 最终合同候选 R02 | `review/20261230-wo-morrishk-dsbit-wo03-final-contract-candidate-01` @ `c577478ac4a00edde30fbe6bb45e323029385a1f`；`PASS_WITH_DISCLOSURE`；F-03/F-04 |
| D-01～D-08 / D-02 格式 / D-13 / D-14 | `OWNER_DECIDED`（2026-12-30） |
| Ds Bit | `E:\workspace\.scratch\dsbit-admin-03-dev` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`（clean，未改动） |
| Parser Stage B-1 | `E:\workspace\icpdf-extractor-stage-b1` @ `55852f126d50971c67c42f0c2613ae585217adfd`（clean，未改动） |
| Morrishk foundation | `E:\workspace\独立站\morrishk-site-foundation-wt` @ `058d4c3111a7a7820ddec56d02197d5f1cdfab78`（既有未提交/未跟踪项保留未动） |
| Morrishk rev1 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` @ `0146cee49adb88cf6cff203b5e8629358ea0795`（clean；未合并） |

## 4. 提交方声明与请求结论

- 本次仅形成 F-03/F-04 窄范围合同澄清与验收矩阵；未执行源码、数据库、OAuth/Keycloak、Scope/ACL、投影、Provider、PDF 上传/解析、Candidate/Evidence/QC/Review/Formal 数据或生产变更。
- 未连接真实 PostgreSQL/Keycloak/生产环境；测试矩阵 `NOT_EXECUTED`。
- 请 Reviewer 独立复核并给出 `PASS` / `PASS_WITH_DISCLOSURE` / `FAIL` 结论；如通过，仅表示 F-03/F-04 披露已关闭/可进入 Owner 合同冻结审议，不构成合同冻结、WO-03 启动或任何实施授权。
- 请明确列出仍存在的冻结前修改项、是否满足进入 Owner 冻结合同审议的条件。