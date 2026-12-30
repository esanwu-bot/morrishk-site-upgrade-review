# WO-02 Clarification R01 — Description 来源与 QC warnings 原始/脱敏边界

| 字段 | 内容 |
|---|---|
| 关联工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 文件 | `WO02_CLARIFICATION_R01.md` |
| 日期 | 2026-12-30 |
| 性质 | 依据 `OWNER_DECIDED` D-01～D-08 与 Owner 审核披露要求形成的合同澄清；**仅用于后续 API 合同冻结/WO-03 合同准备，不修改已冻结 WO-02 审核包** |
| 基线 | WO-02 审核提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；D-01～D-08 `OWNER_DECIDED`（2026-12-30） |
| 作用范围 | 统一 WO-02 `03-business-api-contract-draft.md` 的 API-01/02 `description` 字段；统一 `03`/`04`/`05`/`07` 的 QC warnings 语义；WO-04 API-05 设计沿用本澄清 |

> 本文件是 WO-02 已接受设计交付的勘误/澄清补充（R01）。已推送的 WO-02 审核提交及 `DELIVERY/01`～`09` 字节保持不变；下一次合同冻结评审以本澄清为准，但合同冻结本身仍为 `NOT_GRANTED`，需独立评审与 Owner 批准。

## 1. 为什么需要澄清

Owner 对 WO-02 的 `PASS_WITH_DISCLOSURE` 审核确认了两项不阻止接受交付、但须在 API 合同冻结前解决的设计澄清：

1. **Description 来源冲突**：`01-data-ownership-and-authority.md` 已将 Morrishk 本地 `Description` 定义为本地营销描述、Ds Bit `product_label/description` 定义为规范产品元数据，二者不能自动覆盖；但 `03-business-api-contract-draft.md` 的 API-01、API-02 示例仍直接返回同名 `description`，未说明数据域，前台可能将两套 Description 混为一谈。
2. **QC warnings 原始/对外语义不一致**：`03` API-05 示例包含原始 warning message；`04` 要求脱敏 warnings；`05` 要求保留原始 warnings 不得改写/截断；`07` 要求保留 warnings 原始质量事实。需要明确“原始文件层”与“API 对外摘要层”的区别，既不篡改证据，也不泄露内部路径/结构/诊断。

## 2. C-01 修订：Description 字段来源

### 2.1 决策依据

- D-01 `OWNER_DECIDED`：Morrishk 与 Ds Bit 分层数据所有权，显式映射，不自动覆盖、不双向同步。
- Morrishk 本地 `Description` 属于 Morrishk 权威的本地商业/店铺字段；Ds Bit `product_label` / `description` 属于 Ds Bit 规范产品元数据，不得自动写入 Morrishk `Description`。

### 2.2 生效规则（适用于 WO-03 API-01～04 及未来合同）

1. **首期 API-01 `/products` 与 API-02 `/products/{product_business_key}` 移除 `description` 字段。**
   - 响应中不再出现无来源修饰的 `description`。
   - 保留 Ds Bit `product_label`（规范产品标签，字段名明确属于 Ds Bit 产品元数据），以及 `brand`、`mpn`、`identity_status`、`normalizer_version` 等规范身份字段。
2. **Morrishk 本地 `Description` 仍由 Morrishk 本地权威管理与展示**，不通过本 API 同步/覆盖；若前台同一页面展示本地营销描述与 Ds Bit 产品标签，必须区分来源/标签，不得合并为同一字段或静默互相覆盖。
3. **如未来确需对外返回 Ds Bit 描述**，必须使用带来源含义的字段名（如 `dsbit_description` 或 Owner 同意的等价来源限定字段），并通过 v1 合同变更/评审后引入；不得复用通用 `description`。
4. **WO-02 `03` 的旧示例仅作为已冻结历史材料**，其中 `description` 字段以本澄清为 superseded；新合同不能复制旧示例中的模糊字段。
5. **非目标**：不修改 Morrishk 本地表/API 的 `Description` 字段，不改变 Stage 2-C 已验收产品管理功能。

### 2.3 修订后的 API-01/02 字段示例（目标合同示意）

```json
{
  "product_business_key": "prd_...",
  "product_label": "Synthetic product label",
  "brand": "SYN-ABC",
  "mpn": "SYN-ABC-123",
  "normalizer_version": "p2-v1",
  "identity_status": {"brand_status": "CONFIRMED", "mpn_status": "CONFIRMED"},
  "document_count": 2,
  "current_primary_document_id": "doc_...",
  "updated_at": "2026-12-30T08:00:00Z",
  "data_version": "pv:3"
}
```

- 旧 WO-02 示例中的 `"description": null` **删除**。
- 如未来需要返回 Ds Bit 描述，新增字段示例仅作预留：`"dsbit_description": "..."`（不在首期合同冻结前加入；字段名可再由 Owner 最终确认）。
- `product_label` 的语义固定为 **Ds Bit 规范产品标签**，不得在前台显示为 Morrishk 本地营销描述或与其自动合并。

## 3. C-02 修订：QC warnings 两层语义

### 3.1 两层模型

| 层次 | 载体/接口 | 合同要求 | 禁止 |
|---|---|---|---|
| **层 1：原始 QC 证据层** | Ds Bit Parser 输出/内部原始 QC 文件（样本 `eval/qc_report.json`，SHA-256 `49a0c9821d26aad46ed2a04f6037d6042b656e2c046ee6d11162c7c23ae946bf` @ `a97fda1` / Parser Stage B-1 `55852f1`） | **原样保留**，字节不可修改、不得改写/截断 warnings、`PASS_WITH_WARNINGS` 状态不改写为 `PASS`；文件哈希可追溯；作为 Artifact 元数据/校验锚点保存 | 不得因展示需求修改原始文件；不得删除/覆盖原始 warnings；不得伪造 PASS |
| **层 2：Business API 对外摘要层** | 未来 WO-04 `GET /parser-runs/{parser_run_id}`（API-05）的 `qc_summary`；**不是** Parser 已实现接口 | 返回 `status`（`PASS`/`PASS_WITH_WARNINGS`/`FAIL`）、`warning_count`（与原始事实一致）及经批准的 `warnings` 列表；每项仅含稳定 `code` 和经安全处理的展示信息（建议字段 `display_message`，可为 null/省略）；只允许白名单/批准信息 | 不返回原始 warning message 原文字段（尤其含内部路径、目录结构、命令、堆栈、内部 ID/诊断细节）；不隐藏 `PASS_WITH_WARNINGS` 或减少 warning_count；不把原始摘要当已冻结合同 |

### 3.2 对外摘要字段（建议合同）

```json
{
  "qc_summary": {
    "status": "PASS_WITH_WARNINGS",
    "warning_count": 2,
    "warnings": [
      {
        "code": "ROW_GROUP_SKIPPED",
        "display_message": "A row group was skipped because no numeric value-role candidate was found."
      }
    ]
  }
}
```

- `status`：原样反映 `PASS` / `PASS_WITH_WARNINGS` / `FAIL`；
- `warning_count`：与原始 QC 事实一致（样本 2）；
- `warnings[].code`：稳定、可枚举/可审阅的警告码；
- `warnings[].display_message`：服务端经过审核/安全处理的面向展示文案；不得包含文件系统路径、运行目录、SQL、堆栈、内部组件名、未脱敏诊断文本；无法安全展示时可为 `null`，但 `code` 与 `warning_count` 仍保留；
- 原始 warnings 的完整原文仅在内部原始 QC 文件/未来获授权的内容访问中按原样提供；首期不开放 QC 报告内容/Artifact Content。

### 3.3 对 WO-02 文档的具体覆盖关系

| 位置 | 旧表述/问题 | 以本澄清为准 |
|---|---|---|
| `03` API-05 示例 | `warnings` 示例含原始 `message`（如 `"p001-t01/p001-t01-r01 skipped: no_numeric_value_role_candidate"`） | 对外示例改为 `code` + 安全处理后的 `display_message`；不得原样返回内部 row/table 标识或诊断原文；原始文件保留在层 1 |
| `04` §5 日志/审计与 §2 权限矩阵 | 要求脱敏 warnings | 保留脱敏要求，并明确与层 1 原始文件保留并行不矛盾 |
| `05` §4.5/§5 | “API-05 摘要保留 warnings 数量/语义（脱敏路径）”与“原始 warnings 原始保留”表述需分层 | 按本文件 §3.1 两层模型解释：原始文件不改；API 摘要返回批准 code/count/安全展示 |
| `07` 错误/一致性 | 要求 warnings 保留原质量事实 | 原始层事实不改；对外层必须保留 status 与 count，展示信息可脱敏，禁止用脱敏篡改原始文件 |
| `03` API-06 `QC_REPORT` 元数据 | 仅返回元数据与 SHA-256 | 不变；原始文件内容首期不开放（D-09 仍待 WO-04 前明确） |

## 4. 与后续合同/审核的关系

1. 本澄清属于 WO-02 的 R01 补充，**不改变 WO-02 审核提交 `522ea06...` 或冻结审核包哈希**。
2. WO-03 合同准备文件 `WO03_INPUT_BASELINE_AND_API01-04_CONTRACT_DRAFT.md` 已采用 C-01 修订（移除 `description`）；API-05 本次不在 WO-03 范围，其对外 warnings 结构将在 WO-04 合同设计时按 C-02 落地。
3. `D-01`～`D-08` 已 `OWNER_DECIDED`；但 **Business API v1 合同冻结仍为 `NOT_GRANTED`**，需完成 WO-03 合同评审（含未决 D-13/D-14）与 Owner 独立批准；本澄清不构成冻结或实施授权。
4. 未修改任何源码、数据库、OAuth/Keycloak/Scope/ACL、真实数据、Artifact 或 QC 文件；未创建/修改正式参数数据。