# PM 工单同步记录（复用既有豆包 Skill）

- 工单：`WO-DSB-MORRISHK-DISASTER-RECOVERY-01`
- 同步方式：按 Owner 指示“不用连 Jira，同步复用之前的豆包 skill”
- 复用 Skill：`xgpmsys-workorder-progress-sync`（Doubao user skill，脚本 `sync_workorder_progress.py`，仅允许本地回环正常业务 API；禁止创建新 PM 工单/直接改库）
- 执行日期：2027-01-02

## 结果：`BLOCKED`

### 事实

1. `XGPMS_API_BASE_URL=http://127.0.0.1:8000`，但当前 `127.0.0.1:8000` 由 Ds Bit Business API（PID `78144`）占用，xgPmSys 未运行；按灾备边界不停止/重启该服务。
2. 为只读核对 PM 工单是否存在，临时在 `127.0.0.1:8001` 启动本地 xgPmSys 辅助实例（`E:\workspace\xgPmSys\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001`，不执行 init/seed），仅用本地 manager 账号只读查询 `GET /api/work-orders?limit=500&offset=0`。
3. 查询结果：共 41 个工单，标题/工单号中均**不存在** `WO-DSB-MORRISHK-DISASTER-RECOVERY-01` 或灾备相关工单（列表与 2027-01-01 基线一致，总工单数 41）。
4. 既有豆包 Skill 硬性边界：只同步既有 PM 工单，**不用于创建新 PM 工单**，禁止直接改库或使用 MCP/REST 导入接口；`sync_workorder_progress.py` 必须提供已存在的 `pm_id` 且核对 `project_code`/标题关键词，无法凭空创建。
5. 查询完成后已停止临时 xgPmSys 辅助实例（仅停止本次启动的进程），确认 8001 不再监听；Ds Bit API PID `78144` 仍在 8000 运行，未触碰。

### 未执行

- 未创建新的 PM 工单（遵循既有 Skill 边界与“不另造重复工单”）。
- 未写入/修改任何 xgPmSys 工单描述、日志或数据库。
- 未连接 Jira。

### 待 Owner 决定

- 若 PM 系统中应有该工单：请提供其在 xgPmSys 中的实际 `pm_id`/工单号，或授权在 xgPmSys 中新建该工单（超出既有 Skill 边界，需要单独授权/另行处理）。
- 若“原工单”仅存在于本地文档/豆包会话而非 xgPmSys：请明确同步目标（例如同步到哪个既有 PM 工单 ID）。
