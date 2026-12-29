# WO-XGPMSYS-MCP-001 R1 修订审核请求

- 工单：`WO-XGPMSYS-MCP-001`
- 复核轮次：R1（回应 `CHANGES_REQUIRED（限 sync_import 写入链路）`）
- 原审核包（保留未修改）：`reviewer_packets/20261229_WO-XGPMSYS-MCP-001/`
- 原 Reviewer 固定审核对象：`a515bb0dd40e15ad4283bde262e021b6ac497338`
- 本轮 R1 修订实现提交（代码/测试/文档/证据）：`23b69dca44790afcd4b31fec8d25c629ea58ecee`
- 本轮 R1 最终固定提交（含 `COMMIT.txt` 与 `SHA256SUMS.txt`）：`ac7dbb37890a381c5334a41a09ca051229a288a0`
- 历史基线提交：`713d3ac07078d93a1ff9f4dd5a391fb2719c770b`
- 原实现提交：`213be8e90f234c97b31ffed93f98a4a9a7969bae`

## 本轮范围

仅修正 Reviewer 指出的 `sync_import` 写入链路及文档表述；只读查询与 `sync_preview` 保持现状，不重构其他业务。

| 编号 | 处理结果 |
| --- | --- |
| F-01 | `app/mcp_sync.py` 增加 `ensure_mcp_sync_enabled(db)`，读取 `system_config.mcp_sync_enabled`（仅 `1/true/yes/on` 视为开启，缺失/非法 fail-closed）；`app/routers/mcp.py` 导入路由在进入 `import_sync` 前检查，关闭/缺失返回 403；`scripts/init_db.py` 新建库默认写 `false`；补充 `mcp_writer` 与 `admin` 直连 REST 被拒、配置缺失 fail-closed 测试 |
| F-02 | `scripts/mcp_smoke_client.py` 移除硬编码 reader/writer/manager 密码，改为进程环境或 `.env` 读取，缺失即报错；`app/config.py` MCP 读写密码默认值改为空；`scripts/init_db.py` 校验密码非空、非占位符、读写不同，否则初始化失败；补充校验单元测试 |
| F-03 | 更正并发幂等描述：竞争失败方由 `app/main.py` 全局 `IntegrityError` 处理返回 HTTP **409**（不是 500），整批回滚且不回放原批次；补充双线程并发相同幂等键测试，断言响应为 `200` + `409`、仅 1 批次/1 条目、无重复数据 |
| F-04 | 保留为明确并发限制：更新规划与提交之间无 revision/乐观锁或 `SELECT ... FOR UPDATE` 行锁，当前按单写入方、本地受控使用披露；不扩大范围实现并发更新保护 |
| 主库变更授权记录 | 文档更正为“没有单独明确列出的主库 schema/服务账号变更批准记录，保留 Owner 授权范围判断，不补签”；本轮不修改主库 schema、账号或历史业务数据 |

## 变更内容

- 差异补丁：`diff_a515bb0_to_ac7dbb3.patch`
- 固定源码快照：`source/`（由 `git archive ac7dbb3` 导出的完整跟踪文件）
- Git bundle：`xgPmSys-main-ac7dbb3.bundle`（主分支包含至 `ac7dbb3`）
- 提交记录：`GIT_COMMITS.txt`
- 五项复核说明（更正版）：`REVIEW_NOTES_FIVE_ITEMS_R1.md`

## 验证证据（本轮实际执行）

- 自动化测试：`evidence/pytest_output_r1.txt`，`20 passed, 1 warning in 260.03s`（测试库 `xgpmsys_test`）
- 官方 MCP Python SDK stdio 客户端 R1 复跑：`evidence/mcp_smoke_result_r1.json`，`ok=true`，30 项断言全部通过；审计 `evidence/mcp_smoke_r1_audit.sanitized.jsonl`（20 条 `ok`）与 `evidence/mcp_smoke_r1_unauth_audit.sanitized.jsonl`（1 条 `denied`）
- 数据库与端口快照：`evidence/r1_db_snapshot.json`，主库 `xgpmsys` 计数保持 `1/3/128/38`，`mcp_sync_batch=0`、`mcp_sync_item=0`；隔离库 `xgpmsys_mcp_it` 重建后完成 R1 smoke；`127.0.0.1:8011` 已停止监听
- 隔离库为 R1 冒烟重建，`init_db.py` 新建库默认 `mcp_sync_enabled=false` 已验证，随后为隔离库冒烟显式设为 `true`；主库已有值未修改

## 边界声明

- 本轮未执行 xgPmSys 源仓库远程 Push、生产部署或公网开放；
- 未修改 Morrishk、Ds Bit 源码或数据库；未修改主库表结构、账号或历史业务数据；
- 本轮未重新实测 ZCode/Gemini 自有模型，结果口径保持原披露：官方 SDK 客户端全工具联调通过，opencode 真实 Agent 调用 4 个只读工具通过，ZCode/Gemini 自有模型未完成实测；
- 当前仍不是 Owner 验收，亦不构成后续实施授权。