# product.read 最小读取契约 v4（草案）

| 字段 | 内容 |
|---|---|
| 文档性质 | **契约草案**，在 v3 基础上新增认证失败 401 和 `WWW-Authenticate` 挑战头 |
| 基线 | v3（review 仓库 `cd120ef`，冻结裁定 `f1626dc`）。**v3 保留原样，不覆盖** |
| 变更依据 | Owner 决定 P1-2 Q1 = B（2026-12-12 10:51）；CC-1 = A、CC-2 = B、CC-4 = B（10:53）；CC-3 = 带 realm 和 error_description、CC-5 = 带 correlation_id 且 message 为固定常量、CC-6 = v4（10:54） |
| 状态 | `CONTRACT_FROZEN`（Owner 2026-12-12 11:11 裁定，见 `OWNER_DECISION_PRODUCT_READ_CONTRACT_v4_FREEZE_20261212.md`） |
| 创建 | 2026-12-12，Local Handler（AWS Quick）整理 |
| 修订 | v4-r4（2026-12-12 11:11）：§2.6 表格第一行、AC-1 措辞、AC-5(i) 引用范围。v4-r3（2026-12-12 11:08）：替换 §2.4 中的 P-2 占位符；§5 改写 Q10 的表述；明确没有 Authorization 头时的判定顺序；§3-1 覆盖 400；补充 RFC 分类口径说明；§2.7 措辞调整；AC-10 补充表单体情形。v4-r2（2026-12-12 11:03）：区分 400 语法错误与 401 Token 值无效；表单体与查询参数分开说明；§3-1 补引 §2.7；`error` 纳入固定常量；AC-2/7/11 调整。v4-r1（2026-12-12），按 Reviewer 定点复核意见修订：AC 与 correlation_id 冲突、403(b) 边界、编码转义、AC-9～AC-12、P-1 表述 |
| 待决项 | **本契约范围内的待决项：无**。Q10c（issuer）、Q10d（Token 校验方式）属于契约之外的上游决策，仍为 OPEN。P-1 已由 Owner 于 2026-12-12 11:05 决定，realm = `dsbit-business-api`。P-4 已由 Owner 于 2026-12-12 10:59 选定为 A：返回 400 + `invalid_request`。P-5 已由 Owner 于 2026-12-12 11:01 确认：400 响应体沿用最小结构（§2.7）。P-2、P-3 已由 Owner 于 2026-12-12 10:56 选定：error_description 为固定常量；验收要求写入正文 §4 |

> **效力说明**：v4 冻结之前，**现行契约仍然是 v3**。本草案**不构成**契约冻结，**不授权**认证代码实现（Q8 待决），也不授权 AS、凭证、存储、部署或 Morrishk 实际调用。

---

## 一、相对 v3 的变更摘要

| 项 | v3 | v4 |
|---|---|---|
| 200 | 8 个字段 | **不变** |
| 403 | `{error:{code:"FORBIDDEN",message,correlation_id}}` | 结构**不变**。适用范围写明为授权层和资源层（§2.3）；scope 不足时另加挑战头 |
| 401 | 无 | **新增**（§2.2） |
| 400 | 无 | **新增**（§2.7，仅用于认证请求格式错误，P-4 = A） |
| `WWW-Authenticate` | 无 | **新增**（§2.4） |
| 500 空体 / 422 / `lifecycle_status` | 不在契约内 | 仍不在契约内 |

## 二、响应结构

### 2.1 成功响应（200）
与 v3 §2.1 **完全相同**，这里不重复列出。

### 2.2 认证失败（401）
**适用情形**
- 请求**没有携带任何认证信息**，或者只使用了非 Bearer 认证方案，返回 401 `MISSING_CREDENTIALS`。如果请求通过本 RS 不支持的查询参数或表单体方式传递 Token，则**按 §2.6 返回 400 `INVALID_REQUEST`**，不归入本项。
- 携带了 Bearer 凭证，**语法符合 RFC 6750 §2.1**（`Bearer` 后有一个或多个空格，再跟非空的 `b64token`），但 Token 值无效：无法识别、签名或校验失败、已过期、已撤销、audience 或 issuer 不符，或者 Token 对应的 client 已被禁用。
- **凭证语法本身不正确的**（缺少 Token、含有 `b64token` 不允许的字符等）**不在本节范围**，按 §2.6 和 §2.7 返回 400。这是本项目为了确定响应边界所做的分类：RFC 6750 的 `invalid_token` 含义里包含 malformed，但本契约把请求层面的语法错误划给 `invalid_request`。本契约将 Bearer 凭证语法不符合 §2.1 的请求归类为 `invalid_request`，优先按本项目定义的请求格式检查处理。这是本 RS 的错误分类策略，**不表示** RFC 6750 对 malformed token 的一般分类有所改变。

**响应体**（与 403 的最小结构相同，CC-1 = A）
```json
{
  "error": {
    "code": "MISSING_CREDENTIALS | INVALID_TOKEN",
    "message": "<固定常量，见下表>",
    "correlation_id": "corr-example-001"
  }
}
```

| 情形 | `error.code` | `error.message`（固定常量，CC-5） |
|---|---|---|
| 没有携带凭证 | `MISSING_CREDENTIALS` | `"Authentication credentials are required."` |
| Token 无效、过期、撤销等（**不细分**，CC-2 = B） | `INVALID_TOKEN` | `"The access token is invalid."` |

- `correlation_id`：生成规则与 403 相同，每个请求生成一个（CC-5）。
- 响应头：必须带 `WWW-Authenticate`（§2.4）。

### 2.3 授权与资源层拒绝（403）
**适用情形**
- (a) 已通过认证，但 Token 没有 `product.read` scope；
- (b) **已通过 L1 认证和 L2 `product.read` scope 校验之后**，在资源层被拒绝：D-28 原有的情形，包括无权限、资源不存在、越权访问。

**边界（v4-r1）**：凡是因为 Token 缺少路由所需 scope 而拒绝的，一律归入 (a)，不得归入 (b)。(b) 只用于 L3 资源层的拒绝。

**响应体**：与 v3 §2.2 **完全相同**，`code` 固定为 `"FORBIDDEN"`。(a) 和 (b) 的响应体**没有区别**。

**响应头**：只有 (a) 会带 `WWW-Authenticate`（§2.4，CC-4 = B）；(b) 不带。

**D-28 范围**：D-28 的"一律 403"只适用于授权层和资源层，**不包括**认证失败（Q1 = B）。

### 2.4 `WWW-Authenticate` 挑战头（RFC 6750 §3 / §3.1）

| 情形 | 响应头取值 |
|---|---|
| 400，认证请求格式错误 | `Bearer realm="dsbit-business-api", error="invalid_request", error_description="The authentication request is malformed."` |
| 401，没有携带凭证 | `Bearer realm="dsbit-business-api"` |
| 401，Token 无效 | `Bearer realm="dsbit-business-api", error="invalid_token", error_description="The access token is invalid."` |
| 403 (a)，scope 不足 | `Bearer realm="dsbit-business-api", error="insufficient_scope", error_description="The access token lacks the required scope.", scope="product.read"` |
| 403 (b)，已通过 L1、L2 之后的资源层拒绝（D-28） | **不带** |

- **realm**（P-1，Owner 2026-12-12 11:05 决定 Q10a = A）：固定为 `dsbit-business-api`，所有挑战头统一使用这个值。它满足 §2.5 的要求（可打印 ASCII，不含 `"` 和 `\`）。audience 也定为同一个值（Q10b = A），这是本项目的设计决定，不是 RFC 强制要求的对应关系。Q10b 只确定 audience 标识，**不代表** product.read 或 evidence.read 的权限已经授予。issuer（Q10c）和 Token 校验方式（Q10d）仍为 OPEN。
- **error_description**（CC-3，P-2 已由 Owner 确认为固定常量）：
  - invalid_token：`"The access token is invalid."`
  - insufficient_scope：`"The access token lacks the required scope."`
  
  **不得**根据具体原因（过期、audience 不符等）改变内容。
- 没有携带凭证时，挑战头**不带** `error` 和 `error_description`（RFC 6750 §3.1）。
- 不带 `error_uri`。
- `scope="product.read"` 只在 403 (a) 中出现。它指的是路由需要的 scope，属于公开信息。

> 以上 RFC 6750 的引述来自 Reviewer 的复核意见，Handler 没有另外抓取 RFC 原文核对。

### 2.5 挑战头参数的生成与编码（v4-r1，规范性）
- `realm`、`error`、`error_description`、`scope` **全部**来自**服务端固定常量**，不得拼接任何请求输入或外部输入。`error` 只能取 `invalid_request`、`invalid_token`、`insufficient_scope` 三个值之一。
- 每个参数还要分别满足 RFC 6750 §3 对它的字符限制（`error`、`error_description`、`scope` 各有各的限制），不能只用下面那条笼统的 ASCII 规则代替。现有的固定常量（含 `product.read`）都已满足这些限制。
- 参数值按 RFC 9110 的 `quoted-string` 语法输出。固定常量的字符只能来自可打印 ASCII（%x20–7E），并且**不包含**双引号 `"` 和反斜杠 `\`。如果以后需要放宽这一点，必须改为正确转义，并通过契约变更处理。
- 同一个 challenge 中，`realm`、`error`、`error_description`、`scope` 每个参数**最多出现一次**。
- 响应头中**不得**出现 CR、LF 或其他控制字符。
- 每个响应最多带一个 `WWW-Authenticate` 头，里面只有一个 Bearer challenge。

### 2.6 认证请求格式边界（v4-r1）

**判定顺序（v4-r3）**：请求没有 Authorization 头时，先检查是否通过查询参数或表单体传了 Token。如果传了，按不支持的传输方式返回 400；如果没有任何认证信息，返回 401 `MISSING_CREDENTIALS`。
| 请求形态 | 处理 |
|---|---|
| 没有 `Authorization` 头，且没有通过 URI 查询参数或表单体传递 Token | 401 `MISSING_CREDENTIALS`（§2.2）。如果通过查询参数或表单体传递了 Token，则按下面对应行返回 400 |
| `Authorization` 使用非 Bearer 方案（例如 `Basic …`） | 401 `MISSING_CREDENTIALS`，挑战头不带 error（按"没有可用的 Bearer 认证信息"处理） |
| Bearer 凭证语法错误：`Authorization: Bearer`（后面没有 Token）、`Authorization: Bearer `（后面只有空白）、Token 含 `b64token` 不允许的字符 | **400 `INVALID_REQUEST`**（§2.7） |
| 有多个 `Authorization` 字段、一个请求里带多个 Bearer 凭证，或者用多种方式同时传 token（例如同时放在头部和查询参数里） | **400 `INVALID_REQUEST`**（§2.7）。必须拒绝，不得从中挑一个使用，也不得按解析顺序决定以谁的身份认证 |
| 只通过 URI 查询参数传 Token（RFC 6750 §2.3） | **400 `INVALID_REQUEST`**（§2.7）。本 RS 不支持这种方式（RFC 本身也不推荐） |
| 只通过 `application/x-www-form-urlencoded` 表单体传 Token（RFC 6750 §2.2） | **400 `INVALID_REQUEST`**（§2.7）。**本 RS 不支持这种方式**。RFC 6750 规定 RS 可以选择是否支持（MAY），**并没有禁止**表单体方式；这里的 400 只是本 RS 的传输方式限制 |

**本 RS 只支持 Authorization 头方式。**

**P-4 = A（Owner 2026-12-12 10:59）**：上表中标为 400 的请求情形一律返回 400 `invalid_request`。重复参数、多种传递方式并用这两类属于 RFC 6750 §3.1 的 `invalid_request`；Bearer 语法错误、不支持的传输方式按本 RS 的分类策略处理（见 §2.2 说明）。

### 2.7 认证请求格式错误（400，v4-r1 新增）
**适用情形**：只限 §2.6 中标为 400 的请求情形。**不用于**业务参数校验（422 仍是框架默认行为，不在本契约范围内）。

**状态码**：`400 Bad Request`

**响应体**（P-5，Owner 已于 2026-12-12 11:01 确认）：沿用最小结构。
```json
{"error": {"code": "INVALID_REQUEST", "message": "The authentication request is malformed.", "correlation_id": "corr-example-001"}}
```
- `code` 固定为 `INVALID_REQUEST`，不按具体是哪种格式错误再细分。
- `message` 是固定常量。
- `correlation_id` 的规则与 401、403 相同。

**响应头**：`Bearer realm="dsbit-business-api", error="invalid_request", error_description="The authentication request is malformed."`（固定常量，遵守 §2.5）

**校验顺序**：400 的判定属于 L1 之前的请求格式检查，同样**先于**资源查询。它的结果不得随资源是否存在而变化（AC-5 适用）。

## 三、规范性约束

1. **响应最小化**：400、401 和 403 的响应体与响应头，都**不得**回显 Token、client_secret 或 client_id，也**不得**透露认证失败的具体原因。`code` 和 `error_description` 只能按 §2.2、§2.4、§2.7 中固定的类别和常量取值。
2. **校验顺序**：认证（L1）和 scope 校验（L2）**必须先于**资源查询完成。401 和 403 (a) 的内容和响应时序，**不得**随目标资源是否存在而变化。
3. **可信调用方**：只有认证成功后得到的 client_id，才能当作可信的调用方身份。
4. **审计**：认证和授权失败的具体原因，只能在 D-15 审计实现并获得授权之后，写入受控的内部审计（P1-3）。本契约**不规定**审计的实现。
5. **范围**：Token 签发端点（AS）的契约**不属于**本契约，它是另一份独立契约。
6. 字段级的身份约束（uid/pbk1 null-unless-CONFIRMED 等）、D-21 唯一性备注、document_version 的 null 语义，都与 v3 第三节、第四节**完全相同**。

## 四、验收要求（规范性，P-3 = 写入正文）
本契约本身不包含代码或测试修改。**v4 冻结、并且 Q8 获得批准之后**，实现必须通过以下验收（均以真实 HTTP 响应为准）：
**比较口径（v4-r1）**：下文所说的"相同"，指的是 HTTP 状态码、**应用层响应体中除 `correlation_id` 以外的全部字段**，以及 `WWW-Authenticate` 头的值。`Date` 等传输层字段和每个请求都会变化的字段，不在比较范围内。

- **AC-1**：没有携带任何认证信息（没有 Authorization 头，也没有通过查询参数或表单体传 Token）时，返回 401，`code = MISSING_CREDENTIALS`，message 为固定常量；挑战头为 `Bearer realm="dsbit-business-api"`，不带 `error` 和 `error_description`。
- **AC-2**：凭证**语法有效**，但 Token 值无效（未知、签名错误、过期、撤销、audience 或 issuer 不符、client 被禁用），以上各种原因一律返回 401，`code = INVALID_TOKEN`，不同原因之间按比较口径**完全相同**。实现上，这些原因必须进入**同一个对外错误映射分支**，使用**同一套响应构造逻辑**。内部日志和受控审计可以记录不同的原因，但不得影响对外响应。语法错误的情形由 AC-9 覆盖，本条不含。
- **AC-3**：已认证，但缺少 `product.read` scope 时，返回 403，`code = FORBIDDEN`；挑战头带 `error="insufficient_scope"` 和 `scope="product.read"`。
- **AC-4**：已认证并具备 scope，但资源不存在、或在资源层被拒绝时，返回 403(b)。两种情况的响应体与 AC-3 相同（按比较口径），并且**都不带**挑战头。
- **AC-5**：防枚举。
  - (i) 对 AC-1、AC-2、AC-3、AC-9、AC-10 覆盖的所有请求情形，目标 document_id 无论存在还是不存在，按比较口径得到的响应结果都应相同；L1 或 L2 失败时，repository 不得被调用。
  - (ii) 已认证并具备 scope 的调用方，对"资源不存在"和"资源层拒绝"得到的 403(b) 按比较口径完全相同。
- **AC-6**：400、401、403 的响应体、响应头中，不得出现 Token、client_secret、client_id，也不得出现具体的失败原因文字。
- **AC-7**：每个 400、401、403 响应的 `correlation_id` 都不能为空；每个请求都要独立生成 `correlation_id`；测试至少要验证连续发出的请求不会复用同一个值。本条不要求数学意义上的全局唯一。
- **AC-8**：200 响应和身份约束的原有测试（包括输出边界重校验）全部继续通过。
- **AC-9**：认证方案边界。覆盖以下情形：没有 Authorization 头、使用 `Basic` 方案，这两种断言为 401 `MISSING_CREDENTIALS`；`Bearer` 后为空、`Bearer` 后带非法字符，这两种断言为 400 `INVALID_REQUEST`。
- **AC-10**：重复或冲突凭证。覆盖以下情形，一律断言为 400 `INVALID_REQUEST`，并且都必须被拒绝：多个 Authorization 头、一个头里带多个 Bearer、头部和查询参数同时传 token、只用查询参数传 token、只通过 `application/x-www-form-urlencoded` 表单体传 token、Authorization 头和表单体同时传 token。
- **AC-11**：挑战头安全生成。断言挑战头里只有一个 Bearer challenge；没有重复参数；没有 CR、LF 等控制字符；参数值与 §2.4、§2.5 的固定常量逐字一致；请求输入（例如 document_id 中注入的引号、逗号、CRLF）不会出现在挑战头里；**用解析器对序列化后的完整 `WWW-Authenticate` 值做语法验证**，检查引号闭合、逗号分隔、参数名不重复、参数值符合 RFC 9110 和 RFC 6750 的语法，而不是只检查字符串里有没有 CR/LF。
- **AC-12**：挑战头与错误码的组合，对照下表断言。

| 状态 | code | WWW-Authenticate |
|---|---|---|
| 400 | INVALID_REQUEST | `error="invalid_request"` |
| 401 | MISSING_CREDENTIALS | Bearer + realm，不带 error |
| 401 | INVALID_TOKEN | `error="invalid_token"` |
| 403(a) | FORBIDDEN | `error="insufficient_scope"`，`scope="product.read"` |
| 403(b) | FORBIDDEN | 不带 |

## 五、不变事项
本草案**不构成**以下任何事项：
1. v4 冻结（需要 Reviewer 复核，再由 Owner 单独作出冻结裁定）；
2. 认证代码实现授权（Q8）、AS 实现或部署、凭证签发、client 注册、Token 存储；
3. 关于 TTL、Token 形态、issuer、Token 校验方式的裁定（Q2–Q4、Q10c、Q10d）。audience 标识已由 Owner 决定为 `dsbit-business-api`（Q10b），但这**不代表**任何 scope 已获授予；
4. 存储授权的变化（仍然**只限阶段 A**，`1b1a7aa`）、DDL、数据库连接、迁移、部署、对外暴露、Morrishk 实际调用。

## 六、治理边界

| 项目 | 状态 |
|---|---|
| `product.read` 契约 v3 | `CONTRACT_FROZEN`（现行） |
| `product.read` 契约 v4 | `DRAFT`（本文件） |
| `PRODUCT_READ_API_IMPLEMENTATION` | `AUTHORIZED`（仅限编写 v3 的代码，`8539f81`） |
| 认证实现（Q8） | 未授权 |
| `STORAGE_AUTHORIZATION` | `AUTHORIZED（仅阶段 A）` |
| P1-2 Q1 | `OWNER_DECIDED`（B） |
