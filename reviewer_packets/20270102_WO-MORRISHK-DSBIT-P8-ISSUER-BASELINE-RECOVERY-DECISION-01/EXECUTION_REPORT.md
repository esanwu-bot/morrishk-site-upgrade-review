# EXECUTION REPORT — WO-MORRISHK-DSBIT-P8-ISSUER-BASELINE-RECOVERY-DECISION-01

- 工单：`WO-MORRISHK-DSBIT-P8-ISSUER-BASELINE-RECOVERY-DECISION-01`（只读技术决策分析）
- 执行：TRAE；执行日期：2027-01-02（Asia/Shanghai）
- 性质：只读复核与决策分析；**未执行任何恢复实施、未启停 Keycloak、未调用 Admin REST、未做任何 HTTP/端口/进程探测、未读取 H2/Realm JSON/Secret/凭据内容、未修改 F:/E: 任何文件**
- 技术结论摘要：根因与证据链总体成立，但既有材料存在若干需要降级或更正的表述；**有条件首选 A1（直接启用 F: 原实例）**，其恢复能力本身仍为 `NOT_VERIFIED`；A1/A2/B/C1/C2 全部 `NOT_DECIDED`，恢复实施与 P9 均 `NOT_GRANTED`。

## 1. 执行范围与材料来源

只读查阅：

1. 审核仓库 P8 证据链：
   - REV1 `0868cee05dd0ea4089f82388a83389d791010756`
   - REV2 `42f57ed54f4fb87ffb475ffcd2c1c0d7088d0ed3`
   - 书面说明 `fa5ed9592ca89780540fae7c9c789fd0e58d01fb`
   - Owner 修订中列出的 `23e6c7cb5e51353fe6a156f77f915662ea7561ce`（见 §4 证据链矛盾说明）
2. 审核仓库 Issuer 根因 packet：`9cfeabcdc0e5c277f4a97029307df70952e6b491`（`WO-MORRISHK-DSBIT-P8-ISSUER-ROOT-CAUSE-01`）中的 D1/D2/D3、审核请求与公开探测证据摘要。
3. 本地既有证据：
   - `E:\workspace\.scratch\q10cd_decision_briefs\Q10C_ISSUER_DECISION_BRIEF.md`（D1/D3 引用；Q10a realm=`dsbit-business-api`、Q10c issuer OPEN）
   - `E:\workspace\.scratch\product-read-local-integration-evidence\P1_ENVIRONMENT_RUNTIME_BASELINE.md`（预期 Issuer）
   - P8 书面说明与冲突分析中的 Q10/P1/历史 packet 引用。
4. F: 原部署只读元数据与非敏感文件：
   - `F:\DsBit-Keycloak\` 目录/文件路径、名称、大小、时间戳；
   - `F:\DsBit-Keycloak\backups\keycloak-backup-acceptance.zip` 存在性/大小/SHA-256/归档目录清单；
   - `F:\DsBit-Keycloak\backups\keycloak-backup-acceptance\backup_manifest.json`、`keycloak-backup-acceptance.zip.sha256`、若干 `restore-*` manifest；
   - `F:\DsBit-Keycloak\app\keycloak-26.8.4\version.txt`、`data\keycloak` 文件元数据。
5. E: 部署只读元数据与非敏感配置：
   - `E:\workspace\keycloak-local\` 目录/文件元数据；
   - `E:\workspace\keycloak-local\keycloak-26.8.4\conf\keycloak.conf`（全注释、无 realm/import 生效项）；
   - `version.txt`（26.8.4）。

未执行：任何脚本（含 dry-run/只读模拟）、任何 Keycloak 启停/恢复、任何 Admin REST、任何 HTTP 探测（Discovery/JWKS 等）、任何端口/进程/服务检查、任何 H2/Realm JSON/Secret 内容读取、任何数据库/配置/代码修改、任何业务仓库 Git 操作。

## 2. 状态口径（按 Owner 修订严格执行）

| 项目 | 状态 |
|---|---|
| P8 执行事实及披露 | `OWNER_ACCEPTED_WITH_DISCLOSURE`（原 REV1 执行方建议的 `PASS_WITH_DISCLOSURE` 已在 REV2 撤回） |
| P8 独立复核 / 最终验收 | `BLOCKED / PENDING`（不得表述为通过） |
| Issuer 根因只读交付 | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| `dsbit-business-api-local` | 未获 Owner 批准为 Issuer 基线 |
| Owner 冻结 Issuer 基线 | `http://127.0.0.1:8081/realms/dsbit-business-api` |
| P8 是否可解除 BLOCKED | 否；须先完成基线恢复并使 Discovery `issuer` 与基线逐字符一致，再另行评估 |
| P9 | `NOT_GRANTED` |

## 3. 根因复核结论

### 3.1 证据支持的核心事实

| 结论 | 状态 | 依据 |
|---|---|---|
| 本机存在两套独立本地 Keycloak 部署：F: 原部署与 E: 第二部署 | `CONFIRMED`（既有证据 + 本轮 F:/E: 元数据核对） | F:\DsBit-Keycloak 与 E:\workspace\keycloak-local 均存在，版本均为 26.8.4；H2 文件各自独立 |
| F: 原部署交付时 Realm 为 `dsbit-business-api`，与 Q10a 一致 | `SUPPORTED_WITH_DISCLOSURE` | 根因 D1/D3 引用原交付文档/配置摘要/验收证据；本轮未读取原交付目录（Doubao 目录不在允许只读范围），未读取 F: H2 内容 |
| E: 第二部署的 Realm 为 `dsbit-business-api-local`，`-local` 来自 N2b 实施命名 | `SUPPORTED_WITH_DISCLOSURE` | D1/D3 引用 `n4a_setup.py`、项目记忆 N2b、secrets mtime、审核仓 pickaxe `6a1199a`；本轮未独立读取 N1/N2 原文或 E: H2 |
| E: 部署配置/启动参数不声明 Realm；Realm 名唯一载体为 H2 数据 | `CONFIRMED`（本轮核对 `conf\keycloak.conf` 无生效项、无 realm/import；D1/D3 引用启动参数无 `--import-realm`） | 启动参数/PID 属既有记录，本轮未做进程/端口检查 |
| 基线 Realm `dsbit-business-api` 在 E: 实例不存在（404） | `SUPPORTED_WITH_DISCLOSURE` | D1/D3 2027-01-02 17:24:55 公开探测记录；P8 书面说明与 `P8_APPROVED_ISSUER_PROBE.txt` 亦记录 404；本轮禁止 HTTP 探测，未重测 |
| P8 误把 P4 执行期基线当批准基线，未对照冻结 Issuer 校验 | `CONFIRMED` | P8 REV2 `42f57ed` 自认并撤回；书面说明 `fa5ed95` |
| 历史 JWT claims packet（`9035f75`）称 `-local` 属 Owner 已接受 B-5 偏差，与 Owner 裁定冲突 | `CONFIRMED`（矛盾存在） | P8 书面说明登记；无 Owner 裁定文书支撑，不采用为基线依据 |
| 当前 8081/Keycloak 进程状态 | `EXISTING_RECORDED_EVIDENCE` / `NOT_VERIFIED`（当前实测） | D3 §2 记载 17:34 PID 28728 运行；D3 终态补充记载 18:21 三服务已不存在（Owner 确认关闭 TRAE）；本轮禁止端口/进程检查，故仅作为既有记录，不表述为本轮实测 |

### 3.2 F:/E: 部署与备份核对发现（本轮只读）

- **F: 原部署**：`F:\DsBit-Keycloak\` 存在；`app\keycloak-26.8.4\version.txt` = 26.8.4；`data\keycloak\dsbit_auth.mv.db` 存在（2,072,576 B，mtime 2026-12-25 13:48:29）、`dsbit_auth.trace.db` 存在（135,394 B，mtime 2026-12-25 12:50:48）；`data\` 下另有 4 组 `keycloak.pre-restore-*` 与 1 组 `keycloak.failed-h2-keyword-*` 目录（仅列元数据）；`secrets\local-secrets.env` 存在（386 B，mtime 2026-12-25 13:40:32，**内容未读取**）。
- **F: 缺失项**：`F:\DsBit-Keycloak\scripts` 与 `F:\DsBit-Keycloak\docs` **不存在**（`os.path.exists=False`）。D2 中提及的 `start/stop/status/backup/restore-keycloak.ps1`、`docs\operations.md` 不在 F: 部署目录内；D1/D3 记载这些属于原交付包（Doubao 交付目录）。本轮按只读边界未访问该 Doubao 目录，因此这些脚本/文档的当前可读性、可执行性与路径适配情况为 `NOT_VERIFIED`。
- **E: 第二部署**：`E:\workspace\keycloak-local\` 存在；`keycloak-26.8.4\version.txt` = 26.8.4；`conf\keycloak.conf` 1,151 字节，全部为注释（有效配置行 0），无 realm/import 配置；`secrets\` 仅列文件名/mtime（未读内容）；E: 部署目录内无 start/stop/backup/restore 运维脚本（仅有 Keycloak 安装件与 `keycloak-26.8.4.zip`）。
- **F: 备份 ZIP**：存在 419,289 B（mtime 2026-12-25 13:41:18）；实测 SHA-256 = `5bb906cb8482496584ba8ff6945ca971d90a42838d576d00527a005f73a650ad`，与 `.sha256` 记录及 D1/D3 一致；归档目录清单仅 3 项：`keycloak/dsbit_auth.mv.db`（2,076,672 B）、`keycloak/dsbit_auth.trace.db`（135,394 B）、`backup_manifest.json`（752 B）；未解压/未读取归档内容。
- **备份与当前数据差异**：备份 manifest 记录 H2 大小 2,076,672 B、sha256 `136d5784…`，而当前 F: `dsbit_auth.mv.db` 为 2,072,576 B、mtime 13:48:29（晚于备份 13:41:18）；二者不是同一字节状态；备份仅为认证数据库快照，manifest 明确注明 **secrets 不复制进归档**（单独保存在 `F:\DsBit-Keycloak\secrets`）。详见 `BACKUP_RECOVERABILITY_ASSESSMENT.md`。

### 3.3 既有根因报告中的过度表述（本工单重新定级）

1. D1 §6.3“原 Realm 数据完整/可恢复性：存在且良好”、D2“可恢复性最强/原 Realm 数据完整”：
   - 文件存在性、大小、mtime、备份 ZIP 哈希一致性：`CONFIRMED`；
   - 原 Realm 内容级完整性（Realm/Client/用户/密钥是否完好）：`NOT_VERIFIED`（未读取 H2，未启动 F:）；
   - 实际恢复能力（能否从备份或当前 F: 数据成功恢复并启动）：`NOT_VERIFIED`（本工单禁止恢复/启动；历史 restore 目录/验收记录存在但本轮未独立复验）。
2. D2 “E: 实例 PID 28728 已停止、8081 空闲（18:21）”：仅作为 `EXISTING_RECORDED_EVIDENCE`；本轮未做端口/进程检查，当前状态 `NOT_VERIFIED`。
3. D2 “F: 自带 start/stop/backup/restore 脚本”：本轮核对 F:\DsBit-Keycloak 无 `scripts/`、`docs/`；脚本位于原交付包（Doubao 目录，未访问），故 A1/A2 的脚本可用性 `NOT_VERIFIED`。
4. D2 的方案建议（优先 A1）仅作为历史建议，本报告独立分析后给出有条件首选（见 §5），不构成预设或 Owner 决策。

## 4. 证据链矛盾与出处说明（按工单要求列明，不择优解释）

1. **`23e6c7c` 的归属与 Owner 修订中的“P8 证据链”不一致**：
   - Owner 修订 §A 将 `23e6c7c` 列为 P8 证据链的“PM 证据更新”；
   - 实际 git 核对：`23e6c7cb5e51353fe6a156f77f915662ea7561ce` 位于灾备审核分支 `review/20270102-wo-dsb-morrishk-disaster-recovery-01`，提交说明为 `docs(review): record PM creation and sync for WO-DSB-MORRISHK-DISASTER-RECOVERY-01 (pm_id=44)`，父提交 `74f3898`；**不是** P8 分支提交。
   - P8 分支（`review/20270102-wo-morrishk-dsbit-product-read-p8-local-integration-final-acceptance-01`）实际链为：`0868cee`（REV1）→ `42f57ed`（REV2）→ `fa5ed95`（书面说明），worktree `wo-morrishk-dsbit-product-read-p8-review` 位于 `fa5ed95`。
   - 本报告按 Owner 要求保留对 `23e6c7c` 的引用，但标注为**跨工单 PM 证据**，不作为 P8 验收结论或基线恢复依据。
2. **F: 运维脚本/文档位置**：D2 表述易被理解为 F: 部署自带 `scripts/`/`docs/`；本轮实测 F:\DsBit-Keycloak 无这两个目录，D1/D3 记载其位于 Doubao 交付目录。A1/A2 实施前需 Owner 明确交付包目录访问/脚本核验授权。
3. **8081/实例状态时间差**：D3 §2 记录 17:34 E: 实例 PID 28728 运行；D3 终态补充记录 18:21 三服务均已不存在（Owner 确认关闭 TRAE）。两者均为既有记录，不冲突但不得混为当前实测；当前状态 `NOT_VERIFIED`。
4. **D2 备份“可恢复性最强”与“恢复未验证”**：D2 以文件存在与哈希一致支撑“可恢复性最强”；本工单按 Owner 修订重新定级为“备份存在性与校验一致 `CONFIRMED`，恢复能力 `NOT_VERIFIED`”。
5. **历史 `9035f75` 表述与 Owner 裁定冲突**：JWT claims packet 称 `-local` 属“Owner 已接受 B-5 偏差”，无 Owner 裁定文书；不采用。

## 5. 方案比较摘要与推荐

完整九维度对比见 `RECOVERY_OPTIONS_COMPARISON.md`；原始定义保留 A1/A2/B/C1/C2，未重命名或合并。

| 方案 | 核心 | 主要优点 | 主要风险/缺口 | 结论状态 |
|---|---|---|---|---|
| **A1** 启用 F: 原实例作为本地 product-read AS | 在 8081 启动 F: 原部署，直接使用原 `dsbit-business-api` Realm | 唯一直接恢复原 Realm 数据、issuer 天然等于冻结基线；数据在盘、版本一致、备份哈希一致 | 需 Owner 授权启停/8081 归属；交付脚本不在 F:（位置/可执行性 `NOT_VERIFIED`）；F: 启动与恢复能力未验证；E: 停用影响 Admin 线与 product-read 既有 `-local` 配置；需在基线 Realm 重建 product-read Client/Scope/Mapper/Secret；备份早于 H2 最终写入且不含 secrets | 推荐（有条件）；恢复能力 `NOT_VERIFIED` |
| **A2** 从 F: 导出 Realm JSON 导入 E: | 启动/借用 F: 导出，再导入 E:，E: 并存两 Realm | 保留 `-local` 与 Admin 线；E: 实例继续使用 | 导出物含 Realm 密钥与 Client Secret（高敏）；需 Admin REST 导出/导入及 Secret 管控；E: 运行状态/启动方式未核实；导入后兼容性与验收需复跑 | 次选；高敏前置未授权 |
| **B** 基于原始配置重建基线 Realm | 用原 `configure-keycloak.py`/`oauth2-configuration.md` 在目标实例新建 `dsbit-business-api` | 不依赖 F: 运行；不触碰 `-local`；纯新增 | 原配置脚本/文档位于 Doubao 交付目录，本轮未访问、适配与可用性 `NOT_VERIFIED`；需重新生成 Secret；属重建非恢复；KC-01～KC-14 复验成本；TTL 270s/Full scope allowed 偏差复现 | 备选；前置证据不足 |
| **C1** Owner 正式将 `-local` 定为新基线 | 书面改基线并同步更新配置/契约/审核留档 | 无恢复动作、改动最小 | 推翻既有 P8 复核裁定；与冻结基线冲突；`-local` 与原基线的 Client/配置语义不同（TTL/Full scope allowed 等偏差仍在）；需改 BFF/DsBit issuer 配置 | 不推荐；与 Owner 现行裁定冲突 |
| **C2** 按契约新建基线 Realm | 以“新基线”名义新建 Realm（与 B 重叠） | 可得到名为 `dsbit-business-api` 的新 Realm | 本质是新建而非恢复原 Realm；需 Owner 正式新基线决策 + Admin REST 写 + Secret 生成；治理成本高于 B，且与 B 高度重叠 | 不推荐；需新基线决策 |

**技术推荐（仅建议，不是 Owner 决定/实施授权）**：有条件首选 **A1**。

- **首选理由**：A1 是唯一直接使用原 F: `dsbit-business-api` Realm 数据的路径，issuer 无需配置即与冻结基线逐字符一致；F: 数据与版本（26.8.4）在盘，验收备份哈希校验一致；对 E: 的 `-local` 数据无删除/修改操作；回退路径清晰（停 F:、恢复 E: 原部署）。
- **不选其他方案的理由**：A2 需要处理含密钥/Secret 的 Realm 导出导入且依赖 F: 导出；B 属重建、依赖未验证的交付配置脚本且会重新生成 Secret；C1 与 Owner 现行裁定直接冲突且不消除配置差异；C2 与 B 重叠、属新基线治理决策而非恢复原 Realm。
- **A1 必要条件（均须 Owner 另行明确授权/确认）**：
  1. Owner 决定 8081 归属（F: 接管；E: 是否保持停止或另行安排）及 Admin 本地登录线（依赖 `-local`）的处置；
  2. 授权访问/核验原交付包中的 start/stop/backup/restore 脚本与文档（F: 目录无这些脚本，需明确交付包路径与只读核验或执行授权）；
  3. 授权启动 F: 实例并在启动前对 F: `data\keycloak` 做冷备份（脚本缺失时需明确备份方式与目标目录）；
  4. 授权在基线 Realm 内重建 product-read 专属配置（Client、Scope、Audience Mapper、Secret 交付），并处理 Admin 线是否另建/切换实例；
  5. 授权切换 Morrishk BFF 与 Ds Bit API 的 issuer/token endpoint 配置（从 `-local` 到基线），并安排服务重启/验证窗口；
  6. 授权按 P8 复核口径复验 Discovery（issuer 逐字符一致）、JWKS 结构、Token 签发/验签与业务链；解决/裁定已知偏差（TTL 270s vs 300s、`Full scope allowed`）。
- **尚未满足的条件**：F: 实例启动与恢复能力 `NOT_VERIFIED`；交付运维脚本位置/可执行性 `NOT_VERIFIED`；当前 8081/服务状态 `NOT_VERIFIED`；F: H2 内容级 Realm 完整性 `NOT_VERIFIED`；备份不含 secrets 且早于最终 H2 写入。
- **若 Owner 不授权启动 F: 实例或无法核验交付脚本**：建议结论退化为 `NO_RECOMMENDATION / BLOCKED`，先补充对交付包脚本与 F: 启动可行性的受限验证，再在 A1/A2/B 间选择；不得强行实施。

## 6. 限制与 NOT_VERIFIED 汇总

1. F: H2 内容、Realm/Client/用户/密钥完整性：未读取、`NOT_VERIFIED`。
2. F: 实例可启动性、备份恢复能力：未启动/未恢复、`NOT_VERIFIED`。
3. F: 交付包脚本/文档（Doubao 目录）：不在允许只读范围、未访问、`NOT_VERIFIED`。
4. E: 当前运行状态、8081 监听、PID：禁止探测、仅既有记录、`NOT_VERIFIED`。
5. E: 完整 Realm 清单：D1 已标 `NOT_AVAILABLE`；本轮未调用 Admin REST，`NOT_VERIFIED`。
6. `-local` 创建的原始 Admin API 请求：无审计记录、`NOT_VERIFIED`。
7. 备份 ZIP 内容级恢复验证、历史 restore 演练最终结果：`NOT_VERIFIED`。
8. F: `secrets\local-secrets.env` 内容与可用性：未读取、`NOT_VERIFIED`（仅文件名/大小/mtime）。
9. 既有 D1/D3 的公开探测结果（Discovery/JWKS 等）：本轮未重测，按既有证据引用并标注来源。

## 7. 交付与边界确认

- 交付文件共六份，位于审核包 `reviewer_packets/20270102_WO-MORRISHK-DSBIT-P8-ISSUER-BASELINE-RECOVERY-DECISION-01/`；本报告、方案对比、备份评估、Owner 决策登记、证据索引、SHA256SUMS。
- 未修改任何 Keycloak/Realm/Client/Secret/配置/脚本/数据库/代码；未启停服务；未做 HTTP/端口/进程探测；未执行恢复实施或 P9；未修改/提交/推送业务仓库；仅将本工单交付包推送审核仓库独立分支。
- 本报告为技术决策分析，不构成 Owner 决策或实施授权；A1/A2/B/C1/C2 均 `NOT_DECIDED`，恢复实施与 P9 均 `NOT_GRANTED`。
