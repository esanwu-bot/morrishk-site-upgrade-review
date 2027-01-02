# 可复用 Disaster Recovery Skill 封装与测试报告

## 1. Skill 位置与内容

- 工作副本：`d:\Documents\Trae-CN\temp_20261229_01\skills\dsbit-morrishk-disaster-recovery\`
- 批次副本：`H:\backup\DsBit-Morrishk-Disaster-Recovery\batch_20270102_155500\skill\dsbit-morrishk-disaster-recovery\`
- 本审核包副本：`skill/dsbit-morrishk-disaster-recovery/`
- 文件：
  - `SKILL.md`：触发条件、硬性安全边界、输入参数、执行流程、备份范围、失败处理、测试命令。
  - `scripts/dr_backup.py`：可重复执行的灾备脚本（标准库实现）。
  - `tests/test_dr_backup.py`：10 个自动化测试用例（含失败场景）。
  - `TEST_REPORT.md`：测试报告。

## 2. 安全机制

| 要求 | 实现 |
|---|---|
| 默认 DRY_RUN | `--mode` 默认 `dry-run`，只输出计划 JSON，不创建目录、不写文件 |
| 逐次 Owner 授权 | `--mode execute` 必须提供 `--owner-authorization`，且同时包含 `WO-DSB-MORRISHK-DISASTER-RECOVERY-01` 与 `OWNER_AUTHORIZED_FOR_ONE_RUN`，否则 `BLOCKED` |
| 目标白名单 | 仅允许 `--target-root H:\backup\DsBit-Morrishk-Disaster-Recovery`；拒绝 `H:\morrishk_backup`、`H:\DsBit-Validation-Recovery\WP-06-02` 及路径逃逸 |
| 不覆盖旧批次 | 批次目录 `batch_YYYYMMDD_HHMMSS` 已存在立即 `BLOCKED` |
| 分类与排除 | 仓库/worktree/证据/工作区分类；排除依赖/运行数据目录与敏感文件名；`.env.example` 模板例外 |
| 哨兵扫描 | 复制前扫描 + 复制后备份包复扫；命中文件隔离且不纳入备份；合成测试标记误报例外；记录隔离/排除清单 |
| Git/worktree/交付包 | 主仓库 `.git` 与工作树、未提交文件、linked worktrees、证据/交付包、当前工作文档备份；记录 branch/HEAD/status/未提交 diff 摘要 |
| 清单与校验 | `BACKUP_MANIFEST.json` 逐文件 size/sha256；`SHA256SUMS.txt` 覆盖除自身外全部文件；并行重算校验；支持 Windows `\\?\` 长路径 |
| 失败处理 | 复制失败/漂移/校验失败记录并整体 `BLOCKED`；不删除源、不清旧备份、不扩大目标/盘符；失败文件保留在 `failed_files` |
| 恢复 | 生成 `RECOVERY_INDEX.md`、`RESTORE_GUIDE.md`，含校验前置、主仓库/worktree 恢复、证据恢复、边界 |
| 不硬编码本次状态 | 脚本不含本机 Secret/Token/批次成功状态；每次独立计算状态与清单 |

## 3. 测试结果

- 命令：`python -m pytest -q tests/test_dr_backup.py`
- 结果：**10 passed in 3.03s**（exit 0；原始日志见 `SKILL_PYTEST_RAW.log`）
- 用例：
  1. 默认 DRY_RUN 不落盘
  2. 缺少 Owner 当次授权 → BLOCKED
  3. 非白名单目标根 → BLOCKED
  4. 禁止路径（`H:\morrishk_backup`、`WP-06-02`）拒绝；白名单通过
  5. 已存在批次不覆盖
  6. 成功执行生成全部交付物，SHA 全量校验通过，`.env.example` 模板被纳入
  7. 敏感文件名/内容隔离且不进入备份，`not_backed_up` 披露，备份包复扫 0 命中
  8. 哨兵模式可命中 Bearer/JWT/client_secret（测试源自身动态构造，扫描为 0）
  9. 模拟复制失败 → 记录 `failed_files`、整体 `BLOCKED`、仅写批次目录
  10. Git 分支/HEAD/未提交与未跟踪文件状态记录并原样备份
- 测试使用临时目录与合成数据，不访问真实 H 盘批次、不触碰真实仓库/数据库/服务；合成哨兵不含真实凭据。

## 4. 本次实际执行关系

- 本次灾备使用同一脚本执行（`--mode execute --owner-authorization ... --batch-id batch_20270102_155500`）；执行后针对长路径与哨兵误报进行了修订，并完成失败重试、模板补录、Skill 副本更新、清单/SHA 重算与独立全量校验。
- 灾备状态 `BACKUP_VERIFIED` 与 Skill 状态 `PACKAGED_AND_TESTED` 分别验收，互不替代。
