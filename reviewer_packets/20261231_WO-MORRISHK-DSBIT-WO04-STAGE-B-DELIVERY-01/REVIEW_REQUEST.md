# 审核请求：WO-MORRISHK-DSBIT-WO04-STAGE-B-DELIVERY-01

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-WO04-LOCAL-IMPLEMENTATION-01` v1.0 |
| 审核包类型 | WO-04 阶段 B 最小本地只读实现交付审核包（提交 Owner 审阅，状态 `COMPLETED_PENDING_OWNER_REVIEW`） |
| 审核包路径 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO04-STAGE-B-DELIVERY-01/` |
| 审核分支 | `review/20261231-wo-morrishk-dsbit-wo04-stage-b-delivery-01` |
| 审核分支基线 | `0e419c159c716de94dc0d8a68d4e99650e10cc19`（WO-04 阶段 A 验收包审核材料提交；其父为 `570cfbaff9d35d63119479baf4d6a2fc7843846d`） |
| 冻结合同基准 | `WO04_CONTRACT_SUPPLEMENT_v1.0-rc2-REV1_OWNER_QC_WARNING_DECIDED.md`，版本 `v1.0-rc2-REV1`，Owner 正式冻结 `OWNER_FROZEN`（2026-12-31），SHA-256 `048CBA3D3BFE84B2AB945304CB5E620E56FD914DE6254BC239744FC44860CB45` |
| 阶段 A 当前状态 | `OWNER_ACCEPTED_WITH_DISCLOSURE`（Owner 验收记录原样作为参考材料包含） |
| 阶段 B 当前状态 | `COMPLETED_PENDING_OWNER_REVIEW`（未自行登记 Owner 验收） |
| 业务源实施提交 | `5cd3ed71db34ebcc17698bf24b361baff313acdf`（分支 `feat/wo-morrishk-dsbit-wo04-stage-b-local`；父基线 `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`） |
| 业务源仓库状态 | 仅本地提交；未 Push、未 Merge、未部署 |
| 真实 PostgreSQL / ACL / Role / OAuth / Keycloak / 真实 API 联调 / 部署 | 均 `NOT_GRANTED`，本次未实施 |
| 包状态 | `PACKAGE_PUSHED_FOR_OWNER_REVIEW` |

## 审核目的与范围

本审核包将 WO-04 阶段 B 最小本地只读实现的交付材料原样放入审核仓库，供 Owner/独立复核方核对实现范围、合同映射、测试记录、只读/认证边界及披露事项。本次不修改业务源码、不重跑真实环境操作、不触碰业务源仓库远端、不修改冻结合同或阶段 A 验收记录；本包和复核意见均不构成 Owner 验收。

审核范围严格限定于：

- API-05 `GET /parser-runs/{parser_run_id}`；
- API-06 `GET /parser-runs/{parser_run_id}/artifacts`；
- Parser Run 历史列表 `GET /document-versions/{version_id}/parser-runs`；
- 本地合成数据、严格 DTO、只读查询、分页/排序/cursor、Scope/可见性/错误处理、必要审计及本地自动化测试。

## 交付材料索引（`DELIVERY/`）

1. 六份交付报告：
   - `WO04_STAGE_B_REVIEW_REQUEST.md`：交付审核请求；
   - `WO04_STAGE_B_IMPLEMENTATION_SUMMARY.md`：实施摘要、Git 状态与验证结果；
   - `WO04_STAGE_B_CONTRACT_MAPPING.md`：冻结合同条款到实现与测试的逐项映射；
   - `WO04_STAGE_B_TEST_REPORT.md`：测试环境、结果、覆盖与未执行项；
   - `WO04_STAGE_B_READONLY_AUTH_BOUNDARY_REPORT.md`：只读、认证、可见性与审计边界；
   - `WO04_STAGE_B_DISCLOSURES_AND_OPEN_ITEMS.md`：披露 D-01～D-14、待确认解释与未关闭事项。
2. `RAW_LOGS/`：4 份原始日志（WO-04 定向 20 passed、`tests/business_read` 48 passed、非 PostgreSQL 全量 173 passed/11 deselected、`compileall` exit 0）。
3. `SOURCE/`：6 个新增文件的源码副本（与业务源提交 `5cd3ed71...` 一致）。
4. `REFERENCE/`：冻结合同、阶段 A Owner 验收记录、更新为 `OWNER_GRANTED` 的阶段 B 授权申请副本。
5. `GIT_STATE.txt`、`COMMANDS_AND_EXIT_CODES.txt`：Git 父基线/文件变更状态、完整验证命令与退出码、11 个 deselected PostgreSQL 测试名。
6. `SHA256SUMS.txt`、`SHA256SUMS_VERIFICATION.txt`：原交付包 21 个文件 SHA-256 清单与 21/21 复算记录。
7. `00_FILE_MANIFEST.md`：本审核包文件角色清单。

包根另行提供 `SHA256SUMS.txt`（覆盖 `REVIEW_REQUEST.md` 及 `DELIVERY/` 全部文件）与 `SHA256SUMS_VERIFICATION.txt`（包根及嵌套清单复算记录），以及 `.gitattributes`（`* -text`）。

## 关键事实与保留披露

- 实施严格限定为新增 6 个文件；`git diff --name-status 5d744464... HEAD` 全部为 `A`，未修改任何已验收 S2 既有文件；S2 API-01～04 路由在本地 app 上回归 smoke 通过。
- API-06 落实 Owner 附加约束：返回的每个 Artifact 的 `parser_run_id` 非空且等于请求的外部 Run ID；版本级 `parser_run_id=null` Artifact 与其他 Run 的 Artifact 排除；匹配 Run 但 document/version 不一致返回 503 `DEPENDENCY_UNAVAILABLE`。
- QC Warning 方案 A：`warnings` 固定 `[]`，不透传原始 warning；`warning_count` 采用本地可信完整性判定（`COMPLETED` + 显式合法 QC 状态 + 64 位十六进制 manifest 摘要 + warning 列表），无法确认时返回 `null`，未读取真实 QC 文件；`PASS_WITH_WARNINGS` 空列表或 `PASS` 非空列表返回 `null`（披露 D-02）。
- 当 `qc_status is None` 时整个 `qc_summary` 返回 `null`（合同 §5.2/§5.3 解释，披露 D-03）；未伪造状态或字段。
- Admin BFF 历史读取也执行当前版本指针完整性检查，损坏指针返回 503 fail-closed（C-04 与 §7.5 的保守解释，披露 D-04）。
- 全部测试使用内存合成存储与合成 token；未连接真实数据库、未进行真实认证/网络/存储访问、未执行真实 API 联调、未 Push/Merge/部署业务源仓库；11 个既有 PostgreSQL 测试显式 deselect，未执行（披露 D-01、D-11）。
- 当前未自行登记 Owner 验收结论，状态保持 `COMPLETED_PENDING_OWNER_REVIEW`；后续真实环境与任何范围扩展均需 Owner 单独授权。

## 请求核对事项

请审阅并核对（可给出 `PASS` / `PASS_WITH_DISCLOSURE` / `BLOCKED` 等复核意见；复核意见不替代 Owner 验收）：

1. 审核包内文件与 SHA-256 清单一致，源码副本与本地实施提交 `5cd3ed71...` 内容一致；
2. 仅新增 6 个文件、未修改已验收 S2 文件，范围未超出阶段 B 授权；
3. API-05、API-06、历史列表的字段白名单、排除字段、外部 `pr_` ID、分页/排序/cursor、Scope/可见性/错误 envelope 与冻结合同一致；
4. API-06 落实 `parser_run_id` 非空且匹配请求 Run ID、版本级 null 排除及关联不一致 503；
5. QC Warning 方案 A、外部 ID 隔离、Admin/普通 BFF 版本访问限制、三闸门与解绑文档不可见、只读与审计边界符合合同；
6. 测试日志与命令/退出码一致（定向 20 passed、business_read 48 passed、非 DB 全量 173 passed / 11 deselected、compileall exit 0）；
7. 对 D-02/D-03/D-04 的解释是否可接受，或是否需 Owner 明确口径后再做后续修订；
8. 未执行真实数据库/认证/存储/联调/Push/Merge/部署，且未自行登记 Owner 验收。

## 结论边界

本审核包仅交付阶段 B 本地合成实现与证据，状态为 `COMPLETED_PENDING_OWNER_REVIEW`。Owner 可决定接受、附披露接受或要求修订；复核/验收不自动授权阶段 C、真实 PostgreSQL/ACL/Role、OAuth/Keycloak、真实 API 联调、业务源仓库 Push/Merge 或部署。
