# WO-03 Contract Candidate Change Log — R03（F-03/F-04 窄范围澄清）

| 字段 | 内容 |
|---|---|
| 文件 | `CHANGE_LOG_R03.md` |
| 日期 | 2026-12-30 |
| 基线 | R02 提交 `c577478ac4a00edde30fbe6bb45e323029385a1f`（分支 `review/20261230-wo-morrishk-dsbit-wo03-final-contract-candidate-01`；审核结论 `PASS_WITH_DISCLOSURE`，披露 F-03/F-04） |
| 性质 | 仅修订 F-03、F-04 合同文本与验收矩阵；不重做 D-01～D-14，不冻结合同，不授权实施 |
| 状态 | API v1 合同冻结 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED`；数据库/OAuth/Keycloak/Scope/ACL/源码/生产写入/部署/业务源仓库 Push `NOT_GRANTED` |

## 1. 变更总览

| 编号 | 来源 | 变更内容 | 影响文件 |
|---|---|---|---|
| R03-01 | 审核披露 F-03 | 强化 `include_history` 调用方隔离：Admin BFF 必须使用独立、可识别的服务端 Client 身份；前台不得复用；只按签名验证后的 Token 身份 + 服务端 allowlist 判定；不相信请求参数、浏览器角色或自报调用方名称；共用 Client 身份时不得保留当前历史授权规则，须重新设计授权边界并 fail-closed | `WO03_CONTRACT_CLARIFICATION_R03.md`、`WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md`、`WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX_R03.md` |
| R03-02 | 审核披露 F-04 | 补充 128-bit Crockford Base32 规范编码：无符号整数、26 位固定宽度、MSB-first、130-bit 高位补 2 个零、首字符仅 `0`～`7`；正则 `^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`；拒绝小写/别名/省略前导零/超 128-bit；增加边界向量与非法首字符测试 | 同上 |

## 2. 逐文件修订明细

### 2.1 新增 `WO03_CONTRACT_CLARIFICATION_R03.md`

- 记录 F-03 的完整调用方隔离规则、403(b)/401 错误语义、与 D-08 的关系。
- 记录 F-04 的规范编码规则、正则、唯一规范编码约束和边界向量。

### 2.2 `WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R02.md` → `WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md`

- 标题/文件字段更新为 R03；替代关系指向 R02 提交 `c577478...`，声明仅按 F-03/F-04 窄范围澄清。
- §0 增加 R03/F-03、R03/F-04 两项说明。
- §1.1 D-02 行增加 F-04 规范编码要求（无符号 128-bit、MSB-first、高位补 2 个零、首字符 `0`～`7`）。
- §1.2 新增 F-03/F-04 澄清摘要。
- §4.3 更新 Admin BFF 历史视图：独立 Client 身份 + 服务端 allowlist；前台不得复用；共用身份须重新设计授权边界。
- §5.3 重写为 F-03 强化规则：
  - 独立 Admin Client；
  - 仅信签名验证后的 Token 身份与服务端 allowlist；
  - 不信任请求参数/浏览器角色/自报身份；
  - 共用 Client 身份 fail-closed，不能用“实际调用主体相同”保留历史授权规则；
  - 缺少可验证 Client 身份 claim/非 Admin 用途的错误语义。
- §6.3 增加 F-03 特别语义（非 Admin 调用 `include_history=true` 为 403(b)；Token 无效/缺 claim 为 401 `INVALID_TOKEN`；不因请求参数提权）。
- API-02 Path 参数校验更新为 `^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`，并写明规范编码/拒绝项；API-03 继续引用 API-02 校验。
- API-04 Query/默认与历史视图/无权访问语义更新为 F-03 独立 Admin Client 规则。
- §11 合同验收矩阵新增 F-04 与 F-03 测试：
  - T-F04-01～T-F04-05：合法编码、首字符超 128-bit、小写/别名/省略前导零、边界向量、唯一规范编码；
  - T-F03-01～T-F03-05：独立 Admin Client 允许历史、前台 403(b)、共用 Client fail-closed、伪造参数/角色/自报身份无效、缺 claim/非 Admin 错误语义。
- §12 冻结前检查清单新增 F-03/F-04 落实项；§13 参考更新为 R02/R03 文件。

### 2.3 `WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX_R02.md` → `WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX_R03.md`

- 更新文件字段和对应合同路径为 R03。
- 新增与最终合同 §11 一致的 T-F04-01～T-F04-05、T-F03-01～T-F03-05 测试行。
- 其余 D-02/D-13/D-14/F-01/F-02 测试保持不变；仍为 `NOT_EXECUTED`。

### 2.4 新增 `REVIEW_REQUEST.md`

- 请求对 R03 窄范围澄清进行独立复核；明确固定基线 R02 `c577478...`、新审核分支、仅 F-03/F-04 变更、状态边界不变。

## 3. 未变更项与状态声明

- D-01～D-08、D-02 最终格式、D-13、D-14 的已有裁定保持；本次仅按 F-04 补充 D-02 的规范编码细节，不改变 `prd_` + 26 位 Crockford Base32 的格式裁定。
- C-01/C-02、F-01/F-02、API-01～04 范围、D-03 投影原则、D-05 关联规则、v4 `product.read` 隔离均不变。
- 旧 R02 提交 `c577478ac4a00edde30fbe6bb45e323029385a1f` 保持不变；旧 WO-03 合同准备提交 `4b1d80a...`、WO-02 提交 `522ea06f...` 保持不变。
- 未修改业务源仓库；未连接真实 DB/Keycloak/生产环境；未执行任何源码/数据库/OAuth/Keycloak/Scope/部署/生产写入操作。
- 状态仍为：Business API v1 合同冻结 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED`；数据库、OAuth/Keycloak/Scope/ACL、源码、生产写入、部署、业务源仓库远程 Push 均 `NOT_GRANTED`。