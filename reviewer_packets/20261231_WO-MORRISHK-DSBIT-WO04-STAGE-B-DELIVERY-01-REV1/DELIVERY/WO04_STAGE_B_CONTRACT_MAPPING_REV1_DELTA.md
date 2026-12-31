# WO-04 阶段 B REV1 合同映射增量

合同基准：`WO04_CONTRACT_SUPPLEMENT_v1.0-rc2-REV1_OWNER_QC_WARNING_DECIDED.md`（`v1.0-rc2-REV1`，`OWNER_FROZEN`，2026-12-31，SHA-256 `048CBA3D3BFE84B2AB945304CB5E620E56FD914DE6254BC239744FC44860CB45`）。  
REV1 实施提交：`fb95a1a1e0b1846f8a9911855812146ce4d6fafe`（父提交 `5cd3ed71db34ebcc17698bf24b361baff313acdf`，S2 基线 `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`）。

本文件仅记录 REV1 对 D-02～D-04 及文档状态的修正/确认；其余合同映射沿用初次交付 `WO04_STAGE_B_CONTRACT_MAPPING.md`，API 结构与授权边界未变。

## 1. §5.3 `warning_count`（D-02，已修正）

| 项目 | REV1 行为 |
|---|---|
| 合同条款 | `warning_count` 仅在来源可信且 warning 列表确认完整时返回统计值；无法确认来源或列表完整性时返回 `null`；不得把未知值伪造为 `0` |
| 本地实现 | `wo04_service.py::_build_qc_summary` 对所有非空 `qc_status` 固定构造 `warning_count=None`、`warnings=[]`；已移除基于 `run_status=COMPLETED`、`run_manifest_sha256` 64 位 hex、`warnings` 列表长度的本地代理判定 |
| 原因 | 本地合成阶段没有独立 warnings 完整性标记，也未读取/核验真实 QC 文件；manifest 摘要存在不能单独证明 warnings 列表完整，按 fail-closed 统一返回 `null` |
| 未新增 | 未新增 API 字段、数据库字段、DTO 字段或内部配置；未访问真实 QC 文件、文件系统、数据库或存储 |
| 验证 | `test_qc_warning_count_always_null_in_local_stage` 覆盖 API-05 当前/历史/归档 Run 和历史列表；所有非空 `qc_summary` 的 `warning_count is None`、`warnings == []`；`_assert_no_sensitive` 确保原始 warning 不泄露；既有 API-05/历史列表断言同步更新为 `null` |
| 未来条件 | 仅在真实来源完整性得到验证后，才另行评估开放统计值；当前阶段保持 `null` |

## 2. §5.3 `status` 与 `qc_summary` 可空性（D-03，接受披露）

| 项目 | REV1 行为 |
|---|---|
| 合同条款 | `status` 只允许有明确来源的合法 QC 状态；没有值时返回 `null`；§5.2 允许 `qc_summary` 为 object/null |
| 实现（未变） | `_validate_stored_run_fields` 仍校验损坏的 `qc_status` 枚举并 fail-closed 503；`qc_status is None` 时 `_build_qc_summary` 返回 `None`，响应 `qc_summary=null` |
| Owner 复核 | 复核意见认为该解释合理、倾向接受且不要求修改；REV1 保留该披露，最终验收由 Owner 决定 |

## 3. Admin 历史读取当前版本指针检查（D-04，接受披露）

| 项目 | REV1 行为 |
|---|---|
| 合同/既有约束 | C-04 当前版本指针异常读取失败关闭返回 503、不自动修复；WO-04 §7.5 Admin 历史访问不扩大资源可见性 |
| 实现（未变） | Admin BFF 调用 API-05/API-06 与历史列表时仍调用 `_resolve_current_version(doc)` 校验当前版本指针；指针损坏返回 503；`current_version_id=None` 不阻止 Admin 历史读取；普通 BFF 仍要求当前有效版本且非归档 |
| Owner 复核 | 复核意见认为该保守处理符合 C-04 fail-closed 方向、未扩大可见性，倾向接受且不要求修改；REV1 保留该披露，最终验收由 Owner 决定 |

## 4. 文档一致性修正

| 事项 | REV1 处理 |
|---|---|
| D-09 审核仓库推送记录 | 原交付包 `6ea03e2d9689dbff6ea0d4589c067218e693ab13` 已推送到审核仓库分支 `review/20261231-wo-morrishk-dsbit-wo04-stage-b-delivery-01`；REV1 披露文档已记录该事实并明确原包 D-09 为推送前历史文本 |
| 冻结合同历史状态 | 冻结合同副本未被改写；另附 `CONTRACT_STATUS_CHRONOLOGY.md`，明确 `PENDING_CONTRACT_FREEZE` / `PENDING_OWNER_ACCEPTANCE` 为冻结前历史状态，当前状态以 Owner 后续正式决定为准 |
