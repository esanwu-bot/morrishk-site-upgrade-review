# Stage 1 F-01～F-04 修正补充快照说明

本目录仅作为 Stage 2-A 审核包的**补充参考材料**，用于核对 `STAGE1_REMEDIATION_REPORT.md` 中的修正说明。它不是 Stage 1 固定源码提交或 Stage 1 固定审核包的一部分，也不是 Stage 2 实现代码。

## 文件

| 文件 | 来源/性质 |
| --- | --- |
| `STAGE1_F01_F03_F04_TRACKED.patch` | 源码工作区相对 `5631c95` 的未提交 diff，限定于 `config/admin-api.php`、`components/admin/AdminAccess.php`、`tools/admin-api/setup-test-db.php`、`tools/admin-api/admin-api.env.example` 四个已跟踪文件 |
| `tests_admin-api_stage1_hardening.php` | 源码工作区未跟踪的测试文件 `tests/admin-api/stage1_hardening.php` 快照（F-01～F-04 加固测试，报告 10 passed / 0 failed） |
| `LOCAL_UNTRACKED_start_all.ps1` | 源码工作区本地未跟踪的 `start_all.ps1` 快照，包含 F-02 的 PID 身份无法确认时 fail-closed 修正 |

## 边界与披露

- 以上均来自本地工作区未提交内容，**不改变** Stage 1 固定源码提交 `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5` 和 Stage 1 审核包提交 `887e4cb894a8477a17afba937d92c58027dc5cbf`。
- F-02 修正只存在于本地未跟踪的 `start_all.ps1` 快照，未进入源码 Git 跟踪。
- 不包含 `.env.local`、数据库密码、Cookie/Session 密钥或 CSRF Token；`start_all.ps1` 中的 `root` 是本地 phpStudy 默认参数字样，Stage 1 审核包已有同类披露。
- Stage 2 源码尚未提交；本目录内容不得被解读为 Stage 2 实现或对 `morris` 的写入授权。