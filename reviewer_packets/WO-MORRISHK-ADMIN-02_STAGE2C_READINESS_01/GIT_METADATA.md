# Git 固定提交与 Worktree 元数据

**采集日期：** 2026-12-29  
**源码仓库：** `E:\workspace\独立站\morrishk-site-foundation-wt`

## 1. 分支与提交

| 项目 | 值 |
| --- | --- |
| 当前分支 | `feat/20261229-wo-morrishk-admin-02-stage2c-readiness` |
| 固定提交（HEAD） | `12d82c7f595c5d9a7339bee1918703fbb210d496` |
| 提交标题 | `feat(admin): stage2c readiness persistence audit recovery concurrency harness` |
| 父提交 | `88ca9ef2ab4295b59c7a369f80a71bea8b3b69dd`（Stage 2-B 已接受只读交付固定提交） |
| 变更规模 | 31 files changed, 3329 insertions(+)；无删除、无修改既有已跟踪文件 |
| 变更性质 | 仅新增 `components/admin/readiness/*`（15 个类文件）、`tests/admin-api/readiness/*`（测试与 worker）、`tools/admin-api/audit_gate_check.php`、`audit_manual_resolve.php`、`audit_recover.php`、`readiness_bootstrap.php` |
| 远程状态 | **未推送**。仓库存在 `origin` 指向 `https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/morrishk-site.git`，本轮未执行 `git push`，也未修改远端分支 |
| 补丁 | `SOURCE_CHANGES.patch`（由 `git diff 88ca9ef2... HEAD --binary` 导出） |
| 源码副本 | `source/` 下与固定提交一致的 31 个文件副本 |

## 2. 固定提交包含的 31 个文件

```text
components/admin/readiness/AuditGate.php
components/admin/readiness/AuditGateUnavailableException.php
components/admin/readiness/AuditRecovery.php
components/admin/readiness/CommitFaultInjector.php
components/admin/readiness/CommitResponseUnknownException.php
components/admin/readiness/CorruptAuditException.php
components/admin/readiness/DatabaseLockException.php
components/admin/readiness/LockTimeoutException.php
components/admin/readiness/NoChangesException.php
components/admin/readiness/PendingRecoveryException.php
components/admin/readiness/PersistenceException.php
components/admin/readiness/PersistenceHelper.php
components/admin/readiness/ProcessLock.php
components/admin/readiness/ProductWriteHarness.php
components/admin/readiness/ReadinessException.php
components/admin/readiness/RevisionConflictException.php
tests/admin-api/readiness/lib.php
tests/admin-api/readiness/run_concurrency_suite.php
tests/admin-api/readiness/run_permission_suite.php
tests/admin-api/readiness/run_persistence_suite.php
tests/admin-api/readiness/run_recovery_suite.php
tests/admin-api/readiness/workers/append_worker.php
tests/admin-api/readiness/workers/crash_partial_write.php
tests/admin-api/readiness/workers/db_deadlock_worker.php
tests/admin-api/readiness/workers/db_update_worker.php
tests/admin-api/readiness/workers/lock_holder.php
tests/admin-api/readiness/workers/rotate_worker.php
tools/admin-api/audit_gate_check.php
tools/admin-api/audit_manual_resolve.php
tools/admin-api/audit_recover.php
tools/admin-api/readiness_bootstrap.php
```

## 3. Worktree 状态（提交后采集）

`git status --porcelain=v1` 输出如下；这些均为本轮开始前已存在的残留，**未清理、未纳入提交、未触碰**：

```text
 M admin/src/pages/LoginPage.tsx
 M tools/admin-api/admin-api.env.example
 M tools/admin-api/setup-test-db.php
?? $c[
?? start_all.ps1
?? tests/admin-api/stage1_hardening.php
```

因此固定提交 `12d82c7f...` 不包含上述 dirty/untracked 内容；复现测试请检出该固定提交到干净 worktree，并另行准备未入库的隔离环境配置（如 `tools/admin-api/.env.local`，本包未包含）。

## 4. 复核命令

```powershell
git -C E:\workspace\独立站\morrishk-site-foundation-wt rev-parse --abbrev-ref HEAD
git -C E:\workspace\独立站\morrishk-site-foundation-wt rev-parse HEAD
git -C E:\workspace\独立站\morrishk-site-foundation-wt rev-parse HEAD^
git -C E:\workspace\独立站\morrishk-site-foundation-wt show --stat --oneline --no-renames HEAD
git -C E:\workspace\独立站\morrishk-site-foundation-wt status --porcelain=v1
git -C E:\workspace\独立站\morrishk-site-foundation-wt diff 88ca9ef2ab4295b59c7a369f80a71bea8b3b69dd HEAD --stat
```

上述命令应分别得到：分支 `feat/20261229-wo-morrishk-admin-02-stage2c-readiness`、HEAD `12d82c7f595c5d9a7339bee1918703fbb210d496`、父提交 `88ca9ef2ab4295b59c7a369f80a71bea8b3b69dd`、31 files changed / 3329 insertions，以及与第 3 节一致的 Worktree 状态。