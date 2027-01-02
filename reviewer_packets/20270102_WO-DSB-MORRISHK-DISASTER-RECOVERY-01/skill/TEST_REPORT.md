# Skill 测试报告 — dsbit-morrishk-disaster-recovery

- 测试时间：2027-01-02（Asia/Shanghai）
- 测试命令：`python -m pytest -q tests/test_dr_backup.py`
- 测试环境：Windows / PowerShell 5 / 系统 Python（pytest 可用）
- 结果：**10 passed in 3.03s**（exit 0；长路径、哨兵规则、`.env.example` 模板例外及测试哨兵动态构造后复跑）
- 修订说明：备份脚本增加 Windows 扩展长度路径（`\\?\`）支持；哨兵规则排除显式 `synthetic/marker/example/dummy/invalid-` 测试夹具值，真实默认口令赋值等仍命中并隔离；复制后对备份包复扫，隔离文件不计入备份并在 `not_backed_up` 披露。

## 覆盖用例

| # | 用例 | 验证内容 | 结果 |
|---|---|---|---|
| 1 | `test_dry_run_default_writes_nothing` | 默认 DRY_RUN，不创建批次目录、不写目标根 | PASS |
| 2 | `test_execute_requires_owner_authorization` | execute 缺少 Owner 当次授权 → BLOCKED，不写文件 | PASS |
| 3 | `test_execute_rejects_non_whitelisted_target` | 非白名单目标根 → BLOCKED，不写文件 | PASS |
| 4 | `test_forbidden_paths_rejected` | 拒绝 `H:\morrishk_backup`、`WP-06-02` 路径；白名单批次通过 | PASS |
| 5 | `test_existing_batch_is_not_overwritten` | 已存在批次目录 → BLOCKED，原文件保持不变 | PASS |
| 6 | `test_execute_success_manifest_and_sha_verified` | 正常执行：生成 MANIFEST/SHA/扫描/Git 状态/恢复索引/指南/报告；SHA 全量校验通过；状态 `BACKUP_VERIFIED` | PASS |
| 7 | `test_sensitive_files_and_content_are_isolated` | 敏感文件名排除；内容命中（私钥 PEM）隔离且不进入备份；整体 BLOCKED | PASS |
| 8 | `test_sensitive_scan_patterns` | Bearer Token、JWT-like、client_secret 哨兵可命中 | PASS |
| 9 | `test_failed_copy_blocks_without_scope_expansion` | 模拟复制失败 → `failed_files` 记录、状态 BLOCKED、仅写入批次目录 | PASS |
| 10 | `test_git_state_and_uncommitted_work_backed_up` | Git 分支/HEAD/未提交状态记录；未提交与未跟踪文件原样备份 | PASS |

## 披露

- 测试使用临时目录与合成文件/合成 Git 仓库，不访问 H 盘真实灾备目录、不触碰真实仓库/数据库/服务。
- 测试中的敏感内容均为合成哨兵字符串，不包含真实凭据。
- 真实执行结果与 Skill 测试分别验收，互不替代。
