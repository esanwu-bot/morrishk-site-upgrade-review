# WO-04 阶段 B 披露与未关闭事项

状态：`COMPLETED_PENDING_OWNER_REVIEW`。以下为随交付保留的披露、实现解释及后续事项，不构成 Owner 验收或扩大授权。

## 1. 披露事项

| 编号 | 披露内容 | 影响/处理 |
|---|---|---|
| D-01 | 全部测试使用 `InMemoryAdminStore` 合成数据与 `LocalSyntheticTokenVerifier` 合成 token；未连接真实 PostgreSQL、OAuth/Keycloak、网络、真实 Artifact 存储或真实 Business API。 | 测试结论仅证明本地合成合同行为，不代表真实数据库/认证/存储/生产集成已验证；真实环境保持 `NOT_GRANTED`。 |
| D-02 | `warning_count` 的“来源可信且列表完整”判定为本地实现规则：仅当 `run_status=COMPLETED`、`qc_status` 为合法显式值、`run_manifest_sha256` 为 64 位十六进制且 `warnings` 为 list 时统计；`PASS_WITH_WARNINGS` 空列表返回 `null`；`PASS` 非空列表返回 `null`；其他（QUEUED/RUNNING/FAILED、无 qc_status、无 manifest、warnings 非 list）返回 `null`。 | 已验收 S2 模型没有独立“warnings 完整性”标记；本实现用 manifest 摘要作为本地可信来源代理，未读取/核验真实 qc_report 文件（未授权）。该规则需 Owner 审阅确认或后续真实来源阶段复核。 |
| D-03 | 当 `ParserRunRecord.qc_status is None` 时，实现返回 `"qc_summary": null`，而不是 `"qc_summary": {"status": null, "warning_count": null, "warnings": []}`。 | 合同 §5.2 允许 `qc_summary` 为 object/null，§5.3 规定 `status` 无值时返回 null；本次选择无 QC 状态时整个摘要对象为 null，避免把不存在的 QC 摘要对象化。该解释随交付披露，待 Owner 审阅；未新增字段或伪造状态。 |
| D-04 | Admin BFF 调用 API-05/API-06 与历史列表时，除文档可见性外还调用 `_resolve_current_version(doc)` 校验当前版本指针结构一致性；指针指向缺失/非 VALID/归档版本时返回 503；`current_version_id=None` 时返回 None 不阻止 Admin 历史读取；普通 BFF 仍要求当前版本满足 VALID、非归档且等于 Run 版本。 | 这是对既有 C-04“当前版本指针异常读取失败关闭 503”与 WO-04 §7.5 Admin 历史访问的保守解释。若 Owner 希望 Admin 历史访问在指针异常时仍可返回，应另行明确调整；当前未更改指针，不自动修复。 |
| D-05 | `ParserRunIdMapping` 为本地内存合成映射，仅注入测试数据；无数据库表、无持久化、无迁移。外部合法格式但无映射返回 403(b)；内部 Run 在历史列表无外部映射时返回 503（不静默丢弃，避免分页/计数泄露或漏项）；非法格式统一 400。 | 符合合同“本地合成测试使用测试映射，不提前创建真实数据库表或执行数据库变更”；真实持久化方案留待真实数据库阶段单独授权。 |
| D-06 | API-06 返回项的 `parser_run_id` 固定为路径外部 Run ID；只返回非空且匹配请求内部 Run 的 Artifact；版本级 `parser_run_id=null` 与他 Run Artifact 排除；匹配 Run 但 document/version 不一致返回 503。 | 落实 Owner 附加约束与合同 §3.5/§6.3；测试含“忽略过滤的模拟 reader”验证服务层仍排除 null/他 Run。 |
| D-07 | API-06 仅要求 `product.artifact.read`，不要求 `product.document.read`；资源可见性仍按文档 active link 与三闸门校验。 | 与合同 §6.1 指定 Scope 一致；普通 BFF 历史/归档版本仍 403(b)，Admin 仍需可见文档。 |
| D-08 | 未新增数据库字段、API 字段或迁移脚本；未修改 `models.py`/`store.py` 等既有文件；Artifact 状态/可选值仅取存储模型值，不访问文件系统或推导。 | 遵守 6 文件边界与“不新增字段、不触发文件存储访问或完整性检查”。 |
| D-09 | 仅执行本地分支提交 `5cd3ed71db34ebcc17698bf24b361baff313acdf`；未 Push 业务源仓库、未 Merge、未部署；本交付包仅生成本地文件，未推送到审核仓库远端分支。 | 业务源仓库 Push/Merge/部署保持 `NOT_GRANTED`；如需将交付包推送审核仓库独立分支或送外部复核，需另行明确指示/授权。 |
| D-10 | 当前状态为 `COMPLETED_PENDING_OWNER_REVIEW`，未登记 Owner 验收；阶段 A 保持 `OWNER_ACCEPTED_WITH_DISCLOSURE`，S1/S2 既有验收结果不变。 | 由 Owner 审阅后决定是否接受及后续授权；不自动启动真实环境或阶段 C。 |
| D-11 | 非 PostgreSQL 测试套件显式 deselect 11 个既有 PostgreSQL 集成测试，未执行；`tests/business_read` 48 passed，非 DB 全量 173 passed。 | 真实数据库未授权，未进行任何真实 DB 验证；11 个测试名见 `COMMANDS_AND_EXIT_CODES.txt`。 |
| D-12 | 测试日志有 1 条既有 `StarletteDeprecationWarning`（FastAPI TestClient 与 httpx 使用方式），非本次实现失败。 | 保留原始 warning，不做无关依赖调整。 |
| D-13 | 运行时对数据库中损坏的 `run_status`/`qc_status`/Artifact 类型或状态枚举做 fail-closed 503 校验；正常 Pydantic 模型字面量约束下测试数据均为合法枚举，未构造非法模型（除异常关联等可构造场景）。 | 属防御性内部一致性检查，不影响合同枚举投影。 |
| D-14 | 真实依赖超时 504 `UPSTREAM_TIMEOUT` 仅复用 S2 错误类型/合同，不在本地合成范围构造真实上游超时；未新增真实网络依赖。 | 合同错误映射保留，真实超时验证留待真实集成阶段。 |

## 2. 待 Owner 审阅/决策事项

1. **阶段 B 验收**：审阅本交付包、6 个新增文件与测试结果，决定是否接受阶段 B（如接受，建议记录为带披露的验收并保留上述 D-01～D-14）。
2. **QC 解释确认（D-02/D-03）**：确认 `warning_count` 的本地可信完整性规则以及 `qc_status=None` 时 `qc_summary=null` 的实现解释是否符合 §5.3 意图；如不符合，需明确修订口径后再做本地修订。
3. **Admin 指针校验解释（D-04）**：确认 Admin 历史读取遇到当前版本指针损坏时返回 503 的保守行为。
4. **后续授权**：真实 PostgreSQL/ACL/Role、真实认证、真实存储/联调、审核仓库远端推送、业务源仓库 Push/Merge、部署等均未授权；需就下一阶段单独明确授权后方可执行。

## 3. 未关闭事项

- 真实数据库映射持久化、真实只读角色/ACL、真实 Artifact 存储访问与完整性验证、真实认证配置、真实 API 联调、生产部署均未实施（`NOT_GRANTED`）。
- 本交付包未推送到 `esanwu-bot/morrishk-site-upgrade-review` 或任何远端分支；仅本地文件交付，等待 Owner 指示。
- 未自行登记 Owner 验收结论；最终验收状态由 Owner 决定。
