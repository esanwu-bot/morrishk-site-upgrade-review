# WO-04 阶段 B REV1 变更摘要

## 1. 基线与提交

| 项目 | 值 |
|---|---|
| REV1 本地提交 | `fb95a1a1e0b1846f8a9911855812146ce4d6fafe` |
| 父提交（初次阶段 B 交付） | `5cd3ed71db34ebcc17698bf24b361baff313acdf` |
| S2 已验收基线 | `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117` |
| 本地分支 | `feat/wo-morrishk-dsbit-wo04-stage-b-local` |
| 工作树 | 提交后干净（`git status --short` 无输出） |
| 相对初次交付变更 | 2 个文件 `M`；0 个新增文件；0 个删除；38 insertions(+), 38 deletions(-) |
| 相对 S2 基线变更 | 仍为 6 个文件 `A`；2507 insertions(+)；未修改 S2 既有文件 |

## 2. 源码变更（2 个文件，均在原 6 个授权文件内）

| 文件 | 变更 |
|---|---|
| `admin/src/dsbit_admin/business_read/wo04_service.py` | 移除 `_trusted_warning_count` 及仅用于 manifest 摘要校验的 `re` / `_SHA256_RE`；`_build_qc_summary` 在 `qc_status` 非空时固定返回 `QcSummaryDTO(status=qc_status, warning_count=None, warnings=[])`。`_validate_stored_run_fields` 的 QC 枚举校验、`qc_status is None -> qc_summary=None`、DTO 字段与 API-05/06/历史列表结构均未改变。 |
| `admin/tests/business_read/test_wo04_local_api.py` | 将既有断言中 `warning_count` 的 `0/1` 预期全部改为 `null`；新增 `test_qc_warning_count_always_null_in_local_stage`，覆盖 API-05 当前/历史/归档 Run 与历史列表所有非空 `qc_summary`：`warning_count is None`、`warnings == []`、无原始 warning 泄露。 |

## 3. 未改动的范围

- `admin/src/dsbit_admin/business_read/wo04_models.py`、`wo04_reader.py`、`business_api_v1_local_wo04.py`、`tests/wo04_helpers.py` 未改动；
- 未新增第 7 个文件；
- 未修改任何已验收 S2 文件（`git diff --name-status 5d7444646ca5a8b0efdbf0f9560aa6e4b0552117 fb95a1a1e0b1846f8a9911855812146ce4d6fafe` 仅 6 个 `A`）；
- API-05、API-06、Parser Run 历史列表的路由、DTO 字段、Scope、可见性、排序、分页、cursor、错误映射未变；
- 未连接真实 PostgreSQL/认证/存储/网络，未执行数据库或 ACL/Role 操作。

## 4. 对应 Owner 复核意见

| Owner 复核项 | REV1 处理 |
|---|---|
| D-02 修正 `warning_count` 可信来源判定 | 已按建议最小修正：本地阶段统一 `warning_count=null`，保留 `warnings=[]`，不新增字段，不读取真实 QC 文件 |
| D-03 接受披露 | 实现未改，披露保留并在 REV1 披露文档中记录 Owner 复核意见 |
| D-04 接受披露 | 实现未改，披露保留并在 REV1 披露文档中记录 Owner 复核意见 |
| D-09 补充状态更正 | REV1 `WO04_STAGE_B_DISCLOSURES_AND_OPEN_ITEMS.md` 已更正并增加状态更正记录 |
| 合同历史状态说明 | 新增 `CONTRACT_STATUS_CHRONOLOGY.md`，冻结合同原文未改写 |
