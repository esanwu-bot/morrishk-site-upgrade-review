# 敏感信息哨兵扫描与隔离报告

## 1. 扫描策略

- **文件名排除**（复制前）：`.env` / `.env.*`（但 `.env.example`/`.sample`/`.template` 模板例外）、`local-secrets.env`、`*.secret`、`*.secrets`、`*secret*.txt/json/yaml/env`、`admin-password.txt`、`*credentials*.json`、`*.pem`、`*.key`、`*.p12`、`*.pfx`、`*.jks`、`*.keystore`、`*.kdbx`、`id_rsa*`、`id_ed25519*`、`*.mv.db`、`*.sqlite*`、`*.db`、`*.dump`、`*.bak`。
- **目录排除**：`vendor`、`node_modules`、`.venv`、`venv`、`runtime`、`__pycache__`、`.pytest_cache`、`runs`、`workbench`、`lake`、`uploads`、`storage`、`logs`、`tmp`、`cache` 等。
- **内容哨兵**（复制前逐文件 + 复制后全包复扫）：
  - `private_key_pem`：`-----BEGIN ... PRIVATE KEY-----`
  - `jwt_like`：`eyJ...eyJ...signature` 形态
  - `bearer_long`：`Authorization: Bearer <24+ chars>`
  - `client_secret_literal` / `access_token_literal` / `refresh_token_literal`
  - `xgpms_password_assign`：`XGPMSYS_PASSWORD=` / `XGPMS_DEFAULT_PASSWORD=` 赋值
  - `aws_access_key`（`AKIA...`）、`github_token`（`ghp_...`）
- **合成标记例外**：token 字面量若显式包含 `synthetic`/`marker`/`example`/`dummy`/`test-`/`invalid-` 视为测试夹具，不计为凭据；该修订仅用于消除误报，真实默认口令赋值等仍命中。
- **范围限制**：非 `.git` 文件扫描内容（≤5MB 全读，更大文件读头尾各 5MB）；`.git` 对象 pack 二进制仅按文件名/路径处理，未做内容正则扫描。

## 2. 结果

| 项 | 结果 |
|---|---|
| 初始敏感/数据文件名排除计数 | 105（其中 4 个 `.env.example` 模板经修订后纳入备份） |
| 首次扫描命中 | 4 个文件（3 个合成测试标记误报 + 1 个真实默认口令赋值 patch） |
| 规则修订后合成标记重分类 | 3 个文件复扫 0 命中并纳入：`test_admin_oidc.py`、`P8_INTEGRATION_ACCEPTANCE_MATRIX.md`（evidence 与 review 工作树两份） |
| 保留隔离（`NOT_BACKED_UP`） | **1** 个：`Morrishk/active-worktrees/.scratch/xgpmsys-mcp-001-review-push/reviewer_packets/20261229_WO-XGPMSYS-MCP-001/xgPmSys-changes-713d3ac-to-a515bb0.patch`，命中 `xgpms_password_assign` |
| 隔离文件是否进入备份 | **否**（批次内不存在该文件） |
| 复制后备份包复扫命中 | **0** |
| 备份包目标零命中 | **是（true）** |
| 合成测试文件自扫描修正 | 首次最终复扫发现 skill 测试文件内联合成哨兵被命中；已改为运行时动态拼接哨兵字符串，复扫 0 命中，更新批次内 skill 副本并重算清单/SHA |

## 3. 边界声明

- 未读取、输出或复制真实 Secret/Token/密钥到任何报告、日志、Skill 或备份包。
- 隔离的 patch 文件保留在源目录原处，未删除、未移动、未修改。
- 备份包不包含数据库文件、Keycloak H2/Secret、真实业务数据；敏感日志（含凭据/Token 的运行日志）不纳入。
- `.env.example` 模板仅含占位变量名/示例值，扫描无真实凭据后纳入。
