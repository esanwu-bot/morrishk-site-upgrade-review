# R2（F-03 修复）文本快照清单与工作树精确重建说明

本说明回应 Reviewer 复核环境限制：GitHub 文件读取接口可读取文本（或返回 Base64），但无法把增量 bundle 二进制分片还原到本地 Git 对象库。本目录在不依赖 bundle 的前提下提供两类纯文本材料：

1. **`source_snapshots/admin/...`（6 个文件完整文本快照）**：通过 `git show 2b4ae719bfc96aedb02633b51cf39a9570971331:<path>` 直接导出 Git blob 原始字节（纯 LF、0 个 CR 字节），并与 `2b4ae71` 内对应 blob 的 `git hash-object` 逐个比对一致。目录父级 `.gitattributes` 为 `* -text`，Git 克隆/检出不会对这些文件做 CRLF 转换。
2. **`R2_vs_b31222e.patch`**：从 `b31222ee4920c248085c61b5984b315054f9e752` 到 `2b4ae719bfc96aedb02633b51cf39a9570971331` 的完整 unified diff（23,419 字节，纯 LF），供直接阅读代码差异或在干净 `b31222e` 上 `git apply`。

---

## 1. 固定提交与树对象标识

- 应用提交：`6372f4817140ed958125af7fc9a45e711b9179ea`
- 测试提交（分支 HEAD）：`2b4ae719bfc96aedb02633b51cf39a9570971331`
- 其父提交（R1 测试 HEAD，Reviewer 本地已恢复）：`b31222ee4920c248085c61b5984b315054f9e752`
- **`2b4ae71` 的 Git Tree SHA-1：`bea919ea087ca48d01a989580a0b1ca06c979606`**

自 `b31222e` 至 `2b4ae71` 之间**仅变更以下 6 个文件**（无新增/删除/重命名文件，无权限 mode 变化）：

| 文件路径（相对仓库根） | 字节数 | SHA-256（文件原始字节） | Git blob SHA-1 |
| --- | ---: | --- | --- |
| `admin/README.md` | 11543 | `496ddf976d725fdbe72218d02e2b7f8feb4a9a533b807ce35adca3e76eafc9eb` | `e3277343b248c6def6b2e95c5bed52a44e81d41c` |
| `admin/src/dsbit_admin/app.py` | 21283 | `01ae5eab7835e7d3470a9007138cc1ae8f89b5439449e753421b3edd5ccaa3d7` | `f6826a7bb249039c9376b09c34b33b7d939d683d` |
| `admin/src/dsbit_admin/business_api.py` | 16373 | `27452de8b2382f271358382c524ef8735e102546a6bae3a6570dffe6ae495b21` | `2e16bdf8a7a3d5ed1382fe29c9496657fba03816` |
| `admin/src/dsbit_admin/service.py` | 70703 | `7e378fbff8f1ed0a3c976e5136e9f9ec38b8a6e63a6efa0ff3e4c74bfc3d9af2` | `4968a2161c1b1563983dc9c49e108003598995d2` |
| `admin/src/dsbit_admin/static/app.js` | 58395 | `cab3789b3d7a61cab3c85254aacd2ee165854bc2b6b36f50669ef4a89ae63e9c` | `4bcde0baf611e387dd7ffcca8b2d6f64b2185314` |
| `admin/tests/test_r1_review_fixes.py` | 20780 | `d4f5cc59f42085a2af1e2ea264f08b6e406ad37fb050b95823f61453580cca80` | `25c22fd866d167f42aee9d61306bab8fade8f9a3` |

补充：`R2_vs_b31222e.patch` 的 SHA-256 为 `8e713efc58fa84448463456b18d29e4e030e847e6b50b855acb5f8f8500c8a57`。全部 6 个快照与 patch 也已纳入本目录 `SHA256SUMS.txt`。

## 2. 供 Reviewer 先直接做源码审查的重点位置

无需重建工作树即可用文本接口阅读 `source_snapshots/` 下文件，F-03 核心逻辑定位：

- `admin/src/dsbit_admin/business_api.py`：
  - `PublishEffectPort.set_read_guard`（约第 327 行）
  - `LocalPublicProjection`：`__init__` 保存 `_read_guard`、`_is_publicly_readable`（守卫异常时 fail-closed 返回 `False`）、`search_public` 与 `get_public` 中的过滤；`contains_public` 故意不套守卫以保持物理残留真实语义。
- `admin/src/dsbit_admin/service.py`：
  - `DsBitAdminService.__init__`（约第 151–154 行）：`self.projection.set_read_guard(self._is_publicly_readable)`。
  - `_is_publicly_readable` 与 `public_visibility_summary`（文件末尾约第 1352–1385 行）：`stage == L6` + `last_publication_sync == "SYNCED"` + `passes_triple_gate`；`public_visibility` 同时返回 `present_in_local_public_projection`（底层残留）与 `publicly_readable`。
  - `_run_publication_effect`（约第 1202–1252 行）：双故障时 `MISMATCH` + `FAILED` 任务 + 兜底 `pause` 失败不伪报成功。
  - `resolve_task`（约第 1265–1322 行）：`retry` 与 `manual_resolved` 分支（`manual_resolved` 不清 `p.last_publication_sync`）。
- `admin/src/dsbit_admin/app.py`：`search_preview`（约第 445–461 行）只取 `service.projection.search_public(...)`。
- `admin/tests/test_r1_review_fixes.py`：F-03 部分（约第 137–320 行）覆盖双故障公开搜索/详情拦截、L4/L7/L8 三动作参数化、持续故障重试、`manual_resolved` 不恢复可读、`L6` 阶段不变仅 `MISMATCH` 不公开返回。

## 3. 达到完整复审标准：在本地 `b31222e` 仓库精确重建 `2b4ae71` 工作树并独立跑测试

Reviewer 此前已在本机复核仓库恢复并检出过 `b31222e`（R1 bundle 已成功 fetch 到该仓库）。以下两种方式任选其一，均已由执行方在干净 `b31222e` 工作树实测可得到 **`git write-tree` = `bea919ea087ca48d01a989580a0b1ca06c979606`**（证明重建树与提交 `2b4ae71` 的树对象逐字节完全一致，不是近似替代）：

### 方式 A（推荐）：读取 6 个文本快照覆盖到 `b31222e` 工作树

用 GitHub 文件读取接口（Contents API 的 `content` 字段做 Base64 解码写文件，保留原始字节；或将返回的纯文本按 UTF-8 **不做换行转换**写出）逐一读取以下 6 个路径（`ref` 固定为本交付所在审核提交）：

```
reviewer_packets/20261226_DSBIT_ADMIN_03_R2_F03/source_snapshots/admin/README.md
reviewer_packets/20261226_DSBIT_ADMIN_03_R2_F03/source_snapshots/admin/src/dsbit_admin/app.py
reviewer_packets/20261226_DSBIT_ADMIN_03_R2_F03/source_snapshots/admin/src/dsbit_admin/business_api.py
reviewer_packets/20261226_DSBIT_ADMIN_03_R2_F03/source_snapshots/admin/src/dsbit_admin/service.py
reviewer_packets/20261226_DSBIT_ADMIN_03_R2_F03/source_snapshots/admin/src/dsbit_admin/static/app.js
reviewer_packets/20261226_DSBIT_ADMIN_03_R2_F03/source_snapshots/admin/tests/test_r1_review_fixes.py
```

在 Reviewer 本地已含 `b31222e` 的仓库中执行（以下以 bash 为例；先把 6 份快照按原相对路径存到临时目录 `/tmp/r2-snap/` 下）：

```bash
git checkout -B review-r2-local b31222ee4920c248085c61b5984b315054f9e752
# 将 /tmp/r2-snap/admin/... 复制覆盖到当前工作区（纯文件覆盖，不依赖 git 对象库）
cp -r /tmp/r2-snap/admin/. admin/

# 1) 逐文件核对 Git blob SHA-1（与上表完全一致即证明单文件字节精确）
git hash-object admin/README.md                                  # e3277343b248c6def6b2e95c5bed52a44e81d41c
git hash-object admin/src/dsbit_admin/app.py                     # f6826a7bb249039c9376b09c34b33b7d939d683d
git hash-object admin/src/dsbit_admin/business_api.py            # 2e16bdf8a7a3d5ed1382fe29c9496657fba03816
git hash-object admin/src/dsbit_admin/service.py                 # 4968a2161c1b1563983dc9c49e108003598995d2
git hash-object admin/src/dsbit_admin/static/app.js              # 4bcde0baf611e387dd7ffcca8b2d6f64b2185314
git hash-object admin/tests/test_r1_review_fixes.py              # 25c22fd866d167f42aee9d61306bab8fade8f9a3

# 2) 校验整棵树对象哈希（必须等于 bea919ea...）
git -c core.autocrlf=false add admin
git write-tree   # 期望输出 bea919ea087ca48d01a989580a0b1ca06c979606

# 3) 独立跑测试与审查未改动部分
cd admin
python -m pytest tests/ -v --tb=short
```

### 方式 B：用纯文本 patch 在干净 `b31222e` 上应用

`R2_vs_b31222e.patch` 是纯文本 unified diff，可直接读取审查或保存为本地文件后执行：

```bash
git checkout -B review-r2-local b31222ee4920c248085c61b5984b315054f9e752
git -c core.autocrlf=false checkout -- admin   # 确保基线工作区为 LF（Windows autocrlf 环境下避免上下文换行差异）
git -c core.autocrlf=false apply /path/to/R2_vs_b31222e.patch
git -c core.autocrlf=false add admin
git write-tree   # 同样得到 bea919ea087ca48d01a989580a0b1ca06c979606
```

注：Reviewer 也可直接通过 SSH 从 Codeup 拉取分支 `feat/dsbit-admin-local-dev-wo03`（`git@codeup.aliyun.com:5f0af04d5fd102f22f6b747c/icpdf-extractor.git`），其 `HEAD` 即 `2b4ae719bfc96aedb02633b51cf39a9570971331`（若 Reviewer 环境具备外网 SSH 出站权限）。
