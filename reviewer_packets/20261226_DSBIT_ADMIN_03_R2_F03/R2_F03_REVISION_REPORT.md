# WO-DSB-ADMIN-03｜R2 定向修复复审交付报告（仅 F-03 公开读取残留）

- 工单：`WO-DSB-ADMIN-03`（`OWNER_AUTHORIZED`，2026-12-26，P0）
- 交付日期：2026-12-26
- 背景：Reviewer 对 R1（`c8c67d9` / `b31222e`）独立复核结论为 F-01、F-02、F-04、F-05 **通过**，F-01～F-05 中仅剩 **F-03 双故障下公开读取残留**需返工：当 `request_change_review` 与兜底 `pause` 同时失败时，产品已进入 L4 且 `MISMATCH`，但旧记录仍留在本地公开投影，且 `/api/business-api/search-preview` 直接读取投影未做读取时校验。
- 本轮范围：**只针对 F-03 的公开读取残留问题修复**，未触碰 F-01/F-02/F-04/F-05 的实现逻辑，未扩大本地开发功能范围。本报告为交付方自测说明，**不代表 Reviewer 复审通过或 Owner 验收**。
- 治理边界不变：WP-A `BLOCKED`、P0 `1/15`、`G-07` 未豁免；21 份 EC 仍 `PREPARED_NOT_SENT`；未触真实环境/凭据/Keycloak 注册/真实 DB/DDL，无 `/evidence`。初审与 R1 已交付目录全部原样保留。

---

## 1. 新固定提交（在 Reviewer 已持有的 R1 提交之后纯追加）

| 用途 | Commit SHA | 说明 |
| --- | --- | --- |
| R1 测试基线（未改动，本轮增量前置） | `b31222ee4920c248085c61b5984b315054f9e752` | Reviewer 本轮已恢复并复跑 76 passed |
| **R2 应用代码提交（F-03 读取防护）** | **`6372f4817140ed958125af7fc9a45e711b9179ea`** | 5 个 `admin/` 下文件：`business_api.py`、`service.py`、`app.py`、`static/app.js`、`README.md` |
| **R2 测试提交（分支当前 HEAD）** | **`2b4ae719bfc96aedb02633b51cf39a9570971331`** | 仅改 `admin/tests/test_r1_review_fixes.py`（更新 1 项 F-03 断言 + 新增 4 个测试项） |

提交链：`2b4ae71 → 6372f48 → b31222e → c8c67d9 → f278b5e → 144b9a0`。
已实测核验：
- `git diff --stat b31222e..2b4ae71`：仅 `admin/` 下 6 个文件，全部与 F-03 相关。
- 相对基线 `96ec641` 的根 `pyproject.toml` 与 `src/icpdf/**` 改动仍为空；`git diff --check` 通过，`node --check app.js` 通过。

## 2. 源码获取（无需完整历史 bundle）

### 途径 A：Codeup 直接拉取（已用 SSH 非强制推送更新）

- 远端：`git@codeup.aliyun.com:5f0af04d5fd102f22f6b747c/icpdf-extractor.git`
- 分支：`feat/dsbit-admin-local-dev-wo03`，`git ls-remote` 实测远端 HEAD = **`2b4ae719bfc96aedb02633b51cf39a9570971331`**（非强制快进 `b31222e..2b4ae71`；Codeup `main` 未动，仍为 `853a80dd664c79ef90baaac53eefb9bbc2155dde`）。
- 在 Reviewer 已有本地仓库中：`git fetch git@codeup.aliyun.com:5f0af04d5fd102f22f6b747c/icpdf-extractor.git feat/dsbit-admin-local-dev-wo03` 后 checkout `2b4ae71...` 即可。

### 途径 B：审核仓库内轻量增量 bundle（仅 5,597 字节）

- 文件：`reviewer_packets/20261226_DSBIT_ADMIN_03_R2_F03/dsbit-admin-wo03-r2-f03.bundle`
- SHA-256：`3cf41403b750eea1f0124392fdb4f543c2009a916a5084ab6dd307a88129869f`
- 前置依赖：`b31222ee4920c248085c61b5984b315054f9e752`（Reviewer 本地已恢复该提交，`git bundle verify` 实测通过）。

在 Reviewer 已恢复 R1 的本地仓库中执行：

```bash
git fetch /path/to/dsbit-admin-wo03-r2-f03.bundle feat/dsbit-admin-local-dev-wo03
git rev-parse FETCH_HEAD   # 必须等于 2b4ae719bfc96aedb02633b51cf39a9570971331
git checkout -b review/dsbit-admin-03-r2-f03 2b4ae719bfc96aedb02633b51cf39a9570971331
```

## 3. F-03 公开读取残留修复说明（对应 Reviewer 4 点建议）

修改点（`business_api.py`、`service.py`）：

1. **非公开阶段在读取路径实时校验（对应建议 1）**：`LocalPublicProjection` 新增 `set_read_guard` 与内部 `_is_publicly_readable(product_id)` 回调（在 `PublishEffectPort` 基类提供默认方法，兼容自定义投影）。`DsBitAdminService.__init__` 自动将服务层的实时判定函数绑定到注入的 `projection`（包括测试传入的 `LocalPublicProjection` 实例）。公开搜索与公开详情读取都要求当前 `lifecycle_stage == L6`（因此进入 `L4`、`L7`、`L8` 等非公开阶段后即使底层投影条目未删成，也不会被公开查询返回）。
2. **`last_publication_sync != SYNCED` 不返回（对应建议 2）**：同一读取守卫同时要求 `last_publication_sync == "SYNCED"` 且 `passes_triple_gate`（身份 `CONFIRMED` 且 `active`）；守卫自身任何异常一律 fail-closed 返回不可读。
3. **公开搜索与详情查询双层拦截（对应建议 3）**：
   - 公开搜索：`LocalPublicProjection.search_public(...)`（`/api/business-api/search-preview` 唯一数据来源，`app.py:447`）在保留原 `public_gate` 标记过滤基础上，对每条记录执行实时守卫，按 MPN 与 Brand 组合查询均不会返回残留项。
   - 公开详情查询：`LocalPublicProjection.get_public(product_id)` 同样执行实时守卫，残留项返回 `None`。
   - 管理端详情 `public_visibility` 新增 `publicly_readable`（对 `R1/R2/R3/R5` 与 `R4` 均返回），前端同步区分显示“本地投影底层残留”与“公开查询实际可读”；`/api/business-api/search-preview` 响应新增只读说明字段 `public_read_guard: "L6_AND_LAST_PUBLICATION_SYNCED_AND_TRIPLE_GATE"`（原有 `local_public_projection_items` 结构不变）。
4. **不伪称撤下成功、保留 `MISMATCH` 与对账任务（对应建议 4）**：底层物理存在性方法 `contains_public(product_id)` **保持原语义**（仅查底层 `_items` 是否存在，不套读取守卫），因此双故障下管理端 `present_in_local_public_projection` 仍如实为 `True`、对账任务保持 `FAILED`/`MISMATCH`；`manual_resolved` 仅改任务状态为 `MANUAL_RESOLVED`，**不会清除产品的 `MISMATCH`**，产品仍不可被公开查询读取；只有故障消除后 `retry` 真正移除投影并核验一致才恢复 `SYNCED`。

## 4. 测试覆盖变更（新增 4 个测试项，共 80 项全过）

`admin/tests/test_r1_review_fixes.py`：

- 更新 `test_f03_change_review_total_outage_keeps_mismatch_and_blocks_public_reads`（原 `..._exposes_unconfirmed_visibility`）：保留 `present_in_local_public_projection is True`（物理残留如实记录）与 `MISMATCH`/对账断言，改为**同时断言公开读取全部被阻断**（`get_public is None`、`search_public == []`、HTTP `search-preview` 返回空列表、`publicly_readable is False`）。
- 新增参数化测试 `test_f03_double_fault_blocks_public_search_and_detail_for_nonpublic_stages`（3 个测试项：`request_change_review`→L4、`pause`→L7、`revoke(OPERATOR_HOLD)`→L8，均同时注入原动作故障与 `pause` 兜底故障）：
  - 验证双故障后内部阶段已变、`MISMATCH`、`contains_public` 与 `present_in_local_public_projection` 仍为 `True`（未伪称撤下）；
  - 验证 `get_public` 为 `None`、HTTP `search-preview`（含纯 `q` 与 `q+brand`）返回空列表，而同库正常 `L6`+`SYNCED` 产品仍正常返回（证明只拦截不合格项、未粗暴关闭公开搜索）；
  - 验证故障持续时 `retry` 仍 `FAILED` 且仍不可公开读；`manual_resolved` 后仍为 `MISMATCH` 且不可公开读；故障清除后 `retry` 变 `SUCCESS`+`SYNCED` 且物理残留清除，但产品仍因处于非 `L6` 阶段而不可公开读（阶段门控独立生效）。
- 新增 `test_f03_l6_mismatch_without_stage_change_is_not_publicly_readable`（1 个测试项）：模拟文档撤回联动重评估写入投影失败，产品仍为 `L6` 但 `MISMATCH` 且底层残留存在，验证 `get_public`/`search_public`/`search-preview` 全部不返回（`!= SYNCED` 门控独立生效）。

## 5. 实际测试结果（真实输出）

- **干净克隆全量 pytest**：
  - 方式：本地分支全新 `git clone --no-hardlinks -c core.autocrlf=true`，实测 `HEAD = 2b4ae719bfc96aedb02633b51cf39a9570971331`、`git status --short` 为空。
  - 环境：Windows，Python `3.13.14`、pytest `9.2.0`（Reviewer 侧 Python 3.13.5 / pytest 9.0.2 独立复跑以 Reviewer 为准）。
  - 命令：`python -m pytest tests/ -v --tb=short`，退出码 `0`。
  - 结果：**`80 passed, 1 warning in 22.09s`**（R1 的 76 项基础上净增 4 项；原 `test_r1_review_fixes.py` 由 14 项变为 18 项）。原始输出：`pytest_r2_actual_output.txt`。
  - 开发工作区先行全量运行同为 `80 passed, 1 warning in 24.10s`。
- **真实 uvicorn HTTP 冒烟**（真实监听 `127.0.0.1:8101` 的 uvicorn 服务，非 TestClient，冒烟后确认服务线程退出）：
  - 文件：`smoke_r2_f03_output.txt`。
  - 结果：故障前 `search-preview` 返回 1 条且 `get_public` 非空；注入双故障后 `stage=L4`、`sync=MISMATCH`、底层 `contains_public=True` 与 `present_in_local_public_projection=True`（物理残留如实保留），但 `publicly_readable=False`、`get_public=None`、HTTP `search-preview` 返回 **0 条**；清除故障重试后任务 `SUCCESS`、产品 `SYNCED`。
