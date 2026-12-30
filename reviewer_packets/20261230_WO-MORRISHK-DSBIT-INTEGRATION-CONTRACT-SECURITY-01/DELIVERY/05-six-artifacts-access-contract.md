# 05 — 六类 PDF 产物访问与追溯合同

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 文件 | `05-six-artifacts-access-contract.md` |
| 日期 | 2026-12-30 |
| 性质 | 产物访问合同草案（`DESIGN_PROPOSAL`）；**首期只开放元数据，不开放内容，不修改文件/数据库** |
| 基线 | Ds Bit `a97fda181a38a502976a3ec544e56c78bbaff1d2`；Parser Stage B-1 `55852f126d50971c67c42f0c2613ae585217adfd`；Handoff-01 `2cda0c6f7b4307488c0cc4e486e29b5881f19694` |

## 1. 现状事实（已核验）

| 事实 | 证据等级 | 证据 |
|---|---|---|
| Admin 产物类型枚举为六类：`SOURCE_PDF`、`DERIVED_PDF`、`PARSE_JSON`、`PARSE_PARQUET`、`QC_REPORT`、`RUN_MANIFEST` | `VERIFIED_FACT` | `admin/src/dsbit_admin/models.py:DocumentArtifact.artifact_type` @ `a97fda1` |
| Artifact 记录含内部字段：`artifact_id`、`artifact_status`、`document_id`、`version_id`、`parser_run_id`、`source_artifact_id`、`original_filename`、`source_relpath`、`source_origin_path`、`storage_relpath`、`file_sha256`、`file_size_bytes`、`media_type`、`schema_version`、`record_count`、`created_by/created_at` | `VERIFIED_FACT` | `models.py` 第 369–401 行 @ `a97fda1` |
| 模型注释明确：`storage_relpath` 与 `source_origin_path` 是内部定位/来源信息，**绝不能由普通 API 响应或 trace 视图返回** | `VERIFIED_FACT` | `models.py` 第 370–374 行 @ `a97fda1` |
| 内部/管理侧已有 trace/verify/content 能力，可做文件存在性/哈希验证与受控内容读取；但**外部 Business API 尚无产物接口** | `VERIFIED_FACT` | `admin/src/dsbit_admin/artifact_storage.py`、`service.py`、`app.py` @ `a97fda1`；Handoff-01 03/05 @ `2cda0c6` |
| 固定样本 Run `ar-20261228T065201-18149555`：根 manifest SHA-256 `f1f31a030da12d31b49743cc175a8ed4c4982f65c53557cbdfe11ff30c98d02c`；根 manifest 列出 23/23 文件哈希与大小匹配；输出目录物理文件 24 个（含根 manifest）；根 manifest 自身不在 artifacts 数组 | `VERIFIED_FACT` | Handoff-01 03 @ `2cda0c6`；样本 manifest @ `a97fda1` |
| 样本产物：1 个 `SOURCE_PDF`（SHA-256 `e0a682d1d883232fa2af8101c222b60e1dd1712100c692934abf72c4dba3d55e`）、15 个 `PARSE_JSON`、2 个 `PARSE_PARQUET`（`candidates.parquet` SHA `cfafa1bd...` 16 rows；`parameters.parquet` SHA `ec921968...` 3 rows）、1 个 `QC_REPORT`（`eval/qc_report.json` SHA `49a0c982...`，`PASS_WITH_WARNINGS` 2 warnings）、根+内部 2 个 `RUN_MANIFEST`（内部 parser manifest SHA `11156c36...`） | `VERIFIED_FACT` | Handoff-01 03/05 @ `2cda0c6`；样本 manifest/QC @ `a97fda1` |
| `DERIVED_PDF` 为 `NOT_PRODUCED`/`NOT_PRODUCED_BY_STAGE_B1` 占位：无文件、无哈希、无大小、无 locator，不得伪造 | `VERIFIED_FACT` | 样本 manifest；Handoff-01 03 @ `2cda0c6` |
| `PASS_WITH_WARNINGS` 必须保留原始 warnings（样本 2 条），不得写成 `PASS` | `VERIFIED_FACT` | 样本 `eval/qc_report.json`；Handoff-01 03/05 @ `2cda0c6` |

## 2. 核心原则（合同级）

1. **元数据 ≠ 文件存在 ≠ 哈希通过**：`artifact_status=REGISTERED` 仅表示登记记录存在；默认元数据 API（`verify=false`）不得声称当前文件存在或哈希通过；需要时以受控验证返回 `integrity.state`（`NOT_CHECKED/VERIFIED/FILE_MISSING/HASH_MISMATCH/NOT_APPLICABLE`），且不返回内部路径。
2. **`NOT_PRODUCED` 是合法状态**：不是异常，也不是生成伪文件/伪哈希的理由；API 返回 `artifact_status=NOT_PRODUCED`、`integrity.state=NOT_APPLICABLE`，其余文件字段为 `null`。
3. **文件存在不代表哈希通过**：存在性检查与 SHA-256 校验必须分开报告；`FILE_MISSING` 与 `HASH_MISMATCH` 不得混为“未验证”。
4. **Metadata 与 Content 权限分离**：首期只开放 `product.artifact.read` 读取元数据；不开放内容下载。未来内容读取必须使用独立 Scope（建议 `product.artifact.content.read`，`NOT_GRANTED`），并在流式返回前验证文件存在+哈希匹配，绝不暴露磁盘/对象存储路径。
5. **不暴露内部路径**：任何外部响应/错误/日志/审计不得包含 `storage_relpath`、`source_relpath`、`source_origin_path`、`original_filename`（若含路径则不可直接返回；如返回文件名须仅 basename 且经白名单）、`run_dir`、`run_manifest_relpath`、`parse_result_relpath`、`qc_report_relpath`、`source_file` 等。
6. **保留原始状态与警告**：`PASS_WITH_WARNINGS` 与 warnings 不得改写/截断为 `PASS`；源 Run/QC 状态是事实层，展示层只能追加标签，不能覆盖。
7. **不自动发布**：产物存在/QC PASS/审核 CONFIRMED 都不等于正式参数；Artifact 合同不提供发布能力。

## 3. 统一元数据字段契约（API-06）

`GET /parser-runs/{parser_run_id}/artifacts`（`product.artifact.read`）返回项字段白名单（`DESIGN_PROPOSAL`；详见 03 §4.6）：

| 字段 | 类型 | 必填/可空 | 说明 |
|---|---|---|---|
| `artifact_id` | string | 必填非空 | Ds Bit 生成的 opaque ID（当前 `ART-...`）；全局唯一、不可变；不编码路径/类型 |
| `artifact_type` | enum | 必填 | 六类之一 |
| `artifact_status` | enum | 必填 | `REGISTERED` / `NOT_PRODUCED` |
| `status_reason` | string/null | 可空 | 如 `NOT_PRODUCED_BY_STAGE_B1`；不得伪造 |
| `mime_type` | string/null | `NOT_PRODUCED` 为 null | 如 `application/pdf`、`application/json`、`application/octet-stream`/Parquet MIME（按存储 media_type） |
| `size_bytes` | integer/null | `NOT_PRODUCED`/未知为 null | 文件字节数；不得由元数据推测 |
| `sha256` | string/null | `NOT_PRODUCED`/未知为 null | 64 位小写 hex；与文件内容哈希，不是路径哈希 |
| `created_at` | string | 必填 | RFC 3339 UTC；登记/创建时间 |
| `manifest_role` | enum/null | 可空 | 仅 `RUN_MANIFEST`：`ROOT`/`INTERNAL`；其余 null |
| `schema_version` | string/null | 可空 | 现有 `schema_version` 白名单透传（如 QC/Parquet schema） |
| `record_count` | integer/null | 可空 | 现有 `record_count`（如 parquet 行数），不得伪算 |
| `integrity` | object | 必填 | `{state, verified_at}`；`state` ∈ `NOT_CHECKED`/`VERIFIED`/`FILE_MISSING`/`HASH_MISMATCH`/`NOT_APPLICABLE`；`verify=false` 默认 `NOT_CHECKED`，`NOT_PRODUCED` 固定 `NOT_APPLICABLE` |

- 不在外部合同中的字段：`file_id`（内部引用）、`source_artifact_id`（内部链）、`original_filename`（可能含路径）、`storage_relpath`、`source_relpath`、`source_origin_path`、`created_by`（内部账号）、任何 `run_dir` 类路径。
- `verify=true`（可选 query）时：对 `REGISTERED` 逐项检查文件存在与哈希；结果通过 `integrity` 表达（200 响应可包含每项结果），并在服务端记录安全审计/告警；不返回内部异常/路径；超时按 07 返回 503/504。该验证不授予内容读取权。

## 4. 六类产物逐项合同

> 所有类型均遵守 §3 统一字段与 §2 原则；下表补充类型特有契约。`source` / `trace` 内部字段仅说明追溯来源，不对外返回。

### 4.1 `SOURCE_PDF`

| 项目 | 合同 |
|---|---|
| 业务含义 | 原始输入 PDF（当前样本 1 个，版本级来源）；与 `DocumentVersion.file_sha256` 及 Run 输入哈希应保持一致 |
| `artifact_id` / 关联 | `ART-...`；关联 `document_id`、`version_id`、`parser_run_id`（通过 Run/Artifact 关系内部校验，外部响应只给 `artifact_id/type` 及所属 Run 上下文） |
| 生成状态 | `REGISTERED`；若源文件缺失/未登记？当前实现 Run 注册之前要求源文件存在；缺失属于完整性错误，不伪造成功 |
| MIME / 大小 / SHA-256 / 时间 | `application/pdf`；实际字节数；64 hex；`created_at` |
| 文件存在性验证 | `verify=false` -> `NOT_CHECKED`；`verify=true` -> 存在且哈希匹配为 `VERIFIED`，缺失 `FILE_MISSING`，不匹配 `HASH_MISMATCH` |
| 受控读取方式 | 首期仅元数据；内容未来独立 Scope 且必须校验；不得返回 `source_origin_path`/原文件系统路径 |
| 访问权限 | `product.artifact.read` 仅元数据；内容需独立权限（NOT_GRANTED） |
| 缺失/校验失败语义 | 元数据可返回状态；任何需要文件的操作遇到缺失/哈希不匹配 -> 失败并告警（07）；不得降级读取其他版本/路径 |

### 4.2 `DERIVED_PDF`

| 项目 | 合同 |
|---|---|
| 业务含义 | 解析派生 PDF；在 Stage B-1 当前固定基线**未生成** |
| `artifact_id` / 关联 | 占位 `ART-...`；仍归属对应 Run，但无源文件/哈希/大小/locator |
| 生成状态 | `NOT_PRODUCED`（`status_reason=NOT_PRODUCED_BY_STAGE_B1` 等）；**合法终态**，不是异常 |
| MIME / 大小 / SHA-256 / 时间 | `null` / `null` / `null` / 登记 `created_at` |
| 文件存在性验证 | `integrity.state=NOT_APPLICABLE`；不得发起文件存在/哈希断言，不得创建空文件伪装 |
| 受控读取方式 | 不提供内容端点；未来若生成，须新 Run/新产物记录并遵循同类型合同 |
| 访问权限 | 元数据同 API-06；无内容可读 |
| 缺失/校验失败语义 | 请求其内容（未来若开放）-> 409 `ARTIFACT_NOT_PRODUCED`；不得以 200 空内容或 0 字节文件响应 |

### 4.3 `PARSE_JSON`

| 项目 | 合同 |
|---|---|
| 业务含义 | 解析中间 JSON（当前样本 15 个，覆盖 raw/parse/domain/evidence 等阶段；由内部相对路径区分，不对外泄露路径） |
| `artifact_id` / 关联 | 多个 `ART-...`，归属同一 Run；每条可带 `schema_version`（如适用） |
| 生成状态 | `REGISTERED`（当前样本 15 条）；失败/未生成的阶段不得登记为成功 |
| MIME / 大小 / SHA-256 / 时间 | `application/json`；实际字节数；64 hex；`created_at` |
| 文件存在性验证 | 同 SOURCE_PDF；`verify=true` 逐文件校验；任一失败在对应 item 显示状态并告警 |
| 受控读取方式 | 首期只返回元数据/哈希；内容可能包含内部字段/路径/证据细节，未来内容读取需独立权限与脱敏策略，不得因元数据权限直接读取 |
| 访问权限 | `product.artifact.read` 仅元数据；内容 NOT_GRANTED |
| 缺失/校验失败语义 | 元数据可反映 `FILE_MISSING`/`HASH_MISMATCH`；内容未来访问失败按 07；不得掩盖为“解析未运行” |

### 4.4 `PARSE_PARQUET`

| 项目 | 合同 |
|---|---|
| 业务含义 | 结构化解析结果表（当前样本 2 个：`candidates.parquet` 16 行、`parameters.parquet` 3 行；内部名不直接作为路径字段暴露） |
| `artifact_id` / 关联 | 多个 `ART-...`；归属 Run；可返回 `record_count` 与 `schema_version`（若内部有） |
| 生成状态 | `REGISTERED`；若未来某表未生成，不得伪造空表，需按实际状态定义/记录 |
| MIME / 大小 / SHA-256 / 时间 | `application/octet-stream` 或 `application/vnd.apache.parquet`（沿用 `media_type` 白名单；本设计推荐 `application/vnd.apache.parquet`，具体值 Owner 可定）；字节数；64 hex；`created_at` |
| 文件存在性验证 | 同前；`verify=true` 可校验存在/哈希；不读取内容做语义验证 |
| 受控读取方式 | 只元数据；内容未来如需读取，必须独立内容 Scope、完整性校验、无路径泄露；Parquet 内容不等同于正式参数 |
| 访问权限 | 元数据 `product.artifact.read`；内容 NOT_GRANTED |
| 缺失/校验失败语义 | 同上；`record_count` 为 null 时不得用 0 填充 |

### 4.5 `QC_REPORT`

| 项目 | 合同 |
|---|---|
| 业务含义 | 质量检查报告文件（当前样本 `eval/qc_report.json`，状态 `PASS_WITH_WARNINGS`，2 warnings） |
| `artifact_id` / 关联 | 单个 `ART-...`；归属 Run；`qc_status/warnings` 摘要另由 API-05 返回（语义保持一致） |
| 生成状态 | `REGISTERED`（Run COMPLETED；若 QC FAIL 报告仍为事实记录，不因 FAIL 而隐藏/伪造 PASS） |
| MIME / 大小 / SHA-256 / 时间 | `application/json`；实际字节数；`49a0c982...`（样本）；`created_at` |
| 文件存在性验证 | 同前；`verify=true` 校验；哈希不一致必须报告 `HASH_MISMATCH` |
| 受控读取方式 | 元数据经 API-06；详细报告内容属 Artifact Content，首期不开放；API-05 摘要必须保留 `PASS_WITH_WARNINGS` 与 warnings 数量/语义（脱敏路径） |
| 访问权限 | 元数据 `product.artifact.read`；详细内容 NOT_GRANTED；不得把报告正文塞进 API-05 |
| 缺失/校验失败语义 | 报告缺失/哈希错不得将其摘要伪造成 PASS；Run 状态保持原记；按 07/告警处理 |

### 4.6 `RUN_MANIFEST`

| 项目 | 合同 |
|---|---|
| 业务含义 | 解析运行清单；当前样本有根 manifest（23/23 文件哈希/大小匹配，根 manifest SHA `f1f31a03...`，自身不在 artifacts 数组）与内部 parser manifest（SHA `11156c36...`）共 2 条 |
| `artifact_id` / 关联 | 可 1..N 条（当前 2 条），归属同一 Run；`manifest_role=ROOT` 标识根 manifest，`manifest_role=INTERNAL` 标识内部 parser manifest；根 manifest 中的自身不在数组的事实不影响 API 元数据条目完整性 |
| 生成状态 | `REGISTERED`；根 manifest 是所有 23 文件校验的锚点，缺失/不匹配是严重完整性失败 |
| MIME / 大小 / SHA-256 / 时间 | `application/json`；实际字节数；64 hex（根 `f1f31a03...`；内部 `11156c36...`）；`created_at` |
| 文件存在性验证 | `verify=true` 单独校验每个 manifest 文件的存在/哈希；根 manifest 存在且哈希匹配**不等于**其列出的每个文件均通过——需逐项校验（`verify=true` 对全部 REGISTERED artifact 项执行） |
| 受控读取方式 | 仅元数据；manifest 内容可能包含相对路径/内部文件名，首期不开放内容；未来内容读取必须脱敏/独立授权，不得返回内部路径 |
| 访问权限 | 元数据 `product.artifact.read`；内容 NOT_GRANTED |
| 缺失/校验失败语义 | 根/内部 manifest 缺失或哈希不一致 -> 完整性告警；不得用另一份 manifest 冒充成功或改写 Run 状态为 PASS |

## 5. 六类产物汇总表（API-06 合同/样例基线）

| Artifact Type | 样本数量/基线 | 样本状态 | MIME（合同建议） | 文件存在性/哈希基线 | 首期 Metadata | 首期 Content | 关键禁止 |
|---|---|---|---|---|---|---|---|
| `SOURCE_PDF` | 1 | `REGISTERED` | `application/pdf` | 根 manifest 23/23 中校验通过；SHA `e0a682d1...` | 可读 | 禁止（NOT_GRANTED） | 不返路径、不返原文件名若含路径 |
| `DERIVED_PDF` | 1 占位 | `NOT_PRODUCED` | null | 无文件/无哈希/无大小 | 可读 | 禁止（无内容） | 不伪造文件/哈希/0 字节；`NOT_APPLICABLE` |
| `PARSE_JSON` | 15 | `REGISTERED` | `application/json` | 23/23 校验通过（具体每项 SHA 见 manifest） | 可读 | 禁止（NOT_GRANTED） | 不返内部相对路径；内容不当作公开摘要 |
| `PARSE_PARQUET` | 2 | `REGISTERED` | 推荐 `application/vnd.apache.parquet`（或沿用 media_type） | 23/23；`candidates` 16 rows / `parameters` 3 rows SHA 见 01 | 可读 | 禁止（NOT_GRANTED） | 不因存在 Parquet 就称正式参数 |
| `QC_REPORT` | 1 | `REGISTERED` | `application/json` | 23/23；SHA `49a0c982...`；`PASS_WITH_WARNINGS` 2 warnings | 可读 | 禁止（NOT_GRANTED） | 不改写 warnings/不伪造 PASS |
| `RUN_MANIFEST` | 2（根+内部） | `REGISTERED` | `application/json` | 根/内部 SHA 见 01；根 23/23 匹配；根自身不在 artifacts 数组 | 可读（`manifest_role` 区分） | 禁止（NOT_GRANTED） | 不返 manifest 相对路径/内部文件名（若含路径） |

> 样本 `23/23` 只证明该固定样本 manifest 列出的文件在核验时哈希/大小匹配，不代表所有历史 PDF、未来 Parser Run 或生产数据自动具备同等完整性；也不代表 Business API 可暴露内容（Handoff-01 保留披露）。

## 6. 内容读取（未来设计边界，首期 NOT_GRANTED）

- 若未来 Owner 批准 `product.artifact.content.read`，建议：
  - 独立端点：`GET /parser-runs/{parser_run_id}/artifacts/{artifact_id}/content`；
  - 认证/Scope：`product.artifact.content.read`，与 metadata 权限完全分离；不得通过 query 参数绕过；
  - 权限顺序：L1 认证 → L2 scope → 对象可见性/跨产品校验 → `artifact_status` 检查（`NOT_PRODUCED` -> 409 `ARTIFACT_NOT_PRODUCED`）→ 文件存在性/哈希校验（缺失/不匹配 -> 失败，不返回内容/不降级其他文件）→ 流式响应；
  - 响应头：`Content-Type` 白名单、`Content-Length`（若可得）、`Content-Disposition: attachment`（安全文件名，不泄露路径）、`Cache-Control: private, no-store`、`X-Content-Type-Options: nosniff`；
  - 不返回：`storage_relpath`、`source_origin_path`、`run_dir`、`X-Accel-Redirect` 指向内部文件路径、原始异常文本、manifest 内容内路径；
  - 审计：记录读取成功/失败、调用方、artifact_id（内部审计脱敏/哈希策略由 Owner 定）；失败告警。
- **当前状态**：该未来设计未实现、未授权；工单明确首期只做设计材料且不得上传/解析 PDF，因此不生成任何内容下载合同义务。

## 7. 错误与审计语义（摘要；完整见 07）

- `ARTIFACT_NOT_PRODUCED`（409）：请求未生成产物的内容/生成状态不合法；元数据请求返回 200 且 `NOT_PRODUCED` 不是错误。
- `ARTIFACT_FILE_MISSING` / `ARTIFACT_HASH_MISMATCH`：仅在要求文件成功读取/验证失败时作为错误（元数据 `verify=true` 按 item 状态报告；内容未来返回 500 `ARTIFACT_INTEGRITY_ERROR` 或经 Owner 决定的语义，不泄露内部路径）；服务端同时触发安全/运维告警。
- `FILE_MISSING`/`HASH_MISMATCH` 的元数据状态由 `verify=true` 显式产生；默认 `verify=false` 的 `NOT_CHECKED` 不允许被前端展示为“已验证”或“文件正常”。
- 禁止事项：不得返回内部存储路径；不得把 `NOT_PRODUCED` 伪造成 `REGISTERED`；不得修改/重写历史 manifest/QC 哈希；不得把 `PASS_WITH_WARNINGS` 改为 `PASS`；不得用样本 23/23 推定其他 Run 完整。

## 8. 参考证据索引

- `admin/src/dsbit_admin/models.py`（`DocumentArtifact` 第 369–401 行，六类枚举、`NOT_PRODUCED_BY_STAGE_B1`、internal locator 注释；`ParserRunRecord` 第 404–434 行；`DocumentRecord.data_origin` 第 352–366 行）@ `a97fda1`
- `admin/src/dsbit_admin/artifact_storage.py`、`service.py`、`app.py` @ `a97fda1`
- 样本 Run 输出目录与 `manifest.json`、`eval/qc_report.json`、`domain/domain_result.json`：`ar-20261228T065201-18149555`（根 manifest SHA `f1f31a03...`，23/23 匹配；内部 manifest `11156c36...`；QC SHA `49a0c982...`）@ `a97fda1` 工作树 + Handoff-01 03/05 @ `2cda0c6`
- Parser Stage B-1 基线 @ `55852f1`

> 本报告不开放任何 Artifact Content 权限，不生成/修改任何文件；所有新增字段、完整性和未来内容合同均需 Owner 批准与独立实现工单。