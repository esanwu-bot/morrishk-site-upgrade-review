# WP-06-01 第一版实施独立复核材料交接

## 1. 固定对象

| 项目 | 值 |
| --- | --- |
| 工单 | `WO-WP-06-01-IMPLEMENTATION-01` |
| 应用仓库 | `icpdf-extractor`（Codeup） |
| 固定提交 | `5ab983dfb9d153bb4a95b7c2914eaf0db3a015ce` |
| 基线提交 | `96ec641547880910ec3989c3f797d666291e0067` |
| 分支 | `feat/wp-06-01-independent-audit-storage-20261224` |
| 提交说明 | `feat(wp-06-01): implement first-version local independent audit storage` |
| 复核性质 | 只读检查代码、测试、提交差异和交付证据；不授权部署、迁移、真实环境或真实数据/凭据操作 |

## 2. 材料清单

本目录为从固定提交 `5ab983d...` 导出的复核材料，供 GitHub 审核仓库只读检查使用。所有导出文件均直接读取 Git 提交 blob（LF 行尾），未使用工作树可能被换行符转换的文件。

| 文件/目录 | 说明 |
| --- | --- |
| `WP06_IMPLEMENTATION_5ab983d.patch` | 基线 `96ec641...` 到固定提交 `5ab983d...` 的完整补丁（`git format-patch --stdout --binary --full-index`），可用 `git am` 应用到基线 |
| `WP06_IMPLEMENTATION_5ab983d_SOURCE.zip` | 源码 ZIP：包含 `SOURCE_FILES/` 下 18 项受校验文件、原始 `SHA256SUMS.txt` 和 `COMMIT_METADATA.txt` |
| `SOURCE_FILES/` | 上述 18 项受校验文件的解压副本，保持仓库相对路径 |
| `SHA256SUMS.txt` | 固定提交中 `docs/wp-06-01-implementation-20261224/SHA256SUMS.txt` 的原始 18 项清单（不包含清单自身） |
| `COMMIT_METADATA.txt` | 固定提交身份信息、提交说明与 `git diff --stat` |
| `PACKET_SHA256SUMS.txt` | 本复核包顶层材料（除自身）的 SHA-256；不同于原 18 项源码清单 |
| `REVIEW_HANDOFF.md` | 本交接说明 |

说明：固定提交共变更 19 个文件；`SHA256SUMS.txt` 列出的 18 个文件不包含该清单自身。本次未生成完整 `.git` 历史 bundle，改以“完整 Git patch + 源码 ZIP + 逐文件原文 + 原始 18 项清单”满足复核材料要求；若仍需完整 bundle，可由 Owner 后续补充导出。

## 3. 校验方式

在 `SOURCE_FILES/` 目录下核对原始 18 项清单：

```bash
cd SOURCE_FILES
sha256sum -c ../SHA256SUMS.txt
```

Windows PowerShell 可使用：

```powershell
Push-Location .\SOURCE_FILES
Get-Content ..\SHA256SUMS.txt | ForEach-Object {
  $hash, $path = $_ -split '\s+', 2
  $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash.ToLower()
  if ($actual -ne $hash) { throw "mismatch: $path" }
}
Pop-Location
```

核对补丁可表示固定提交（在基线提交检出的工作树中）：

```bash
git apply --check /path/to/WP06_IMPLEMENTATION_5ab983d.patch
# 或直接应用并保留提交信息：
git am /path/to/WP06_IMPLEMENTATION_5ab983d.patch
```

（已对基线 `96ec641...` 工作树执行 `git apply --check` 并通过。）

或在已含固定提交的工作树中反向检查（已执行并通过）：

```bash
git apply --check --reverse /path/to/WP06_IMPLEMENTATION_5ab983d.patch
```

## 4. 复核重点提示（事实与未验证边界）

- 事务与恢复：`src/icpdf/api/audit_store/acc.py`、`src/icpdf/api/migrations/002_audit_store_schema.sql` 实现了 SQLite 本地 ACC 事务日志、单领导者租约/fencing、单飞行 `open_intent`、T0/T1/T1-M 协议、`PRE`/`TERMINAL`/`RECOVERY_CLOSURE`/`CONFLICT`/`CONTROL_ABORT`、闭合唯一约束、manifest 哈希链与 `read_verify()`；本地 write-once 对象目录由 `object_store.py` 实现。
- `product.read` 接入：`src/icpdf/api/handlers.py`、`app.py`、`config.py`、`server.py`；认证和 scope 通过后在仓库读取前写 `PRE`，成功后写配对终态，成功路径或 `PRE` 写失败为 fail-closed 空体 500，拒绝路径保留契约响应。
- 保留策略：默认 180 天、可配置；记录 `retention_days`/`retention_until`，`list_retention_due()` 只读列出到期记录；**不自动删除、不实现法律保留**，且不将 180 天表述为确认的法定合规期限。AP-04 仍为 `OPEN / EVIDENCE_MISSING`，AP-05 仍为 `OPEN / PENDING_OWNER_DECISION`。
- 测试结果：WP-06-01 相关加既有审计/配置回归 `73 passed`；全量测试为 `1 failed, 1157 passed, 21 skipped, 2 xfailed`。唯一失败 `test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot` 为基线在 Windows 检出时 `pipeline.py` 换行符差异导致，固定提交未修改该文件；提交 blob 的 SHA-256 与测试期望一致（详见 `SOURCE_FILES/docs/wp-06-01-implementation-20261224/TEST_AND_INTEGRITY_REPORT.md`）。
- 未验证/未授权边界：云 WORM/Object Lock、多主机分布式 ACC、真实断电、生产/预生产部署、真实数据迁移、真实凭据、`/evidence` API 均不在本次实现与测试验证范围内。
- 本次材料仅做只读复核交接；不改变任何授权状态，也不代表 Reviewer 已给出结论。