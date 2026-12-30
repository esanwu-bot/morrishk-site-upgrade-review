# WO-03 Contract Test Acceptance Matrix（合同验收矩阵）

| 字段 | 内容 |
|---|---|
| 文件 | `WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX_R03.md` |
| 日期 | 2026-12-30 |
| 状态 | `CONTRACT_ACCEPTANCE_PLAN / NOT_EXECUTED`；当前未修改代码/数据库/Keycloak，未运行实现测试 |
| 对应合同 | `WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md` §11（内容一致） |
| 授权边界 | Business API v1 合同冻结 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED`；数据库/OAuth/Keycloak/Scope/源码/部署/业务源仓库远程 Push `NOT_GRANTED` |

> 本矩阵仅定义未来 WO-03 实施验收条件；不是已通过测试报告，不得被引用为已实现或已测试证据。实际实施测试须在独立授权后执行并留存证据。

## 1. 标识、字段与范围

| 测试 ID | 场景 | 预期 |
|---|---|---|
| T-KEY-01 | API-02/03 传入合法 D-02 Key（`prd_` + 26 位大写 Crockford Base32） | 通过格式校验；按 opaque 处理 |
| T-KEY-02 | Key 缺少 `prd_`、长度不为 26、出现小写/非 Crockford 字符（如 I/L/O/U） | 400 `INVALID_REQUEST` |
| T-KEY-03 | 合法格式但不存在的 Key | 403(b) `FORBIDDEN`，无 challenge；不泄露存在性 |
| T-KEY-04 | 修改 MPN/品牌后重复读取同一产品 | `product_business_key` 不变；不重新生成 |
| T-KEY-05 | 历史回填/迁移检查 | 回填流程受控、可审计、不可变，不复用 `PartNumber`/`PRD-...`/`uid`/`pbk1`（未来实施测试） |
| T-C01-01 | API-01/02 响应 | 不含 `description`；含 `product_label` 与规范身份字段 |
| T-F01-01 | API-03 `current_version` | 不含 `current_parser_run_id`、`parse_status`、`qc_status` |
| T-F01-02 | API-04 items | 不含 `current_parser_run_id`、`parse_status`、`qc_status` |
| T-F02-01 | API-04 items | 不含 `file_sha256`；不返回其他路径/哈希内部字段 |
| T-SCOPE-01 | 仅持 v4 `product.read` 调 API-01～04 | 403(a) `FORBIDDEN` + `insufficient_scope` challenge |
| T-SCOPE-02 | 以通配/模糊 Scope 授权调用 | 不匹配；403(a)（Scope 精确匹配） |
| T-SCOPE-03 | API-01/02 缺 `product.catalog.read`；API-03/04 缺 `product.document.read` | 403(a) + challenge |
| T-F04-01 | 合法规范编码：`prd_` + 26 位、MSB-first、首字符 `0`～`7`、字符集大写 Crockford Base32 | 通过格式校验；按 opaque 处理 |
| T-F04-02 | 首字符为 `8`/`9`/任意 Crockford 字母（表示值 ≥ 2^128） | 400 `INVALID_REQUEST`，拒绝超出 128-bit 范围 |
| T-F04-03 | 小写、Crockford 别名（I/L/O/U 或替代字符）、省略前导零、长度非 26 | 400 `INVALID_REQUEST`；不做大小写/别名归一化 |
| T-F04-04 | 128-bit 边界向量：随机值 0 编码为 `prd_` + 26 个 `0`；2^128-1 编码为 `prd_7` + 25 个 `Z` | 编码/校验一致；首字符分别为 `0`/`7` |
| T-F04-05 | 同一 128-bit 随机值仅接受唯一 26 位规范编码；非规范变体 | 非规范变体 400；不生成/不接受第二种编码 |
| T-F03-01 | Admin BFF 使用 allowlist 登记、独立可识别的服务端 Client 身份，Token 签名验证通过 | 允许 `include_history=true`，返回历史视图 |
| T-F03-02 | 前台 BFF 使用自己的 Client 身份请求 `include_history=true` | 403(b) `FORBIDDEN`，无 challenge；不泄露历史存在性 |
| T-F03-03 | 前后台共用同一个 Client 身份，或无法证明独立 Admin Client | 不满足历史授权前提；fail-closed，不得授予历史视图；须先重新设计授权边界 |
| T-F03-04 | 请求参数/body 伪造 `caller=admin`、浏览器传入角色或自报调用方名称 | 一律不作为授权依据；权限仍只由签名验证后的 Token Client 身份 + 服务端 allowlist 决定 |
| T-F03-05 | Token 缺少可验证 Client 身份 claim / Token 有效但非 Admin 用途 | 前者 401 `INVALID_TOKEN`；后者 403(b) `FORBIDDEN`（无 challenge） |

## 2. D-13 版本模型

| 测试 ID | 场景 | 预期 |
|---|---|---|
| T-D13-01 | 尝试原地覆盖同一 `version_id` 的内容/SHA-256 | 拒绝/失败关闭；不得覆盖（实现层测试） |
| T-D13-02 | 替换文件 | 创建新 `version_id`；旧版本保留为历史状态；新版本按规则成为当前有效版本 |
| T-D13-03 | 当前版本 `WITHDRAWN` | `current_version_id` 不自动指向旧版本；API-03 `current_version=null`、API-04 默认 `items=[]`；旧版本不自动提升 |
| T-D13-04 | 当前版本 `INVALIDATED` | 与撤回相同：不得作为当前有效来源；不自动提升旧版本 |
| T-D13-05 | 前台 BFF 调 API-04 默认 | 只返回当前有效版本，最多 1 项；无当前有效版本返回 `items=[]` |
| T-D13-06 | 前台 BFF 调 API-04 `include_history=true` | 403(b) `FORBIDDEN`（无 challenge）；不泄露历史存在性 |
| T-D13-07 | Admin BFF 调 API-04 `include_history=true` | 返回保留版本；每项明确 `is_current`、`version_state`、`is_archived`；无物理删除 |
| T-D13-08 | 版本被归档 | `is_archived=true` 且 `version_state` 仍为独立状态（不出现 `version_state=ARCHIVED`）；归档版本不成为当前有效来源 |
| T-D13-09 | 历史记录保留 | 旧版本、Parser Run、Artifact、Review、审计记录仍可追溯（实现/数据层验收） |
| T-D13-10 | 正式来源 pin 合同检查（未来 WO-06） | pin 必须包含 `product_business_key`、`document_id`、`version_id`、`parser_run_id`、Artifact 哈希；WO-03 不因该规则暴露 parser_run_id/Artifact 字段 |

## 3. D-14 错误合同与隐藏存在性

| 测试 ID | 场景 | 预期 |
|---|---|---|
| T-D14-01 | 非法 query/坏 cursor/malformed key/非法 `include_history` | 400 `INVALID_REQUEST`，含 `correlation_id` |
| T-D14-02 | 缺 `Authorization` | 401 `MISSING_CREDENTIALS` |
| T-D14-03 | 无效/过期 token | 401 `INVALID_TOKEN` |
| T-D14-04 | 缺 Scope | 403(a) `FORBIDDEN` + `insufficient_scope` challenge；内部审计记录 scope-insufficient |
| T-D14-05 | 不存在的产品/文档 | 403(b) `FORBIDDEN`，无 challenge；内部审计记录 resource-not-found/不可见 |
| T-D14-06 | 存在但对象级不可见/跨产品越权 | 403(b) `FORBIDDEN`，无 challenge；与不存在响应不可区分；内部审计区分原因 |
| T-D14-07 | 未定义路由 | 404 `ROUTE_NOT_FOUND`；不得用 404 表示资源不存在 |
| T-D14-08 | 内部异常 | 500 `INTERNAL_ERROR`，body 非空、含 `correlation_id`；不含 SQL/路径/堆栈/内部异常 |
| T-D14-09 | 投影/DB 不可用或上游超时 | 503 `DEPENDENCY_UNAVAILABLE` / 504 `UPSTREAM_TIMEOUT`；无 Mock/空列表降级 |
| T-D14-10 | 有状态写冲突与限流 | 首期只读合同不返回 409 `VERSION_CONFLICT`/429；不定义相关写接口 |
| T-AUDIT-01 | 403(a) 与 403(b) 内部审计/测试断言 | 必须可区分原因；对外响应均 `FORBIDDEN` 且 challenge 语义符合 D-14 |

## 4. 通用合同与安全

| 测试 ID | 场景 | 预期 |
|---|---|---|
| T-GEN-01 | 列表分页/排序/游标绑定 | 符合合同 §6.1；无 `total`；非法/变更过滤后的 cursor 400 |
| T-GEN-02 | 响应白名单 | 无内部路径、SQL、内部 `product_id`/`PRD-...`、v4 `uid/pbk1`、Evidence/Candidate/Review/Formal |
| T-GEN-03 | 缓存 | 默认 `Cache-Control: private, no-store`；不缓存 4xx/5xx/隐藏/越权结果 |
| T-GEN-04 | 合成来源语义 | `data_origin`/`synthetic_notice` 原样保留；不改写为真实业务数据 |
| T-GEN-05 | v4 隔离 | v4 `GET /product/read/{document_id}` 字段/错误/Scope 不受影响；`product.read` 不被扩展 |
| T-GEN-06 | 状态边界 | 本审核包不触发任何源码/DB/Keycloak/生产变更（流程检查） |

## 5. 当前未执行声明

- 本矩阵中的所有测试均为**未来 WO-03 实施时**须满足的合同验收条件。
- 当前没有执行任何实现测试；没有连接真实 PostgreSQL、Keycloak 或生产环境；没有修改业务源仓库。
- 本文件不构成合同冻结或实施授权。