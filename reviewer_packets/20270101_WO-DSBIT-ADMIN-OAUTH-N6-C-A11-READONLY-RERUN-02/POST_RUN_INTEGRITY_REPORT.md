# A-11 RERUN-02 Post-Run Integrity Report

## 1. 执行结果

- 状态：`PASS_WITH_DISCLOSURE`
- Token Endpoint POST：`1` 次（HTTP 200，授权上限 1）
- Admin REST GET：`46` 次（R1=23、R2=23，全部 HTTP 200）
- 公开 Discovery/JWKS GET：`2` 次（均 HTTP 200）
- 重定向/重试/非白名单请求：`0` / `0` / `0`
- 两轮比较：完全一致（`diff_paths=[]`）
- Keycloak 配置修改：无

## 2. 运行前后状态核对

| 项目 | 执行前/检查时 | 执行后/复核 | 结论 |
| --- | --- | --- | --- |
| 8081 端口 | `127.0.0.1:8081` LISTENING，PID 47836 | 仍 LISTENING，PID 47836 | 复用现有实例，未重启 |
| Keycloak 进程 | Java PID 47836 | 仍为 Java PID 47836 | 未启动、未停止、未重启 |
| Keycloak 配置 | 未修改 | 两轮一致，无写请求 | 无配置变更 |
| 凭据文件 | 仅执行进程内存读取 | 未输出/未落盘 | 未记录明文 |
| Token | 内存使用 | 未输出/未落盘 | 无 Token 材料留存 |
| 业务仓工作区 | 两处既有 N6-B 未提交变更 | 仍为 `M admin/src/dsbit_admin/admin_oidc.py`、`?? admin/tests/test_n6b_oidc_failure_paths.py` | 未修改、未提交、未推送 |
| N6-B 文件哈希 | 见下 | 见下 | 未变 |
| PostgreSQL | 未连接 | 未连接 | 未执行 SQL 或数据修改 |
| Ds Bit Admin / Morrishk 服务 | 未启动 | 未启动 | 符合禁止项 |
| xgPmSys | 未调用 | 未调用 | 未同步 |
| Git 写操作 | 未执行 | 未执行 | 无 commit/push/PR/Merge |

N6-B 文件 SHA-256（执行前后一致）：

- `admin/src/dsbit_admin/admin_oidc.py`：`d7025fc43d25ae8bb3f8f85135b92b187548a75cc3e4581903fe82eabb32bd06`
- `admin/tests/test_n6b_oidc_failure_paths.py`：`6808c1243615776b70c4e297450cc6e9e9ca33f0f9274d5e0b9b90aa53cffa86`

## 3. 敏感信息与证据完整性

- 未保存、输出或持久化密码、Access Token、Refresh Token、Cookie、TOTP 或 Client Secret。
- 证据包包含 9 份交付文件；`SHA256SUMS.txt` 覆盖除自身之外的其余 8 份交付文件，清单自身不纳入计算（详见 `REVIEW_REQUEST.md`）。
- Keycloak 按工单要求保持运行；未执行 A-5～A-10、未执行 xgPmSys 同步。
