# WO-XGPMSYS-MCP-001 五项复核说明（R1 更正版）

对应固定提交：`ac7dbb37890a381c5334a41a09ca051229a288a0`（实现提交 `23b69dca44790afcd4b31fec8d25c629ea58ecee`）。
原始说明 `REVIEW_NOTES_FIVE_ITEMS.md` 中“并发竞争可能返回 500”的描述已在本版更正为 409。

## 1. 主库变更是否在授权范围内

- 此前交付在主库 `xgpmsys` 新增 2 张表、2 个角色、2 个服务账号和 `mcp_sync_enabled` 配置；历史业务数据计数未变。
- 在 `WO-XGPMSYS-MCP-001` 已见授权文字中，**没有单独明确列出的主库 schema/服务账号变更批准记录**。
- 本事项保留为 **Owner 授权范围判断**，不写成已获批准，也不由实施方或 Reviewer 补签。
- R1 未修改主库 schema、账号、配置或历史业务数据；只读快照见 `evidence/r1_db_snapshot.json`。

## 2. 写入开关是否真正形成双重保护

- MCP 侧：`XGPMS_MCP_ENABLE_WRITE=0` 时在发起 HTTP 请求前拒绝并审计 `denied`；写入要求读写账号分离、写密码非空、登录后角色含 `mcp_writer`/`admin`。
- REST 后端：`app/mcp_sync.py::ensure_mcp_sync_enabled` 读取 `system_config.mcp_sync_enabled`，导入路由进入业务导入前调用；仅 `1/true/yes/on` 视为开启，关闭/缺失/非法返回 403 `MCP 同步写入未启用：system_config.mcp_sync_enabled 未开启`。
- 因此即使持有有效 `mcp_writer` 凭据绕过 MCP Server 直连 REST，开关关闭时仍被拒绝；不是“仅 MCP Server 自行检查”。
- 新建数据库由 `scripts/init_db.py` 默认写入 `false`，需显式开启；测试覆盖 `mcp_writer` 与 `admin` 在关闭时均 403、配置缺失 fail-closed。

## 3. 幂等键与批次事务边界

- 幂等键仍为 `SHA-256(source + "\n" + agent + "\n" + canonical_json(items))`，规范化规则未变。
- 并发相同幂等键：`mcp_sync_batch.idempotency_key` 唯一约束保证仅一个事务成功；竞争失败方触发 `IntegrityError`，由 `app/main.py` 全局处理器返回 **HTTP 409**（不是 500），`import_sync` 捕获异常后 `rollback()` 整批回滚，不产生重复批次/明细/功能点。
- 准确行为：竞争失败方**不能回放原批次**，而是得到 409 冲突响应；调用方可重试或查询原批次。R1 已补双线程并发重复请求测试，断言 `[200, 409]`、仅 1 批次和 1 条目。
- 已知限制（F-04，保留）：更新规划与提交之间无 revision/乐观锁或行锁保护，当前按单写入方、本地受控使用披露；多写入方并发更新可能覆盖较新数据，需另行授权与补测。

## 4. 主库与隔离库测试边界

- pytest 使用 `xgpmsys_test`；R1 全量测试 `20 passed, 1 warning in 260.03s`，日志 `evidence/pytest_output_r1.txt`。
- R1 冒烟联调重建隔离库 `xgpmsys_mcp_it`，在 `init_db.py` 默认 `mcp_sync_enabled=false` 后显式设为 `true`，启动临时 `127.0.0.1:8011` 完成官方 SDK 30 项断言，结束后停止临时服务；`evidence/r1_db_snapshot.json` 显示 `port_8011_listening=false`。
- 主库 `xgpmsys` 未执行写入联调：项目 1、模块 3、功能点 128、工单 38、角色 6、用户 6、同步批次 0、同步条目 0；主库 `mcp_sync_enabled` 保持原值，R1 未改动。
- 测试 fixture 将 `mcp_sync_enabled` 置为 `true` 以覆盖正常导入路径；门禁测试显式置为 `false` 或删除配置验证拒绝。

## 5. Agent 实测范围

- 官方 MCP Python SDK stdio 客户端：R1 复跑 30 项断言通过，覆盖 8 个工具发现与调用、查询、预览、导入、幂等回放、更新、REST/MCP 一致性、关闭 MCP 写开关拒绝写入、审计脱敏。
- 真实 Agent 运行时：`opencode 1.18.25` + `opencode/big-pickle` 调用 4 个只读工具通过（原交付证据保留）。
- ZCode 自有模型与 Gemini 自有模型未完成实测；R1 未改写成通过，也未因此否定已完成的协议层与 opencode 联调。
- 本次仍不包含 Owner 验收、xgPmSys 源仓库 Push、生产部署、公网开放或额外数据库变更授权。