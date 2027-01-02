# OWNER DECISION REGISTER

- 工单：`WO-MORRISHK-DSBIT-P8-ISSUER-BASELINE-RECOVERY-DECISION-01`
- 本登记表仅列待 Owner 决策/确认事项；TRAE 技术推荐不构成决定或授权。

## 1. 决策项总表

| 编号 | 决策项 | 可选/建议 | 当前状态 |
|---|---|---|---|
| D1 | 选择恢复方案 | A1（有条件首选）/ A2 / B / C1 / C2 / 暂不选择 | **`NOT_DECIDED`** |
| D2 | 恢复实施授权 | 否 / 按选定方案另行明确授权（对象、步骤、回滚、验收） | **`NOT_GRANTED`** |
| D3 | P9 授权 | 否 / 另行明确授权 | **`NOT_GRANTED`** |
| D4 | 8081 端口与实例归属 | F: 接管 8081 / E: 保持/另排端口 / 其他 | **`NOT_DECIDED`** |
| D5 | Admin 本地登录线（依赖 E: `-local`）处置 | A1 期间暂停 / 另排实例或端口 / 其他 | **`NOT_DECIDED`** |
| D6 | 原交付包运维脚本/文档访问与核验 | 授权只读核验 Doubao 交付目录脚本/文档 / 不授权 | **`NOT_GRANTED`** |
| D7 | 启动 F: 实例与启动前冷备份授权 | 另行明确授权（时间窗、备份目标、执行人） | **`NOT_GRANTED`** |
| D8 | 若选 A1：F: 原 Realm 内 product-read 专属配置重建授权 | Client/Scope/Audience Mapper/Secret 交付另行授权 | **`NOT_GRANTED`** |
| D9 | 若选 A2：Admin REST 导出/导入及含密钥/Secret 导出物管控授权 | 另行明确授权 | **`NOT_GRANTED`** |
| D10 | 若选 B：原配置脚本/文档使用与目标实例选择授权 | 另行明确授权 | **`NOT_GRANTED`** |
| D11 | 若选 C1：是否正式变更冻结基线为 `-local` | 否（与现行裁定冲突，不建议）/ 是（需书面新裁定） | **`NOT_DECIDED`** |
| D12 | 若选 C2：是否以“新基线”名义新建 Realm | 否 / 是（需书面新基线决策） | **`NOT_DECIDED`** |
| D13 | BFF/Ds Bit issuer/token endpoint 切换与服务重启窗口 | 待方案确定后另行授权 | **`NOT_GRANTED`** |
| D14 | 已知偏差处置（TTL 270s vs Q2a 300s；`Full scope allowed` 警告） | 一并裁定 / 另行裁定 / 维持并披露 | **`NOT_DECIDED`** |
| D15 | 基线恢复后 P8 复验授权与 P8 最终验收状态 | 复验通过后再评估解除 `BLOCKED`；当前 P8 `BLOCKED / PENDING` | **`NOT_DECIDED` / `NOT_GRANTED`** |
| D16 | 是否接受本工单技术推荐（A1 有条件首选） | 接受作为决策参考 / 要求补充验证 / 选择其他 | **`NOT_DECIDED`** |

## 2. 若 Owner 选择 A1：需明确授权的最小操作清单

1. 确认 8081 归属：停止/保持 E: 停止并由 F: 接管（或 Owner 指定其他安排）；确认 Admin 线处置。
2. 授权访问并核验原交付包 `start/stop/status/backup/restore-keycloak.ps1` 与 `docs\operations.md`（位置：原 Doubao 交付目录；F: 无 scripts/docs）。
3. 授权在启动 F: 前对其 `data\keycloak` 做冷备份（明确备份目标目录与方式；不覆盖现有备份）。
4. 授权启动 F: 实例并只读核验 Discovery `issuer` 逐字符 = `http://127.0.0.1:8081/realms/dsbit-business-api`、JWKS 结构。
5. 授权在基线 Realm 内重建 product-read 专属 Client/Scope/Audience Mapper/Secret（Secret 按受控流程交付，不进入报告/日志）。
6. 授权切换 Morrishk BFF 与 Ds Bit API 的 issuer/token endpoint 配置并安排服务重启/验证窗口。
7. 授权 P8 复验（Discovery/Issuer/JWKS/Token/业务链/错误映射），并处理 TTL/Full scope allowed 偏差。
8. 明确失败回滚授权：停止 F:、恢复 E: 原部署/配置的条件与步骤（F: 启动后写入回滚需冷备份/恢复验证，当前恢复能力 `NOT_VERIFIED`）。

## 3. 若 Owner 选择 A2 / B / C1 / C2：需明确的额外前置

- **A2**：授权 Admin REST 导出/导入（含凭据使用方式与范围）；授权含 Realm 密钥/Client Secret 导出物的安全暂存与销毁规则；确认 E: 实例运行状态/启动授权；确认导入后验收与回滚删除 Realm 授权。
- **B**：授权访问/使用原配置脚本、`docs/oauth2-configuration.md`、`configuration_summary.json` 与 KC 验收材料；确认目标实例（E: 或新实例）；授权 Admin REST 写入与新 Secret 生成/交付；授权复跑 KC-01～KC-14 与偏差处置。
- **C1**：需 Owner 书面新基线裁定（推翻 P8 复核裁定），并盘点/更新 P1 基线、契约/审核留档、BFF/Ds Bit 配置；明确差异处置；本工单不建议。
- **C2**：需 Owner 书面“新基线”决策，明确与 B 的边界、目标实例、契约新建流程与验收；本工单不建议。

## 4. 当前保持不变的边界

- P8 执行事实及披露：`OWNER_ACCEPTED_WITH_DISCLOSURE`；P8 独立复核/最终验收：`BLOCKED / PENDING`。
- Issuer 根因只读交付：`OWNER_ACCEPTED_WITH_DISCLOSURE`。
- `dsbit-business-api-local` 未获批准为 Issuer 基线；冻结基线仍为 `http://127.0.0.1:8081/realms/dsbit-business-api`。
- A1/A2/B/C1/C2：`NOT_DECIDED`；恢复实施：`NOT_GRANTED`；P9：`NOT_GRANTED`。
- 本工单交付完成不等于 Owner 已选择方案或批准实施。
