# WO-04 阶段 B REV1 披露与未关闭事项

状态：`COMPLETED_PENDING_OWNER_REVIEW`。以下为随初次交付保留并修订的披露、实现解释及后续事项，不构成 Owner 验收或扩大授权。

## 1. 披露事项

| 编号 | 披露内容 | 影响/处理 |
|---|---|---|
| D-01 | 全部测试使用 `InMemoryAdminStore` 合成数据与 `LocalSyntheticTokenVerifier` 合成 token；未连接真实 PostgreSQL、OAuth/Keycloak、网络、真实 Artifact 存储或真实 Business API。 | 测试结论仅证明本地合成合同行为，不代表真实数据库/认证/存储/生产集成已验证；真实环境保持 `NOT_GRANTED`。 |
| D-02 | **REV1 已修正**：本地阶段无法证明 warning 来源可信且列表确认完整，因此 `qc_summary.warning_count` 对所有非空 `qc_status` 统一返回 `null`；`warnings` 固定 `[]`。已移除此前以 `run_manifest_sha256`、Run 状态和 `warnings` 列表长度推断统计值的本地规则。 | 按 Owner 复核意见采用最小 fail-closed 修正；不新增字段、不读取/核验真实 QC 文件、不扩展数据库或存储访问、不把未知值伪造为 `0`。仅在真实来源完整性得到验证后才可另行评估开放统计值。 |
| D-03 | 当 `ParserRunRecord.qc_status is None` 时，实现返回 `"qc_summary": null`，而不是 `"qc_summary": {"status": null, "warning_count": null, "warnings": []}`。 | 合同 §5.2 允许 `qc_summary` 为 object/null，§5.3 规定 `status` 无值时返回 null；无 QC 状态时整个摘要对象为 null，未伪造状态或新增字段。Owner 复核意见倾向接受该披露、不要求修改；实现未变，最终验收由 Owner 决定。 |
| D-04 | Admin BFF 调用 API-05/API-06 与历史列表时，除文档可见性外还调用 `_resolve_current_version(doc)` 校验当前版本指针结构一致性；指针指向缺失/非 VALID/归档版本时返回 503；`current_version_id=None` 时返回 None 不阻止 Admin 历史读取；普通 BFF 仍要求当前版本满足 VALID、非归档且等于 Run 版本。 | 符合既有 C-04“当前版本指针异常读取失败关闭 503”与 WO-04 §7.5 Admin 历史访问的保守解释；不更改指针、不自动修复、不扩大资源可见性。Owner 复核意见倾向接受该披露、不要求修改；实现未变，最终验收由 Owner 决定。 |
| D-05 | `ParserRunIdMapping` 为本地内存合成映射，仅注入测试数据；无数据库表、无持久化、无迁移。外部合法格式但无映射返回 403(b)；内部 Run 在历史列表无外部映射时返回 503（不静默丢弃，避免分页/计数泄露或漏项）；非法格式统一 400。 | 符合合同“本地合成测试使用测试映射，不提前创建真实数据库表或执行数据库变更”；真实持久化方案留待真实数据库阶段单独授权。 |
| D-06 | API-06 返回项的 `parser_run_id` 固定为路径外部 Run ID；只返回非空且匹配请求内部 Run 的 Artifact；版本级 `parser_run_id=null` 与他 Run Artifact 排除；匹配 Run 但 document/version 不一致返回 503。 | 落实 Owner 附加约束与合同 §3.5/§6.3；测试含“忽略过滤的模拟 reader”验证服务层仍排除 null/他 Run。 |
| D-07 | API-06 仅要求 `product.artifact.read`，不要求 `product.document.read`；资源可见性仍按文档 active link 与三闸门校验。 | 与合同 §6.1 指定 Scope 一致；普通 BFF 历史/归档版本仍 403(b)，Admin 仍需可见文档。 |
| D-08 | 未新增数据库字段、API 字段或迁移脚本；未修改 `models.py`/`store.py` 等既有文件；Artifact 状态/可选值仅取存储模型值，不访问文件系统或推导。REV1 仅修改原 6 个授权文件中的 `wo04_service.py` 与对应测试文件。 | 遵守 6 文件边界与“不新增字段、不触发文件存储访问或完整性检查”。 |
| D-09 | **REV1 状态更正**：初次阶段 B 本地提交 `5cd3ed71db34ebcc17698bf24b361baff313acdf` 仅本地提交，未 Push 业务源仓库、未 Merge、未部署；初次交付审核包已按 Owner 明确指示推送到审核仓库独立分支 `review/20261231-wo-morrishk-dsbit-wo04-stage-b-delivery-01`（审核提交 `6ea03e2d9689dbff6ea0d4589c067218e693ab13`）。REV1 本地提交 `fb95a1a1e0b1846f8a9911855812146ce4d6fafe` 仍仅本地提交，未 Push 业务源仓库；REV1 审核包另行推送到审核仓库分支 `review/20261231-wo-morrishk-dsbit-wo04-stage-b-delivery-01-rev1`（审核包交付）。 | 原阶段 B 交付包内 D-09 系推送前生成的本地文本，已由本 REV1 包补充状态更正；原审核提交保持历史不变。审核仓库推送不代表业务源仓库 Push/Merge/部署授权，业务源仓库 Push/Merge/部署仍为 `NOT_GRANTED`。 |
| D-10 | 当前状态为 `COMPLETED_PENDING_OWNER_REVIEW`，未登记 Owner 验收；阶段 A 保持 `OWNER_ACCEPTED_WITH_DISCLOSURE`，S1/S2 既有验收结果不变。 | 由 Owner 审阅后决定是否接受及后续授权；不自动启动真实环境或下一阶段。 |
| D-11 | 非 PostgreSQL 测试套件显式 deselect 11 个既有 PostgreSQL 集成测试，未执行；REV1 `tests/business_read` 49 passed，非 DB 全量 174 passed。 | 真实数据库未授权，未进行任何真实 DB 验证；11 个测试名见 `COMMANDS_AND_EXIT_CODES_REV1.txt`。 |
| D-12 | 测试日志有 1 条既有 `StarletteDeprecationWarning`（FastAPI TestClient 与 httpx 使用方式），非失败。 | 保留原始 warning，不做无关依赖调整。 |
| D-13 | 运行时对数据库中损坏的 `run_status`/`qc_status`/Artifact 类型或状态枚举做 fail-closed 503 校验；正常 Pydantic 模型字面量约束下测试数据均为合法枚举，未构造非法模型（除异常关联等可构造场景）。 | 属防御性内部一致性检查，不影响合同枚举投影。 |
| D-14 | 真实依赖超时 504 `UPSTREAM_TIMEOUT` 仅复用 S2 错误类型/合同，不在本地合成范围构造真实上游超时；未新增真实网络依赖。 | 合同错误映射保留，真实超时验证留待真实集成阶段。 |

## 2. 待 Owner 审阅/决策事项

1. **REV1 最终确认**：审阅 REV1 最小补丁、测试结果与状态更正，决定是否接受阶段 B（是否登记 `OWNER_ACCEPTED_WITH_DISCLOSURE` 由 Owner 决定）。
2. **D-02**：确认修正后的本地阶段 `warning_count` 统一 `null` 符合 QC Warning 方案 A fail-closed 意图。
3. **D-03 / D-04**：确认接受披露且无需修改。
4. **后续授权**：真实 PostgreSQL/ACL/Role、真实认证、真实存储/联调、业务源仓库 Push/Merge、部署等均未授权；需就下一阶段单独明确授权后方可执行。

## 3. 未关闭事项

- 真实数据库映射持久化、真实只读角色/ACL、真实 Artifact 存储访问与完整性验证、真实认证配置、真实 API 联调、生产部署均未实施（`NOT_GRANTED`）。
- 阶段 B 的 Owner 验收尚未登记；最终验收状态由 Owner 决定。
- 冻结合同副本中保留的冻结前历史状态见 `CONTRACT_STATUS_CHRONOLOGY.md`，不表示当前合同未冻结。

## 4. REV1 状态更正记录

- **D-09 更正**：原阶段 B 交付包（审核提交 `6ea03e2d9689dbff6ea0d4589c067218e693ab13`）中的 D-09 写于推送审核仓库之前，称“未推送到审核仓库远端分支”；该表述与后续已获授权推送的事实不一致。REV1 包保留该历史事实说明，并更正为：原交付包已推送至审核分支 `review/20261231-wo-morrishk-dsbit-wo04-stage-b-delivery-01`（提交 `6ea03e2d9689dbff6ea0d4589c067218e693ab13`）；REV1 包推送至 `review/20261231-wo-morrishk-dsbit-wo04-stage-b-delivery-01-rev1`。原审核提交不重写。
- **合同状态沿革**：冻结合同副本保留的 `OWNER_DECIDED / PENDING_CONTRACT_FREEZE`、`PENDING_OWNER_ACCEPTANCE` 等为冻结前历史状态，未被改写；当前状态以 Owner 后续正式冻结与验收决定为准，详见 `CONTRACT_STATUS_CHRONOLOGY.md`。
