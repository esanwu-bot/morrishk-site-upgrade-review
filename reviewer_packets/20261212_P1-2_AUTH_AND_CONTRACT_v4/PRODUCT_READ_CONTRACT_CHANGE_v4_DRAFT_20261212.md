# product.read 契约 v4 变更稿（草案）：新增认证失败 401

> **Owner 已选定（2026-12-12 10:53）**
> - **CC-1 = A**：401 响应体沿用 403 的最小结构 `{error:{code,message,correlation_id}}`。
> - **CC-2 = B**：`error.code` 分两种情况：
>   - 没有携带凭证时为 `MISSING_CREDENTIALS`；
>   - 携带的 Token 无效、过期或被撤销时为 `INVALID_TOKEN`。
>
>   这与 §2.3 挑战头的区分方式一一对应：没有凭证时挑战头不带 error 参数，Token 无效时挑战头带 `error="invalid_token"`。过期不再单独细分。
> - **CC-4 = B**：scope 不足时，403 响应体与 D-28 资源层的 403 完全相同（`code` 固定为 `FORBIDDEN`），只额外加上响应头 `WWW-Authenticate: Bearer error="insufficient_scope"`。之所以不会泄露资源是否存在，前提是 L2 在 L3 之前完成。
>
> 尚待选定：CC-3（挑战头的其他参数）、CC-5（401 是否带 correlation_id）、CC-6（版本号与流程）、CC-7（测试边界）。
> 另外两项随 CC-2 = B 一并待定：两种 code 各自的 `message` 是否用固定常量，以及常量取值。

| 字段 | 内容 |
|---|---|
| 文件编号 | PRODUCT_READ_CONTRACT_CHANGE_v4_DRAFT_20261212 |
| 状态 | `DRAFT — AWAITING_OWNER_SELECTION (CC-1~CC-7)`，然后交 Reviewer 复核 |
| 变更依据 | Owner 决定 P1-2 Q1 = B（2026-12-12 10:51，`OWNER_DECISION_P1-2_Q1_401_403_20261212.md`） |
| 基线 | 契约 v3（review 仓库 `cd120ef`），冻结裁定 `f1626dc` |
| 整理方 | Local Handler（AWS Quick） |
| 性质 | **本文件只是变更草案，属于设计材料**。v3 原文和冻结裁定文件都不改；不构成契约冻结，不授权认证代码实现（Q8 仍待决），不授权 AS、凭证或部署 |

---

## 一、变更范围

| 项目 | v3 | v4 草案 |
|---|---|---|
| 200 成功响应 | 8 个字段 | **不变** |
| 403 响应 | `{error:{code:"FORBIDDEN",message,correlation_id}}` | 结构**不变**；适用范围说明见 §2.2 |
| 401 响应 | 无 | **新增**（§2.1，具体内容待 CC-1~CC-5 选定） |
| `WWW-Authenticate` 头 | 无 | **新增**（§2.3，待 CC-3、CC-4 选定） |
| 500 空响应体 | 不属于契约（2026-12-11 Owner 确认的内部安全处理） | **仍然不属于契约**，不纳入本次变更 |
| 422（框架默认） | 契约未定义 | 不变，不纳入本次变更 |
| `lifecycle_status` | 不在契约中 | 不变 |

**不在本次变更范围内的事项：** Token 签发端点（AS）的契约、Token 形态、TTL、issuer 和 audience 的取值（分别对应 Q2–Q4、Q10）。AS 端点和 RS（product.read）是两份**相互独立**的契约（P1-2 v1.2 第四节不变量 5）。

## 二、草案正文（选项未定处标注〔CC-x〕）

### 2.1 认证失败（401）
**适用情形：** 请求没有携带 Bearer Token；Token 格式错误、无法识别、签名或校验失败、已过期、已撤销、audience 或 issuer 不符；Token 对应的 client 已被禁用。

**状态码：** `401 Unauthorized`

**响应头：** 必须带 `WWW-Authenticate`，格式见 §2.3。

**响应体：** 〔CC-1、CC-2、CC-5〕

**顺序约束（规范性）：** 认证（L1）和 scope 校验（L2）**必须先于**资源查询完成。401 响应的内容和时序**不得**随目标资源是否存在而变化。

### 2.2 授权与资源层拒绝（403）
**适用情形：**
- (a) 已通过认证，但 Token 没有 `product.read` scope；
- (b) D-28 原有的情形：无权限、资源不存在、越权访问。

**状态码：** `403 Forbidden`

**响应体：** 与 v3 §2.2 相同，`code` 固定为 `"FORBIDDEN"`。

**(a) 与 (b) 是否在响应中区分：** 〔CC-4〕

**D-28 范围说明：** D-28 的"一律 403"只适用于授权层和资源层，**不包括**认证失败（Owner 2026-12-12 Q1 = B）。

### 2.3 `WWW-Authenticate` 挑战头
依据 RFC 6750 §3、§3.1。（RFC 原文的引述来自 Reviewer 复核意见，Handler 没有另行抓取原文核对。）
- 没有携带凭证时：`WWW-Authenticate: Bearer`，不带 error 参数（RFC 6750 §3.1 规定，请求没有认证信息时不应包含错误码）。
- 携带了 Token 但无效、过期或已撤销时：`WWW-Authenticate: Bearer error="invalid_token"`
- 其余参数：〔CC-3〕

### 2.4 规范性约束（v3 原有约束与新增约束）
1. 401 和 403 的响应体都**不得**回显 Token、client_secret 或 client_id，也**不得**说明认证失败的具体原因（例如"已过期"或"audience 不符"）。是否把原因放进挑战头，按 CC-3 处理。
2. 认证失败的具体原因，只有在 D-15 审计实现并获得授权以后，才写入受控的内部审计（P1-3）。
3. 只有认证成功之后得到的 client_id 才能当作可信的调用方身份。

## 三、待 Owner 选定事项

### CC-1：401 的响应体结构
| 选项 | 内容 | 影响 |
|---|---|---|
| **A** | 复用 403 的最小结构 `{error:{code,message,correlation_id}}`，只换 code 值 | 客户端只需要一套错误解析；结构统一 |
| B | 不带响应体，只返回状态码和 `WWW-Authenticate` | 最贴近 RFC 6750 的最小形态；排错时只能依靠响应头 |
| C | 采用 RFC 6750 风格的 JSON `{error:"invalid_token"}` | 与 403 的结构不一致，客户端需要两套解析 |

### CC-2：401 的 `error.code` 取值（CC-1 选 A 时适用）
| 选项 | 内容 | 影响 |
|---|---|---|
| **A** | 统一用一个值，例如 `"UNAUTHENTICATED"`，不区分缺失、无效、过期 | 对外暴露的信息最少；需要细分时看挑战头 |
| B | 分别用 `"MISSING_CREDENTIALS"`、`"INVALID_TOKEN"` 两个值 | 与 RFC"缺失时不带 error"的区分方式一致 |
| C | 再细分出 `"TOKEN_EXPIRED"` | 排错最方便；会暴露 Token 曾经有效的信号，与 P1-2 v1.2 第五节对 C2 的分析思路相近 |

另外需要确认：`message` 是否固定为一句常量，例如 "Authentication is required."。

### CC-3：`WWW-Authenticate` 的参数
| 参数 | 选项 |
|---|---|
| `realm` | 带（例如 `realm="dsbit-business-api"`）或不带。注意：realm 的取值和 audience 有关联，但 audience 的正式值属于 Q10，尚未裁定 |
| `error_description` | 带或不带。建议不带，理由是对外信息最少；最终由 Owner 决定 |
| `error_uri` | 带或不带 |
| `scope` | 返回 401 或 403 时是否提示所需的 scope（例如 `scope="product.read"`） |

### CC-4：scope 不足时的 403 是否与 D-28 资源层的 403 区分
| 选项 | 内容 | 影响 |
|---|---|---|
| **A** | 不区分：响应头和响应体都与 D-28 的 403 完全相同 | 完全保持 D-28 防枚举的效果；但不符合 RFC 6750 §3.1 对 `insufficient_scope` 的 SHOULD 建议 |
| B | 只在 scope 不足时加上 `WWW-Authenticate: Bearer error="insufficient_scope"`，响应体不变 | 符合 RFC 建议，Morrishk 能看出是 scope 配置问题；scope 判断在资源查询之前完成（L2 先于 L3），所以**不会泄露资源是否存在** |
| C | 响应体的 code 也区分，例如 `"INSUFFICIENT_SCOPE"` | 区分得最清楚；会改变 v3 中 403 code 固定为 FORBIDDEN 的约束，变更面更大 |

### CC-5：401 是否带 `correlation_id`（CC-1 选 A 时适用）
| 选项 | 内容 |
|---|---|
| **A** | 带，规则与 403 相同，每个请求生成一个；用于和 D-15 审计关联（审计本身尚未实现） |
| B | 不带 |

### CC-6：版本号与变更流程
| 选项 | 内容 |
|---|---|
| **A** | 编号为契约 v4。新建 `PRODUCT_READ_CONTRACT_DRAFT_v4_YYYYMMDD.md`，v3 保留不覆盖；Reviewer 复核通过后，由 Owner 另行作出 v4 冻结裁定 |
| B | 作为 v3 的修订版（v3.1） |

另需注意：冻结裁定 `f1626dc` §四写明，修改契约结构要走正式变更流程。v4 冻结之前，**v3 仍是现行契约**。

### CC-7：测试与实现边界
- 本次变更**不包括**任何代码或测试的修改。
- v4 冻结、并且 Q8（认证编码授权）获得批准之后，实现阶段才需要处理以下事项：新增 401 相关测试；现有 403 测试按 §2.2 (a)/(b) 补充 scope 不足的用例；验证"401 的时序和内容与资源是否存在无关"。
- 需要确认：是否在 v4 中写明以上验收要求，还是留到实现阶段的 Prompt 中再写。

**上表中加粗的选项是 Handler 列在第一位的选项，不代表推荐。** 每一项都由 Owner 选定。

## 四、对现有授权和代码的影响
- 现有代码（icpdf-extractor `2a18577`）**不改**。它目前没有接入认证，所以不会返回 401。
- 本草案**不构成**以下任何事项的授权：认证代码实现、AS 实现或部署、凭证签发、client 注册、Token 存储、DDL、数据库连接、迁移、部署、对外暴露、Morrishk 实际调用。
- 存储授权仍然只到阶段 A（`1b1a7aa`）。
- 与 P1-3 的关系：CC-5 和 §2.4 第 2 条引用了 D-15，但审计的设计要等 P1-3 方案。

## 五、后续流程（建议）
1. Owner 选定 CC-1 至 CC-7。
2. Handler 根据选定结果生成 v4 契约草案全文（新文件，v3 不动）。
3. Reviewer 定点复核。
4. Owner 作出 v4 冻结裁定。
5. 再单独讨论 Q8（认证编码授权）以及 Q2–Q5、Q9–Q12。
