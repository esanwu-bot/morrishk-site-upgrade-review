# S1-D 提交关系、文件数量与 SHA-256 核验

核验工具：`00_s1d_evidence_verify.py`（仅本地文件读取与 `git rev-parse/log/diff -C` 元数据查询）。
核验结果 JSON：`01_s1d_evidence_inventory_and_hash_verification.json`。

## 1. 审核仓库提交链

审核仓库：`esanwu-bot/morrishk-site-upgrade-review`；本地审核工作树：`E:\workspace\.scratch\morrishk-dsbit-wo03-s1-c-a-rev2-review`；当前 HEAD：`e271510d32a8017589518cf423408b3b1628880a`。

| 阶段/包 | 分支 | 提交 | 父提交 | diff 文件数 | 包文件数（含目录内所有文件） | 包根 `SHA256SUMS.txt` |
|---|---|---|---|---:|---:|---|
| S1-A R2 | `review/20261231-wo-morrishk-dsbit-wo03-s1-a` | `3935eb23ddd4a2844283f6ac516c38ccbf6db2e4` | `316bd8ecaea396646564a29e55ce8932a39ef7e1` | 20 新增 / 0 修改 | 20 | 17/17 OK |
| S1-A R3 | `review/20261231-wo-morrishk-dsbit-wo03-s1-a-r3` | `6bb43af78112d535c6e488dd9130abbb958e9a3f` | `3935eb23ddd4a2844283f6ac516c38ccbf6db2e4` | 21 新增 / 0 修改 | 21 | 18/18 OK |
| S1-A R3 手册同步 | `review/20261231-wo-morrishk-dsbit-wo03-s1-a-r3-manual-sync` | `2715a21b9f5b111a6bffcc65cdca8a7073d1805b` | `6bb43af78112d535c6e488dd9130abbb958e9a3f` | 7 新增 / 0 修改 | 7 | 4/4 OK |
| S1-B2 | `review/20261231-wo-morrishk-dsbit-wo03-s1-b2` | `d973166fb448940b71e3f2f9d01a41dc813a2c10` | `2715a21b9f5b111a6bffcc65cdca8a7073d1805b` | 55 新增 / 0 修改 | 55 | 52/52 OK |
| S1-B2 LR-A | `review/20261231-wo-morrishk-dsbit-wo03-s1-b2-lr-a` | `7a7032223c16234a1f0dde0c7ab5bb3d63094254` | `d973166fb448940b71e3f2f9d01a41dc813a2c10` | 16 新增 / 0 修改 | 16 | 13/13 OK |
| S1-B2 LR-B | `review/20261231-wo-morrishk-dsbit-wo03-s1-b2-lr-b` | `48b97db5c35a9e44265b95e74c2a85e0539f05cf` | `7a7032223c16234a1f0dde0c7ab5bb3d63094254` | 27 新增 / 0 修改 | 27 | 24/24 OK |
| S1-C-A 原始 | `review/20261231-wo-morrishk-dsbit-wo03-s1-c-a` | `8dd690f7d60d31149cd11a2281d612296d68b71d` | `48b97db5c35a9e44265b95e74c2a85e0539f05cf` | 19 新增 / 0 修改 | 19 | 16/16 OK |
| S1-C-A REV1 | `review/20261231-wo-morrishk-dsbit-wo03-s1-c-a-rev1` | `1138ca6a00d11b44ff602488207ef4c62ce348c2` | `8dd690f7d60d31149cd11a2281d612296d68b71d` | 18 新增 / 0 修改 | 18 | 15/15 OK |
| S1-C-A REV2 | `review/20261231-wo-morrishk-dsbit-wo03-s1-c-a-rev2` | `e271510d32a8017589518cf423408b3b1628880a` | `1138ca6a00d11b44ff602488207ef4c62ce348c2` | 14 新增 / 0 修改 | 14 | 11/11 OK |

> 注：提交完整值均以 `01_s1d_evidence_inventory_and_hash_verification.json` 及 `git rev-parse` 为准。

### 提交关系结论

- 全部审核提交构成单线性父子链：`316bd8e → 3935eb2 → 6bb43af → 2715a21 → d973166 → 7a70322 → 48b97db → 8dd690f → 1138ca6 → e271510`。
- 每个提交相对其父提交均为**仅新增文件（A），0 修改（M）/0 删除（D）**，未改写既有审核包。
- S1-C-A 文件数量对账：原始包 19 个新增；REV1 为 18 个新增文件（14 个 `DELIVERY/` + 4 个包根文件），与 `04_file_count_reconciliation.md` 的 18 文件对账一致；REV2 新增 14 个文件，未修改原提交。

## 2. 本地证据集合 SHA-256 复算

| 本地证据集合 | 目录文件数 | 清单文件 | 复算结果 |
|---|---:|---|---|
| S1-A R3 交付 | 17 | `SHA256SUMS` | 15/15 OK |
| S1-B1 交付 | 71 | `SHA256SUMS.txt` | 68/68 OK |
| S1-B2 交付 | 51 | `09_SHA256SUMS.txt` | 50/50 OK |
| S1-B2 Ledger `EXECUTION_01` | 23 | `10_SHA256SUMS.txt` | 22/22 OK |
| S1-C-A 原始证据 | 13 | `12_SHA256SUMS.txt` | 12/12 OK |
| S1-C-A 补充 01 | 14 | `12_SHA256SUMS.txt` | 13/13 OK |
| S1-C-A 补充 02 | 10 | `08_SHA256SUMS.txt` | 9/9 OK |

> 目录文件数大于清单条目数，是因为目录内包含清单文件自身及部分说明/目录索引文件；清单所列文件的 SHA-256 全部匹配，未发现缺失或不匹配项。

## 3. 源码工作树状态

| 项 | 值 |
|---|---|
| 路径 | `E:\workspace\.scratch\dsbit-admin-wo03-s1a` |
| 分支 | `feat/wo-morrishk-dsbit-wo03-s1a` |
| HEAD | `35a8e8c6fe96869fb3b886d0abaa67945f903160`（R3 手册同步） |
| 父提交 | `d2602650246c0455ad6004159d7d78b5a7b511e4`（R3） |
| 工作区 | 干净（`git status --short` 为空） |

## 4. 证据链观察项

- **S1-B1 无单独审核包提交**：审核仓库提交链中未发现独立 S1-B1 审核分支/包；S1-B1 的交付与接受依据为本地 `wo-morrishk-dsbit-wo03-s1b1-delivery-01`（执行报告、68 项交付清单、日志与真实 PostgreSQL 验证输出），并在 S1-B2 授权申请及 Ledger 工单中被引用。属于证据链归档观察项，不据此认定 S1-B1 缺失或失败，也不补造不存在的审核提交。
