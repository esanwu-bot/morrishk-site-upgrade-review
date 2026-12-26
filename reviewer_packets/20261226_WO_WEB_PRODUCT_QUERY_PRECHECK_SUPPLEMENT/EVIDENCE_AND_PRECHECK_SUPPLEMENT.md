# WO-WEB-PRODUCT-QUERY-LOCAL-01 前置核对证据补件与结论更新（响应 PRECHECK_PARTIAL）

- **编制方**：执行 Agent（本机可直接读取 Windows worktree 与 GitHub 审核仓库；与上一份“无本机访问权、未能生成文件”的反馈方不同）
- **编制时间**：2026-12-26
- **代码实施授权状态**：**仍为 `NOT_GRANTED`（`AUTHORIZATION_PENDING`）**。本次仅补证据与修正前置核对结论，**未修改任何站点/冻结仓库代码，未授权自己写代码**。
- **上一份 `PRECHECK_PARTIAL` 反馈的根因**：该反馈方明确写明“当前对话没有提供这些本地文件的可读取副本”“未能调用文件生成工具”，因此其 4 点质疑均源于无法读取本机文件或仅检索到了旧分支/旧固定快照。本补件全部用 Git 对象哈希与本机原始命令输出给出可独立复核的证据。

---

## 1. 逐项回应反馈方的 4 点质疑

### 1.1 `OD-WPA-05～15` 签署状态（反馈方称“仅检索到 05～15 为 `PROPOSED_PENDING_OWNER_SIGNATURE`”）

**事实核实：反馈方检索到的是当前分支的祖先旧快照/旧分支 HEAD，不是当前审核分支最新 HEAD。**

Git 祖先关系实测（`git merge-base --is-ancestor <commit> HEAD` 在当前审核 worktree 返回码均为 0）：

| 提交 | 时间（+0800） | 所处位置与当时 OD 签署状态 |
| --- | --- | --- |
| `6602de003ab739ef100e1eb20b6016478d859ab1` | 2026-12-25 19:51:26 | 早期固定提交：当时 `4/15` `OWNER_SIGNED`（仅 01～04），`OD-WPA-04` 第 5 项游标还是 `[ ] 同意` |
| `2c59ddb25d661d623a0af5a672a59f6fcc303b58` | 2026-12-26 09:05:05 | 固定 WP-A packet 分支 `review/20261225-morrishk-site-foundation-04-wpa` 远端 HEAD 附近版本；此时 `OD-WPA-04` 第 5 项已勾选，但 `05～15` 仍为待签 |
| `2abe413cd00d88f335bde74a5703d2597c3c0d1a` | 2026-12-26 10:44:27 | `ede1b4e` 的父提交（`05～15` 尚未回填） |
| **`ede1b4e9e3eae2779348d0c4b9dd08082f3fdc09`** | **2026-12-26 11:10:00** | **提交标题：`docs(wpa): record Owner OD-WPA-05..15 rulings and EC dispatch preparation (unsigned)`**。本次提交将 `OD-WPA-05～15` 签署块写入当前分支，并把 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 与总登记更新为 `15/15` `OWNER_SIGNED` |

- **关键核验分支**：`origin/review/20261226-dsbit-admin-02-readiness`（不是只含 `05～15` 未签状态的旧分支 `review/20261225-morrishk-site-foundation-04-wpa`）。本机 `git ls-remote` 实测远端两个分支 HEAD 见 `evidence/WORKTREE_GIT_AND_REMOTE_LOG.txt`。
- **当前分支 HEAD 的 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 第 161 行原文**（文件 blob `9ed274f9798910d7d08ae8f9d0c2c7abae4aac79`）：
  > `- **15 个 `OD-WPA-*` 决策简报**：`15/15` 均为 `OWNER_SIGNED`（`OD-WPA-01`～`04` 于 2026-12-25 会话指令记录；`OD-WPA-05`～`15` 于 **2026-12-26** 依 Owner 会话正式裁定记录，逐项选项与 Owner 原文引用见 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 及各签署块；均非 Owner 手写签名，待 Reviewer 核验）。`

#### 各 OD 当前状态与签署块唯一位置（当前分支 HEAD `9f4caed`，总登记 §1）

| 决策编号 | 决策主题 | 关联 CQ | 签署块所在文件（唯一） | 关联外部确认函（EC） | 当前状态 |
| --- | --- | --- | --- | --- | --- |
| `OD-WPA-01` | 目标系统与真实 Provider 宿主代码库 | CQ-21（关联 CQ-01） | `WPA_TARGET_SYSTEM_DECISION.md` | 无（已选 Option A，不需新平台仓库信息） | `OWNER_SIGNED`（2026-12-25，Option A + 接受 IQ-13 澄清；签署块引用见 `WPA_TARGET_SYSTEM_DECISION.md` §3） |
| `OD-WPA-02` | 数据获取架构（实时拉取 / 本地同步库 / 混合） | 关联 CQ-21、CQ-01、CQ-08、CQ-15 | `WPA_TARGET_SYSTEM_DECISION.md` | `EC-DSB-12`（撤回机制与 SLA 外部证据，仍未发送） | `OWNER_SIGNED`（2026-12-25，Mode R + 六项边界；签署块引用见 `WPA_TARGET_SYSTEM_DECISION.md` §4） |
| `OD-WPA-03` | 上游接口契约体系与端点范围选型 | CQ-01、关联 CQ-02、CQ-09 | `WPA_UPSTREAM_CONTRACT_DECISION.md` | `EC-DSB-01`、`EC-DSB-02`（仍未发送） | `OWNER_SIGNED`（2026-12-25，Option U2：Business API v1 核心端点 `GET /products/search`、`GET /products/{product_business_key}`，分类端点留待 `OD-WPA-04`；候选 v1 仍 `CANDIDATE_NOT_FROZEN`；签署块引用见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §2） |
| `OD-WPA-04` | 前台搜索、过滤、排序、分面与游标取舍 | CQ-13、关联 CQ-17、IQ-20 | `WPA_UPSTREAM_CONTRACT_DECISION.md` | `EC-DSB-01`、`EC-PM-02`（仅 exact，loose 语义不触发）、`EC-DSB-13`（分类已下线，转后续阶段） | `OWNER_SIGNED`（2026-12-25，方案 B：首版整体下线分类维度；另由 Owner 同会话明确指令“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”逐项列名采纳其余七项；签署块与逐项依据对照见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §3） |
| `OD-WPA-05` | 详情定位键与公开详情 URL 方案 | CQ-05 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-05`（未发送） | `OWNER_SIGNED`（2026-12-26，Option D1：`mpn + brand` 参数；多 Brand 返回候选；保留旧链接兼容要求；签署块引用见 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §2） |
| `OD-WPA-06` | MPN 规范化规则与统一复用 | CQ-06 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-06`（未发送） | `OWNER_SIGNED`（2026-12-26，Option N1：采用 `EC-DSB-06` 规范、单一版本化实现、保留 `mpn_raw`；签署块引用见 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §3） |
| `OD-WPA-07` | 多文档消歧与 `ProductLocator`/SYN-012 修订授权 | CQ-07 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-05`（未发送） | `OWNER_SIGNED`（2026-12-26，接受情形 1～4 处理原则 + 无可靠上游权威排序依据时不自动选定主文档 + 同意后续按本决定修订 SYN-012 相关规划文档，不构成上游数据修改或实施授权；签署块引用见 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §4） |
| `OD-WPA-08` | 价格/库存权威来源与询价制策略 | CQ-08 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-07`、`EC-PM-01`（未发送） | `OWNER_SIGNED`（2026-12-26，Option B1：首期纯询价制，不展示未经确认的价格和库存，不使用 Mock 或虚构数据补齐；展示字段真源选定列未逐项指定；签署块引用见 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §5） |
| `OD-WPA-09` | 真实发布公开策略与最小 Scope 原则 | CQ-10、关联 CQ-09、CQ-18 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-07`、`EC-DSB-10`（未发送） | `OWNER_SIGNED`（2026-12-26，Option P1：三重门 + 纵深二次过滤；公开枚举仅 `CONFIRMED`；scope 按公开读取最小必要原则；签署块引用见 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §6） |
| `OD-WPA-10` | 上游状态码到站点对外映射与防枚举 | CQ-11（关联 CQ-14） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | `EC-DSB-08`、`EC-DSB-02`、`EC-DSB-09`（未发送） | `OWNER_SIGNED`（2026-12-26，Option E1：按建议状态码映射方向处理，确保不泄露不必要的内部资源信息；签署块引用见 `WPA_SECURITY_AND_ERROR_CONTRACT.md` §4） |
| `OD-WPA-11` | 依赖故障（含空体 500）与重试/熔断策略 | CQ-12 | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | `EC-DSB-09`（未发送） | `OWNER_SIGNED`（2026-12-26，原则接受所提方向：5000ms 预算、最多一次重试及熔断参数先作为设计约束，须结合端到端耗时与故障放大风险验证后再冻结；过渡兼容行为不得成为长期不明确的契约；签署块引用见 `WPA_SECURITY_AND_ERROR_CONTRACT.md` §5） |
| `OD-WPA-12` | 产品撤回传播 SLA 目标与缓存失效模式 | CQ-15 | `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` | `EC-DSB-12`、`EC-OPS-02`（未发送） | `OWNER_SIGNED`（2026-12-26，Option S-B 方向：≤30s 暂作目标值，先取得并核验 `EC-DSB-12` 相关事实再冻结正式 SLA；验证不足时重新提交 Owner 裁定；签署块引用见 `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` §4） |
| `OD-WPA-13` | 本地 Keycloak 开发参数偏差处置 | CQ-20（本地偏差部分） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | 与 `EC-OPS-05` 域名/拓扑区分 | `OWNER_SIGNED`（2026-12-26，Option L1：本地 Keycloak 地址、TTL 自适应、文档纠正及三方逐字一致按建议处理；仅确定本地环境规划，不代表已完成服务配置或部署；签署块引用见 `WPA_SECURITY_AND_ERROR_CONTRACT.md` §7） |
| `OD-WPA-14` | 凭证保管/轮换维护窗口与生产回滚禁 Mock | O-9 / IQ-11/12 剩余（安全治理） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | `EC-OPS-04`（未发送） | `OWNER_SIGNED`（2026-12-26，接受建议的凭证轮换与回滚原则：具体执行步骤、恢复能力和非生产限制须在相应环境设计中明确并验证；回滚不得使用 Mock；签署块引用见 `WPA_SECURITY_AND_ERROR_CONTRACT.md` §8） |
| `OD-WPA-15` | IQ 治理签署闭环与决策效力顺序 | CQ-22、关联 CQ-02 | `WPA_UPSTREAM_CONTRACT_DECISION.md` | `EC-DSB-02`（未发送） | `OWNER_SIGNED`（2026-12-26，Option G3 混合：已签署的安全决策按其有效范围作为治理依据；Phase 0 的 IQ-05、IQ-09、IQ-15 仍须补齐签署并通过 Reviewer 验收；签署块引用见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §6） |

**关于“签署原件”形式的如实披露**：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2 与签署块下方注记，本项目 OD 的签署形式是**由执行方在新提交中引用 Owner 会话指令原文并标记 `OWNER_SIGNED`**（提交为 Git `unsigned`，无 Owner 手写 PDF/数字签名）。反馈方如只接受手写签名件，应明确这一点；但在本项目既定治理规则下，以下签署块与哈希即为正式登记原件，Reviewer 可直接在 GitHub 打开上述文件核对。

逐字签署块原文（`OD-WPA-04/05/07/08/10`）见 `evidence/OD_SIGNATURE_BLOCKS_EXTRACT.md`；也可直接按上表文件路径在本 GitHub 仓库对应 commit 在线查看：

- `OD-WPA-05`（`WPA_PRODUCT_IDENTITY_DECISIONS.md` L56）引用 Owner 原文：“OD-WPA-05：接受 D1。详情定位采用 `mpn + brand` 参数；多 Brand 情形返回候选，并保留旧链接兼容要求。”
- `OD-WPA-07`（同文件 L132）引用 Owner 原文：“OD-WPA-07：接受情形 1～4 的处理原则。无可靠上游权威排序依据时，不自动选定主文档；同意后续按本决定修订 SYN-012 相关规划文档。此项不构成上游数据修改或实施授权。”
- `OD-WPA-08`（同文件 L175）引用 Owner 原文：“OD-WPA-08：接受 B1。首期采用纯询价制，不展示未经确认的价格和库存，不使用 Mock 或虚构数据补齐。”（注意签署块 L172–173 同时如实保留：展示字段真源选定列未逐项指定。）
- `OD-WPA-10`（`WPA_SECURITY_AND_ERROR_CONTRACT.md` L143）引用 Owner 原文：“OD-WPA-10：接受 E1。按建议的状态码映射方向处理，并确保不泄露不必要的内部资源信息。”（L138 明确勾选 `40302` 未发布 / `410` 撤回 → 对外统一 `404 / 40401`；L139–141 明确 `429`、`403(a)`、超时、5xx → `503/50301` 且 `403(a)` 绝不映射 404。）

### 1.2 `OD-WPA-04` 游标版本口径冲突

反馈方观察正确——**确实发生过版本更新**，具体证据精确到行：

- `6602de0` 版本的 `WPA_UPSTREAM_CONTRACT_DECISION.md` 第 5 项是：
  `5. limit 上限：______（建议 ≤50）；上游游标：废除 synth: 白名单，按不透明字符串安全透传 [ ] 同意 [ ] 调整：____`（**未勾选**）。
- `2c59ddb`（提交标题 `cite Owner OD-WPA-04 7-item search-param instruction`，2026-12-26 09:05）将其更新为 `[x] 同意`，并附 Owner 原话逐字引用：
  > “其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”
- 当前分支 HEAD 上该文件第 94 行与第 98 行保持上述 `[x]` 勾选与逐字引用（文件 blob `8dfbfeb3e65305d938237c697d00e3752e816194`，完整 SHA-256 `0dd70dbadf363ae840e40ce98c2f4727075f56ce65d876d8b3d3d5100d7c9ce8`）。

### 1.3 `SyntheticDataNotice.test.tsx` 与客户端交互测试能力

- 已在本次补件中附上该文件**原始完整字节**：
  `evidence/morrishk-site/frontend/src/components/ui/SyntheticDataNotice.test.tsx`
  - 来源：`morrishk-site` commit `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`，路径 `frontend/src/components/ui/SyntheticDataNotice.test.tsx`
  - 大小：`1824` bytes，`CR=0`
  - Git blob SHA-1：`ae9b37c20ca14c25d0d8c537a75a50742f14e051`（已在本机用 `git hash-object` 对快照文件复算一致）
  - SHA-256：`59415894c7eae4d2ddf8dae9ebb9f5322134b5b569fcb0b27d1999f4977c56d9`
  - 其写法确为 `react-dom/server` 的 `renderToStaticMarkup` + `NextIntlClientProvider` 验证静态 HTML 徽标与译文。
- **接受反馈方对 `renderToStaticMarkup` 的正确批评**：它**只能证明服务端静态渲染输出，不能单独证明客户端交互**（输入变化、点击提交、加载态切换等）。前一份报告中仅将其列为可复用测试模式举例，未说明这一局限，现予补正。
- **不新增禁用依赖即可做客户端交互测试的事实依据**：随附同仓库 `frontend/vitest.config.ts` 与 `frontend/package.json` 快照——
  - `vitest.config.ts` 已配置 `test.environment = "jsdom"`、`@vitejs/plugin-react`，`react` / `react-dom` 为 `19.3.1`、`vitest` `5.1.0`、`jsdom` `31.0.1` 均已安装；
  - 因此在 `.test.tsx` 中可直接使用 `react-dom/client` 的 `createRoot` 配合 `react` 的 `act` 及原生 DOM `click`/`input` 事件做真实客户端交互测试，**无需添加 `playwright` 或 `@testing-library/react`**（继续满足 `StaticBoundaryScanTest` 对 `package.json` 的锁定断言）。

### 1.4 工作区 `HEAD` 与 `git status --porcelain` 证据

- 本补件 `evidence/WORKTREE_GIT_AND_REMOTE_LOG.txt` 记录了**实际执行的命令、退出码与完整原始 stdout**（用 `<<<STDOUT_BEGIN` / `STDOUT_END>>>` 显式包裹，避免空输出产生歧义），覆盖：
  - `morrishk-site-foundation-wt`（HEAD `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`，`status --porcelain` 为 0 字节）；
  - `morrishk-site` 主检出（HEAD `ca9a5615fe24c5882eae6e8286b0073e8afe4524`，含 2 行既有未跟踪 docs）；
  - `morrishk-site-wt-wp-sec-01a`（含既有 6 行 PHP 修改）；
  - 冻结 `dsbit-admin-03-dev`（`2b4ae719bfc96aedb02633b51cf39a9570971331`，0 字节）；
  - 审核 worktree（提交本补件前 HEAD `9f4caedc2f325d0af9b0e00a9cbbeeb0e14ef1ac`，`status --porcelain` 为 0 字节）。
- **如实边界**：本机命令输出由执行方采集；GitHub Reviewer 若需独立验证文件快照确为 `fd25ab5` 的原始 blob，可在下载 `evidence/morrishk-site/` 下任一快照后执行 `git hash-object <文件>`，与 `SNAPSHOT_PROVENANCE.json` 中记录的 `git_blob_sha1` 对比（Git blob SHA-1 是内容寻址密码学校验，伪造内容无法匹配对应 blob ID）。

---

## 2. 所有随附源码快照清单与校验方式

全部快照均用 `git show fd25ab5811f9111c24cfd9f7309bcb171f68dbf9:<path>` 原始字节写出，未经编辑：

- `evidence/morrishk-site/frontend/src/components/ui/SyntheticDataNotice.test.tsx` ← `frontend/src/components/ui/SyntheticDataNotice.test.tsx` (1824 B, git blob `ae9b37c20ca14c25d0d8c537a75a50742f14e051`)
- `evidence/morrishk-site/frontend/src/lib/api/client.ts` ← `frontend/src/lib/api/client.ts` (8972 B, git blob `5dd609865d60bb30ac3cb40330a2907798b7f692`)
- `evidence/morrishk-site/frontend/package.json` ← `frontend/package.json` (1123 B, git blob `b77f557faebb3d0ace9ada31b1855b01ec0ef704`)
- `evidence/morrishk-site/frontend/vitest.config.ts` ← `frontend/vitest.config.ts` (645 B, git blob `9f0748be70984dfeda859515ec5bca9dc381f10d`)
- `evidence/morrishk-site/tests/mockapi/StaticBoundaryScanTest.php` ← `tests/mockapi/StaticBoundaryScanTest.php` (5520 B, git blob `99dca0d632fb9089edafdeae7c09c7fa690924c8`)
- `evidence/morrishk-site/tests/mockapi/HttpApiContractTest.php` ← `tests/mockapi/HttpApiContractTest.php` (19145 B, git blob `266be7f4e7c6a30075a6a492b8c5d32a23a5b2b7`)
- `evidence/morrishk-site/controllers/api/v1/SearchController.php` ← `controllers/api/v1/SearchController.php` (5851 B, git blob `d3598c95c120fe5f65d9b8fee9ef45cc0bb21c0d`)
- `evidence/morrishk-site/controllers/api/v1/ModelController.php` ← `controllers/api/v1/ModelController.php` (810 B, git blob `34f16c69f8dc98708978b43a11dc9c6a4d7dfdd2`)
- `evidence/morrishk-site/service/products/ProductViewRepository.php` ← `service/products/ProductViewRepository.php` (644 B, git blob `1bfb832bee49fc493425cb904f5820ec43bea5c1`)
- `evidence/morrishk-site/service/products/ProductLocator.php` ← `service/products/ProductLocator.php` (1453 B, git blob `947020480390df43b3d4f94956bf984434ae5018`)
- `evidence/morrishk-site/config/api.php` ← `config/api.php` (3762 B, git blob `6b6a6a763fd94f616a318696ed62e59e4842a0c1`)

Reviewer 独立验证快照与 Git blob 一致的方法（无需信任执行方测试报告）：
```bash
# 在解压或检出本审核包后，逐个执行：
python - <<'PY'
import json, subprocess, pathlib
for item in json.loads(pathlib.Path("SNAPSHOT_PROVENANCE.json").read_text(encoding="utf-8")):
    out = subprocess.check_output(["git", "hash-object", item["packet_path"]]).decode().strip()
    assert out == item["git_blob_sha1"], (item["repo_path"], out, item["git_blob_sha1"])
print("all snapshot git blob SHA-1 match OK")
PY
```

## 3. 更新后的前置核对状态（替代反馈方 `PRECHECK_PARTIAL`）

- **证据完整度**：`PRECHECK_EVIDENCE_COMPLETE`（本次 4 项缺证点已全部给出仓库内可独立核对的对象哈希与原件快照；客户端交互测试方式的局限已修正）。
- **实施授权**：继续 **`AUTHORIZATION_PENDING` / `NOT_GRANTED`**。补证据不等于自我授权，仍需 Owner 对前一份报告中的 Q1～Q8（实施范围、基线分支与推送边界、BFF 路由契约、目录/静态测试最小断言调整、文档 ID 展示字段、E1 错误展示口径、B1 价格库存口径、不解除 WP-A `BLOCKED`）作出明确决定后才动代码。
