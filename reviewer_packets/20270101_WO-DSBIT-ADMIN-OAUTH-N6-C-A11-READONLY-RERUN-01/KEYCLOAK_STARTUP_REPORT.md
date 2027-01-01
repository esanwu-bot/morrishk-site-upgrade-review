# Keycloak Startup Report

## 1. 启动结果

| 项目 | 结果 |
| --- | --- |
| 状态 | `PASS` |
| 启动时间 | `2027-01-01T21:46:29+08:00`（wrapper 进程创建） |
| 启动尝试次数 | `1`（未重试） |
| Wrapper 进程 PID | `48016` |
| Keycloak Java 进程 PID | `47836` |
| 监听地址 | `127.0.0.1:8081` |
| 启动完成日志时间 | `2027-01-01 21:47:11,279` |
| 版本 | Keycloak `26.8.4`（Quarkus `3.40.2`） |
| 当前状态 | 保持运行，未停止、未重启 |

## 2. 启动方式

- 安装目录：`E:\workspace\keycloak-local\keycloak-26.8.4`
- 实际脚本：`E:\workspace\keycloak-local\keycloak-26.8.4\bin\kc.bat`
- 参数：`start-dev --http-host=127.0.0.1 --http-port=8081 --db=dev-file`
- 启动输出日志保存在执行日志目录，不纳入证据包；未修改 Keycloak 任何配置或 H2 数据。

## 3. 启动后核验

- 端口监听：`TCP 127.0.0.1:8081 LISTENING`，PID `47836`（`java.exe`）。
- Discovery/JWKS 公开只读 GET 均返回 HTTP 200，详见 `DISCOVERY_JWKS_REPORT.md`。
- 未执行停止、重启或配置修改操作；按工单要求保持 Keycloak 运行。
