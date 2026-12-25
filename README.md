# Ds Bit Keycloak 本地开发环境部署交付

本目录是工单 `WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01` 的部署配置、脚本、运维手册和验收证据交付包。部署实例位于 `F:\DsBit-Keycloak`，本仓库不包含任何真实 Secret。

## 快速导航

- 部署方式与契约映射：[docs/deployment.md](docs/deployment.md)
- Realm / Client / Scope / JWT 配置说明：[docs/oauth2-configuration.md](docs/oauth2-configuration.md)
- 启动、停止、备份、恢复与故障排查：[docs/operations.md](docs/operations.md)
- KC-01～KC-14 验收报告：[docs/acceptance-report.md](docs/acceptance-report.md)
- 敏感信息扫描结果：[docs/sensitive-scan.md](docs/sensitive-scan.md)

## 固定版本

- Keycloak **26.8.4**
- 运行环境：Windows 10 + OpenJDK 17.0.20.1，本地 `dev-file` H2 文件数据库
- 监听：`127.0.0.1:8081`
- 管理控制台：`http://127.0.0.1:8081/admin/`
- Realm：`dsbit-business-api`
- 本地 Issuer：`http://127.0.0.1:8081/realms/dsbit-business-api`
- 合成测试 Client：`dsbit-local-synthetic-client`

## 常用命令

```powershell
# 启动 / 状态 / 停止
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-keycloak.ps1
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\status-keycloak.ps1
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\stop-keycloak.ps1

# 备份 / 恢复
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\backup-keycloak.ps1
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\restore-keycloak.ps1 -Archive <backup.zip>
```

## 安全边界

- 管理入口与 Token/JWKS 端点均仅绑定 `127.0.0.1:8081`，不开放公网/局域网。
- Secret 文件位于仓库外 `F:\DsBit-Keycloak\secrets\local-secrets.env`，ACL 仅允许本机当前账户与 `SYSTEM`。
- 本部署仅用于本地开发；未连接 staging/production Keycloak、Ds Bit API、Morrishk 或真实业务数据库。
- 本部署不代表 Ds Bit API 已完成 OAuth2 集成，也不代表 staging/production 部署获得授权。
- 本地 Issuer 为本地专用值，不修改既定 prod/staging/dev Issuer 决策；该偏差已在部署文档中单列待 Owner 确认。

## 完整性校验

```powershell
Get-FileHash -Algorithm SHA256 .\SHA256SUMS.txt
```

包级 `SHA256SUMS.txt` 按相对路径 ASCII 排序，覆盖本仓库除自身外的全部交付文件；证据中的 Secret 扫描结果为 0 命中。