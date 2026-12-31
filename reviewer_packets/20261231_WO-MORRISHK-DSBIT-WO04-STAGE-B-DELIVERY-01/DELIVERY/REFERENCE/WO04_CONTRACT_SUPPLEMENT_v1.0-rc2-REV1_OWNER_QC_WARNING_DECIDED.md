WO-04 Business API v1 合同补充 — Owner 决策整合版（QC Warning 方案 A 修订）
工单： WO-MORRISHK-DSBIT-WO03-WO04-LOCAL-IMPLEMENTATION-01
版本： v1.0-rc2-REV1
原版本： v1.0-rc2
日期： 2026-12-31
修订日期： 2026-12-31
修订依据： Owner 正式接受 QC Warning 方案 A（首期 Fail-Closed），状态 OWNER_DECIDED
状态： OWNER_DECIDED / PENDING_CONTRACT_FREEZE
阶段 A： PENDING_OWNER_ACCEPTANCE
阶段 B： NOT_GRANTED
真实数据库、OAuth/Keycloak、联调、部署： NOT_GRANTED
1. 合同范围
本补充定义：
API-05：Parser Run 摘要查询。
API-06：Parser Run 下 Artifact 元数据查询。
Parser Run 历史列表查询。
R03 冻结合同继续负责 API-01～04，本补充不修改 R03 原文，也不改变 API-01～04 的响应和行为。
2. 已确认的 Owner 原则
编号 | 决策 | 状态
OD-01 | 首期 Artifact 只开放元数据，不开放内容、下载或完整性校验 | OWNER_DECIDED
OD-02 | Parser Run 使用独立 opaque 外部 ID，不暴露内部 ar-... | OWNER_DECIDED
OD-03 | Parser Run 历史列表只允许服务端身份已验证的 Admin BFF | OWNER_DECIDED

2026-12-31 追加 Owner 决策：正式接受 QC Warning 方案 A（首期 Fail-Closed），状态 OWNER_DECIDED。具体规则见 §5.3；该决策解决原冻结前核对发现的唯一 QC 警告白名单来源缺口，但不构成完整合同冻结、阶段 A 验收或阶段 B 授权。
3. D-09 Artifact 元数据合同
3.1 首期公开字段白名单
以下字段已经由 Owner 确认：
字段 | 类型及规则
artifact_id | string，不透明外部 ID
artifact_type | 六类封闭枚举
artifact_status | 保留内部三种状态的公开映射
document_id | 既有 opaque Document ID
version_id | 既有 opaque Version ID
parser_run_id | opaque 外部 ID；无关联时按字段空值规则处理
file_size_bytes | integer 或 null
media_type | string 或 null
schema_version | string 或 null
record_count | integer 或 null
created_at | Artifact 登记时间，RFC 3339 UTC
可选值不存在时返回 null，不得伪造、推导或用 0 替代未知值。
不得为了填充响应而新增数据库字段，也不得触发文件存储访问或完整性检查。
3.2 Artifact 类型
首期只允许以下六类：
SOURCE_PDF
DERIVED_PDF
PARSE_JSON
PARSE_PARQUET
QC_REPORT
RUN_MANIFEST
3.3 Artifact 状态映射
内部状态 | 公开 artifact_status
REGISTERED | REGISTERED
NOT_PRODUCED_BY_STAGE_B1 | NOT_PRODUCED_BY_STAGE_B1
NOT_PRODUCED | NOT_PRODUCED
不增加 status_reason，不通过文件存在性、文件大小或哈希自行推导状态。
3.4 明确排除字段及能力
不公开：
file_sha256
manifest_role
file_id
original_filename
source_relpath
source_origin_path
storage_relpath
source_artifact_id
created_by
内部 ORM / 数据库主键
内部错误信息和存储细节
下载 URL、原始文件内容及二进制数据
不提供：
verify 参数
integrity 对象
文件存在性或哈希校验功能
Artifact 内容读取或下载
3.5 版本级 Artifact
Owner 决定：首期不将没有 parser_run_id 关联的版本级 Artifact（例如版本级 SOURCE_PDF）自动纳入 API-06。
API-06 只返回属于指定 Parser Run 且关联一致的 Artifact。
版本级 Artifact 如将来需要开放，应通过独立合同扩展，不在 WO-04 首期增加查询入口。
4. Parser Run 外部 ID
4.1 格式
Owner 确认采用：
pr_ + 32 位小写十六进制随机值。
示例格式：
pr_0123456789abcdef0123456789abcdef
该格式表示 128-bit 随机标识。
4.2 规则
唯一且不可变。
不复用内部 ar-... 或数据库主键。
不接受大小写宽松归一化或别名。
外部 ID 与内部 Parser Run 的映射由服务端维护。
不得在响应、错误、cursor 可读内容中泄露内部 Run ID。
本地合成测试使用测试映射，不提前创建真实数据库表或执行数据库变更。
真实数据库接入阶段再确定映射的持久化方式。
5. API-05 Parser Run 摘要
5.1 路径与权限
GET /parser-runs/{parser_run_id}
所需 Scope：
product.document.read
无请求体，不提供未定义 Query 参数。
5.2 响应字段
字段 | 类型 | 规则
parser_run_id | string | 独立 opaque 外部 ID
document_id | string | 关联 Document ID
version_id | string | 关联 Version ID
run_status | enum | QUEUED、RUNNING、COMPLETED、FAILED
parser_version | string/null | 有明确来源时返回
started_at | string/null | RFC 3339 UTC
finished_at | string/null | RFC 3339 UTC
qc_summary | object/null | 按 5.3 白名单
首期不公开：
requested_mpn
failed_stage
counts
run_dir
run_metadata
原始 error_message
内部路径、数据库主键、Parser commit 或指纹
updated_at
data_version
不得直接序列化内部 ORM / Model。
5.3 QC 摘要
Owner 已于 2026-12-31 正式决定采用方案 A（首期 QC Warning Fail-Closed），状态：OWNER_DECIDED。
响应结构：
{
  "status": "PASS",
  "warning_count": 0,
  "warnings": []
}
规则：
status 只允许有明确来源的 PASS、PASS_WITH_WARNINGS、FAIL；没有值时返回 null。
warnings 首期固定返回 []；不得透传原始 warning 字符串、对象或其他未经批准内容。
不建立首期 warning code / message 展示白名单；不得返回 warning 明细条目。
warning_count 仅在来源可信且 warning 列表确认完整时返回统计值；无法确认来源或列表完整性时返回 null；不得把未知值伪造为 0。
不新增 API 字段，不新增数据库字段，不扩大 API-05 范围。
不得把原始异常或 error_message 直接作为展示文本。
run_status 和 QC 状态必须有可验证的内部来源映射。不得为满足公开枚举而伪造内部状态；无法安全映射时 fail-closed，并按错误合同处理。
6. API-06 Artifact 元数据列表
6.1 路径与权限
GET /parser-runs/{parser_run_id}/artifacts
所需 Scope：
product.artifact.read
6.2 Query 参数
参数 | 规则
artifact_type | 可选，仅允许六类枚举精确匹配
limit | 默认 20，范围 1–50
cursor | opaque cursor
不支持 verify、自定义排序及未定义参数。传入未定义参数返回 400 INVALID_REQUEST。
6.3 关联规则
返回的 Artifact 必须属于指定 Parser Run。
Document / Version 关联必须一致。
API-06 不混入版本级且没有 Run 关联的 Artifact。
关联不一致不得静默返回。
返回字段使用第 3 节冻结的白名单。
对 API-06 返回的 Run 关联 Artifact，parser_run_id 对应路径中的外部 Run ID。
6.4 排序
固定排序：
created_at ASC, artifact_type ASC, artifact_id ASC
不开放客户端自定义排序。
7. Parser Run 历史列表
7.1 路径与权限
GET /document-versions/{version_id}/parser-runs
所需 Scope：
product.document.read
调用方限制：
仅允许服务端身份已验证且列入服务端 allowlist 的 Admin BFF。
普通前台 BFF 调用该历史列表接口，返回 403(b) FORBIDDEN，不带 challenge。
无法证明 Admin BFF 身份时 fail-closed。
7.2 Query 参数
参数 | 规则
limit | 默认 20，范围 1–50
cursor | opaque cursor
run_status | 可选，只允许公开状态枚举精确匹配
不提供其他状态、时间范围、自由文本过滤和自定义排序。
7.3 列表响应字段
每项包含：
parser_run_id
version_id
run_status
parser_version
started_at
finished_at
qc_summary
需要完整摘要时使用 API-05。
7.4 固定排序
started_at DESC NULLS LAST, parser_run_id DESC
必须使用确定性排序，cursor 必须绑定相同排序版本和查询条件。
7.5 历史和归档版本
普通 BFF 通过 API-05 / API-06 只能读取当前有效版本的 Run。
当前有效版本必须满足 version_id == current_version_id、version_state=VALID、is_archived=false。
普通 BFF 对历史或归档版本的 Run 读取返回 403(b)。
Admin BFF 经身份验证和 allowlist 验证后，可读取其有权查看的保留版本历史，包括 ARCHIVED。
Admin 身份不扩大资源可见性，仍必须满足 L6 + SYNCED + CONFIRMED-active 三闸门。
不可见或已解绑的文档，不因 Admin 身份而变得可见。
历史查询不改变当前版本指针，不自动恢复旧版本。
8. 列表 envelope 与分页
API-06 和历史列表统一采用 R03 的 items + page 结构：
{
  "items": [],
  "page": {
    "limit": 20,
    "has_more": false,
    "next_cursor": null
  }
}
规则：
limit 默认 20，范围 1–50。
不返回 total。
cursor 不透明、不可由客户端构造。
cursor 绑定端点、资源 ID、过滤条件和排序版本。
cursor 不得暴露内部数据库主键或内部 Run ID。
cursor 非法、过期或与请求条件不匹配，返回 400 INVALID_REQUEST。
9. 可见性与错误映射
场景 | 行为
malformed ID、非法参数、非法 cursor、未知 Query 参数 | 400 INVALID_REQUEST
缺少凭据 | 401 MISSING_CREDENTIALS
无效凭据 | 401 INVALID_TOKEN
缺少 Scope | 403(a) FORBIDDEN，附 insufficient_scope challenge
资源不存在 | 403(b) FORBIDDEN，无 challenge
对象级不可见 | 403(b) FORBIDDEN，无 challenge
普通 BFF 访问历史列表 | 403(b) FORBIDDEN，无 challenge
普通 BFF 访问历史版本 Run | 403(b) FORBIDDEN，无 challenge
可见父资源下内部关联不一致 | 503 DEPENDENCY_UNAVAILABLE
依赖不可用 | 503 DEPENDENCY_UNAVAILABLE
上游超时 | 504 UPSTREAM_TIMEOUT
路由不存在 | 404 ROUTE_NOT_FOUND
未处理内部异常 | 500 INTERNAL_ERROR
所有错误继续遵循 R03：
使用统一错误 envelope。
包含 correlation_id。
403(a) 与 403(b) 必须可区分。
403(b) 不带 insufficient_scope challenge。
不得通过空数组、计数、cursor 或错误详情泄露不可见资源是否存在。
响应使用 Cache-Control: private, no-store。
10. 审计
只记录必要访问审计：
API 类型。
调用方 Client Identity。
目标外部资源 ID。
请求结果。
correlation_id。
不记录文件内容、Token、Client Secret、内部路径及不必要的完整文件元数据。
不改变现有 S2 审计策略。
11. R-01～R-10 Owner 决策状态
编号 | 决策内容 | 状态
R-01 | Artifact 字段白名单及排除项 | OWNER_DECIDED，已由 D-09 冻结
R-02 | Artifact 三种状态原值映射 | OWNER_DECIDED，已由 D-09 冻结
R-03 | 版本级 SOURCE_PDF 首期不纳入 API-06 | OWNER_DECIDED
R-04 | API-05 最小摘要字段和排除项 | OWNER_DECIDED
R-05 | 三个接口路径及 Scope | OWNER_DECIDED
R-06 | 普通 BFF 当前版本限制、Admin BFF 历史访问 | OWNER_DECIDED
R-07 | items + page 及 cursor 规则 | OWNER_DECIDED
R-08 | 固定排序及 run_status 精确过滤 | OWNER_DECIDED
R-09 | 错误映射及 403(b)/503 边界 | OWNER_DECIDED
R-10 | pr_ + 32 位小写十六进制 ID | OWNER_DECIDED
12. 冻结前必要核对结果
本修订稿已完成 Owner 决策整合及合同一致性复核。原 v1.0-rc2 冻结前核对发现的唯一缺口（QC 警告白名单无既有批准来源）已由 Owner 2026-12-31 接受方案 A 解决；核对结论：COMPLETED_WITH_QC_WARNING_GAP_RESOLVED_BY_OWNER_DECISION。
核对结果：
公开 Parser Run run_status 四值 QUEUED、RUNNING、COMPLETED、FAILED 与现有 ParserRunRecord.run_status 一致。
公开 QC status 三值 PASS、PASS_WITH_WARNINGS、FAIL 及 null 与现有 ParserRunRecord.qc_status 一致。
QC Warning 方案 A：公开 warnings 固定 []；warning_count 仅在来源可信且 warning 列表确认完整时返回统计值，无法确认时返回 null；不建立首期 warning code/message 白名单；不透传原始 warning 内容；不新增 API 或数据库字段。
API-05 / API-06 字段来源、类型、空值与排除字段均有现有模型依据或可由现有只读数据派生，无需新增数据库字段。
R03 的错误 envelope、分页结构（items + page）及 Scope 命名保持一致。
普通 BFF / Admin BFF 版本访问限制可复用现有权限原语；新端点须显式执行版本级检查，确保普通 BFF 不能读取历史或归档版本 Run，Admin 身份不扩大资源可见性。
核对未修改源码、未连接数据库、未执行写操作；核对完成不等于阶段 A 验收，也不等于合同已正式冻结。
如后续发现公开字段无真实来源，不得新增内部业务字段或伪造值，应按本合同的 null / fail-closed 规则处理。
13. 实施与授权状态
事项 | 状态
阶段 A 只读准备检查 | PENDING_OWNER_ACCEPTANCE
R-01～R-10 Owner 决策 | OWNER_DECIDED
QC Warning 方案 A（首期 Fail-Closed） | OWNER_DECIDED（2026-12-31）
WO-04 合同补充正式冻结 | PENDING_CONTRACT_FREEZE（待 Owner 对修订版确认）
阶段 B 本地实现 | NOT_GRANTED
真实 PostgreSQL 接入 | NOT_GRANTED
dsbit_business_read / ACL / Role | NOT_GRANTED
OAuth / Keycloak 修改 | NOT_GRANTED
真实 Business API 联调 | NOT_GRANTED
Push / Merge | NOT_GRANTED
生产部署 | NOT_GRANTED
合同决策完成不等于实施授权。阶段 B 在 Owner 单独授权前不得启动。
文件状态： v1.0-rc2-REV1 / OWNER_DECIDED / PENDING_CONTRACT_FREEZE
适用范围： WO-04 API-05、API-06、Parser Run 历史列表
不改变： R03、S1 授权边界、S2 已验收实现
不授权： 阶段 B、真实数据库、认证修改、联调、Push、Merge、部署
