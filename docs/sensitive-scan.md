# 敏感信息扫描结果

- 扫描时间：2026-12-25（UTC+8）
- 扫描实现：`scripts/acceptance-test.py` 中 KC-12 检查，结果写入 `evidence/KC-12_sensitive_scan.json`
- 扫描范围：
  - 交付仓库 `DsBit-Keycloak-Local` 全部文件（排除 `.git`，包含文档、脚本、配置、验收证据与截图）；
  - Keycloak 运行日志目录 `F:\DsBit-Keycloak\logs` 下的日志文件。

## 1. 扫描规则与结果

| 规则 | 说明 | 结果 |
|---|---|---|
| 真实 Secret 值精确匹配 | 扫描当前管理员密码、轮换前 Client Secret、轮换后 Client Secret 的原始字节 | 0 命中 |
| 环境变量赋值格式 | 行首匹配 `KC_BOOTSTRAP_ADMIN_PASSWORD=<literal>`、`TEST_CLIENT_SECRET=<literal>`（只针对实际赋值，不误报 PowerShell `$env:` 变量引用） | 0 命中 |
| PEM 私钥标记 | 扫描完整 PEM 私钥头（`BEGIN PRIVATE KEY` 与 `BEGIN RSA PRIVATE KEY` 带标准短横线前缀的完整头） | 0 命中 |

最终状态：**PASS**（详见 `evidence/KC-12_sensitive_scan.json` 的 `details.secret_value_hits`、`assignment_pattern_hits`、`private_key_pem_hits` 与 `ok` 字段）。

> 注：交付包最终形成后若新增或修改文档，应在提交前重新执行一次敏感扫描，确保扫描覆盖最终文件集合。
>
> 第一轮复核整改（KCF-04）：`acceptance-test.py` 现在会循环执行敏感扫描、写入 KC-12/汇总证据、重建 `SHA256SUMS.txt` 并再次扫描，直到扫描结果稳定。最终一次扫描的 `repo_files` 包含 `SHA256SUMS.txt` 本身，应与固定提交的 Git tree 文件总数一致；`SHA256SUMS.txt` 覆盖除自身外全部交付文件。最终数值以 `evidence/KC-12_sensitive_scan.json` 和固定提交树为准。

## 2. 敏感文件位置与权限

- Secret 文件：`F:\DsBit-Keycloak\secrets\local-secrets.env`（位于交付仓库与 Git 之外）
- 目录与文件 ACL：已关闭继承，仅：
  - `NT AUTHORITY\SYSTEM:(F)`
  - `PC-20260409SKMJ\Administrator:(F)`
- KC-12 通过 `icacls` 实际读取 ACL 并确认不存在 `Everyone`、`BUILTIN\Users` 等宽泛主体。
- 文件包含：本地管理员 `dsbit_local_admin` 用户名与随机强密码、合成 Client ID 与当前 Client Secret。所有值仅在脚本运行时读取，未写入日志、证据、文档或测试输出。

## 3. 运行时日志检查

- `F:\DsBit-Keycloak\logs\keycloak.stdout.log`、`keycloak.stderr.log` 及轮转保留的 `.prev` 日志均在扫描范围内，未发现管理员密码、Client Secret 或 PEM 私钥。
- 已检查 H2 `dsbit_auth.trace.db`：其内容为 2026-12-25 初始化迁移阶段异常与排查期间手工 H2 Shell 的用户名/密码认证失败堆栈，不包含任何 Secret 值，也不属于交付仓库与 Keycloak 日志；该 trace 文件不随备份/交付包提交。

## 4. 备份与交付边界

- 备份 ZIP 仅包含认证 H2 数据目录（`keycloak/`）及备份 manifest，不包含 `secrets` 目录，不包含 Secret 明文。
- 交付 Git 仓库不包含 `F:\DsBit-Keycloak` 下的 `secrets`、`data`、`logs`、`backups` 运行目录；包级 `SHA256SUMS.txt` 仅覆盖交付仓库文件。