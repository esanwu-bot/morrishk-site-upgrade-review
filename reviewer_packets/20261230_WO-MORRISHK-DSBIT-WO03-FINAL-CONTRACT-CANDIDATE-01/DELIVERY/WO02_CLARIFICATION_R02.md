# WO-02 Clarification R02 — Description、QC warnings 与 WO-03 边界

| 字段 | 内容 |
|---|---|
| 关联工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01`（WO-02） |
| 文件 | `WO02_CLARIFICATION_R02.md` |
| 日期 | 2026-12-30 |
| 性质 | 在 R01 基础上补充 F-01/F-02 与 D-02/D-13/D-14 裁定后的合同边界；仅用于 WO-03 最终合同候选审核，不修改已冻结 WO-02 审核包或 WO-03 合同准备审核包 |
| 基线 | WO-02 提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；WO-03 合同准备提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d` |
| 作用范围 | C-01、C-02 保持有效；新增 R02/F-01 边界：WO-03 API-01～04 不返回任何 Parser Run/QC 摘要字段 |

> R01 的 C-01（Description 来源）和 C-02（原始 QC 证据层与 Business API 对外摘要层）继续有效。本 R02 只补充：按照审核发现 F-01，WO-03 API-01～04 不提前暴露 Parser Run 或解析/QC 摘要字段；C-02 的对外摘要结构仅适用于未来 WO-04 API-05。

## 1. C-01 保持：Description 来源

1. 首期 API-01 `GET /products` 和 API-02 `GET /products/{product_business_key}` 不返回无来源的通用 `description`。
2. 保留 Ds Bit 规范字段 `product_label`、`brand`、`mpn`、`normalizer_version`、`identity_status` 等；`product_label` 明确属于 Ds Bit 规范产品标签。
3. Morrishk 本地 `Description` 继续由 Morrishk 本地权威管理/展示；不得与 Ds Bit 字段静默合并或自动覆盖。
4. 未来确需返回 Ds Bit 描述时，必须使用 `dsbit_description` 或等价带来源字段，经 v1 合同变更评审后引入。

## 2. C-02 保持：QC warnings 两层语义

| 层次 | 规则 |
|---|---|
| 原始 QC 证据层 | Ds Bit Parser 原始 QC 文件原样保留、哈希可追溯，不得改写/截断 warnings，不得把 `PASS_WITH_WARNINGS` 改成 `PASS` |
| Business API 对外摘要层 | 仅返回批准的 warning `code`、与原始事实一致的 `warning_count` 和安全处理后的展示信息（如 `display_message`，可为 `null`）；不得返回原始内部 message、路径、目录、SQL、堆栈或诊断细节 |

## 3. R02/F-01 边界：WO-03 不暴露 Parser Run/QC 摘要

1. **WO-03 API-01～04 均不返回 Parser Run ID 或解析/QC 摘要字段。**
2. 具体从 API-03 `current_version` 与 API-04 版本列表响应中移除：
   - `current_parser_run_id`
   - `parse_status`
   - `qc_status`
3. 移除原因：
   - D-06 已将 Parser Run 摘要与六类 Artifact 元数据留给 WO-04；
   - D-04 要求 Parser 内部 ID 不作为 Business API 资源 ID 暴露；
   - 避免 WO-03 合同与未来 WO-04 API-05/06 的字段、Scope 和语义重叠。
4. C-02 的 `qc_summary` 对外结构仅作为未来 WO-04 API-05 的合同输入；本 R02 不在 WO-03 定义 API-05，也不授权其实现。
5. WO-03 仅返回产品、文档、版本的身份与生命周期/状态字段；版本状态以 D-13 的 `version_state` 和独立 `is_archived` 表达，不等同于解析状态或 QC 状态。

## 4. F-02 边界：API-04 不返回 `file_sha256`

1. 首期 API-04 版本列表响应不包含 `file_sha256`。
2. `file_sha256` 仍保留在 Ds Bit 内部版本记录中，作为版本不可变性、完整性和未来正式来源追溯的内部锚点。
3. 首期没有 Artifact Content 下载接口，普通前台调用方拿到文件哈希也无法完成文件完整性校验，因此不通过 WO-03 对外响应提供。
4. 未来如正式来源 pin 或 Artifact 元数据需要对外提供哈希，必须在 WO-04/WO-06 对应合同中另行定义字段、Scope 和访问边界，不得通过 WO-03 草案默认开放。

## 5. 与已冻结提交的关系

- R01 文件 `WO02_CLARIFICATION_R01.md` 及 WO-03 合同准备提交 `4b1d80a...` 中的旧表述（包括 API-03/04 的 `parse_status`/`qc_status`/`current_parser_run_id`、API-04 的 `file_sha256`、以及 D-13/D-14 未决标注）以本 R02 和最终合同候选版为准；旧提交字节保持不变。
- 本 R02 不改变以下状态：Business API v1 合同冻结 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED`；数据库、OAuth/Keycloak/Scope、源码、部署、生产写入和业务源仓库远程 Push 均 `NOT_GRANTED`。