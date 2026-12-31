# WO-04 合同补充 v1.0-rc2-REV1 一致性复核报告

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-WO04-LOCAL-IMPLEMENTATION-01` |
| 复核日期 | 2026-12-31（Asia/Shanghai） |
| 复核对象 | `WO04_CONTRACT_SUPPLEMENT_v1.0-rc2-REV1_OWNER_QC_WARNING_DECIDED.md` |
| 复核性质 | 合同一致性复核（执行方只读核对，非独立审核，不代替 Owner 冻结合同确认） |
| 业务源码基线 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04`，HEAD `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`，工作树干净 |
| 复核结论 | `COMPLETED_WITH_QC_WARNING_GAP_RESOLVED_BY_OWNER_DECISION`；修订稿与现有 S2 基线及 R03 一致，可提交 Owner 进行正式冻结合同确认 |
| 合同状态 | 保持 `OWNER_DECIDED / PENDING_CONTRACT_FREEZE`（未写成 `OWNER_FROZEN`） |
| 阶段 A | `PENDING_OWNER_ACCEPTANCE` |
| 阶段 B 及真实数据库/OAuth/Keycloak/联调/Push/Merge/部署 | 均 `NOT_GRANTED` |

## 1. Owner 决策写入核对

| 核对项 | 结果 | 说明 |
|---|---|---|
| QC Warning 方案 A 状态 | PASS | 修订稿 §2、§5.3、§13 均记录 Owner 2026-12-31 正式接受方案 A，状态 `OWNER_DECIDED`。 |
| `warnings` 规则 | PASS | 修订稿明确首期固定返回 `[]`，不透传原始 warning 字符串/对象或未经批准内容。 |
| `warning_count` 规则 | PASS | 仅在来源可信且 warning 列表确认完整时返回统计值；无法确认时返回 `null`，不得伪造为 `0`。 |
| API/字段范围 | PASS | 未新增 API 字段或数据库字段，未扩大 API-05 范围。 |
| 警告白名单 | PASS | 明确不建立首期 warning code / message 展示白名单，不返回 warning 明细条目。 |
| 原唯一缺口 | CLOSED_BY_OWNER_DECISION | 原 v1.0-rc2 冻结前核对发现的 QC 警告白名单来源缺口，已由方案 A 的 fail-closed 规则解决；无需新增内部业务字段或伪造状态。 |

## 2. 与现有代码及 R03 基线的一致性核对

| 核对项 | 结果 | 依据 |
|---|---|---|
| `run_status` 四值映射 | PASS | `ParserRunRecord.run_status` 为 `QUEUED / RUNNING / COMPLETED / FAILED`（`models.py:425`），与修订稿 §5.2、§7.2 一致。 |
| QC `status` 三值及空值 | PASS | `ParserRunRecord.qc_status` 为 `PASS / PASS_WITH_WARNINGS / FAIL \| None`（`models.py:427`），与修订稿 §5.3 一致。 |
| 内部原始 `warnings` 仅内部使用 | PASS | 内部仍保留 `warnings: list[Any]`（`models.py:445`）；修订稿要求公开 `warnings` 固定 `[]`，不直接序列化原始列表。 |
| `warning_count` 来源与完整性约束 | PASS | 现有实现存在可信的 `warnings` 列表及 qc_report 一致性校验（`parser_run_plan.py`、`stage_b1.py`），无独立 `warning_count` 列；修订稿允许可信完整时统计、否则 `null`，无需新增字段。实现时须严格遵守完整性判定，不能把默认空列表一概当作已确认完整。 |
| API-05/API-06 字段与排除项 | PASS | 字段来源、类型、空值及排除字段沿用 v1.0-rc2 核对结果；无新增字段；`document_id` 可由现有 `DocumentRecord.versions` 按 `version_id` 只读派生。 |
| Artifact 类型/状态及版本级 Artifact | PASS | 六类 Artifact 枚举与三值状态映射仍与 `DocumentArtifact` 一致；版本级无 Run 关联 Artifact 不纳入 API-06。 |
| R03 错误 envelope / 分页 / Scope | PASS | `business_read/errors.py`、`PageMetaDTO`（`items + page`）及 `product.document.read` / `product.artifact.read` 命名与修订稿一致；403(a)/403(b)、`correlation_id`、`Cache-Control: private, no-store` 保持不变。 |
| 普通 BFF / Admin BFF 版本访问限制 | PASS | 可复用现有 `_is_admin_bff`（isolation + 服务端身份 + allowlist）与三闸门可见性检查；修订稿未放宽历史列表限制，仍要求新端点显式执行版本级检查。 |
| 数据库与源码边界 | PASS | 本次复核仅只读检查；业务源码基线仍为 `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`，工作树干净；未新增字段、未连接数据库、未运行写操作。 |

## 3. 状态边界复核

- 修订稿仍为 **冻结候选**，文件状态为 `v1.0-rc2-REV1 / OWNER_DECIDED / PENDING_CONTRACT_FREEZE`，未提前标记 `OWNER_FROZEN`。
- 阶段 A 保持 `PENDING_OWNER_ACCEPTANCE`，不因 Owner 接受方案 A 或一致性复核完成而自动验收。
- 阶段 B、真实数据库、OAuth/Keycloak、真实 API 联调、Push/Merge、部署均保持 `NOT_GRANTED`；本次接受不构成任何真实环境实施授权。
- 下一步仅需 Owner 对修订版进行正式冻结合同确认；在此之前不启动阶段 B。
