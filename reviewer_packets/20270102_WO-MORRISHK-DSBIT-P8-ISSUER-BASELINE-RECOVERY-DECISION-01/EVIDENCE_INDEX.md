# EVIDENCE INDEX

本索引列出本工单引用的既有证据与本轮只读核对结果；不包含 Secret/凭据内容。

## 1. P8 证据链（审核仓库 `E:\workspace\独立站\morrishk-site-upgrade-review`）

| 提交 | 内容 | 本工单使用方式/状态 |
|---|---|---|
| `0868cee05dd0ea4089f82388a83389d791010756` | P8 REV1 原始执行证据 packet（曾写“与 P4 基线一致 → PASS”） | 原始执行证据；其中错误 PASS 已由 REV2 撤回，不作为有效验收结论（`CONFIRMED` 其存在与撤回事实） |
| `42f57ed54f4fb87ffb475ffcd2c1c0d7088d0ed3` | P8 REV2 修正：Issuer 基线不一致 → `BLOCKED`；重分类 live 证据为未批准 Realm 配置 | 当前 P8 技术结论依据（`BLOCKED / OWNER_ACCEPTANCE_PENDING`） |
| `fa5ed9592ca89780540fae7c9c789fd0e58d01fb` | P8 书面说明（`P8_ISSUER_BASELINE_WRITTEN_EXPLANATION.md`）：`-local` 来源/时间/责任、误记 P4 基线原因、无已批准变更证据 | Owner 接受为 `OWNER_ACCEPTED_WITH_DISCLOSURE`；本工单引用 |
| `23e6c7cb5e51353fe6a156f77f915662ea7561ce` | Owner 修订列为“P8 证据链 PM 证据更新”；**实际为灾备审核分支提交**（`docs(review): record PM creation and sync for WO-DSB-MORRISHK-DISASTER-RECOVERY-01 (pm_id=44)`），父 `74f3898`，属分支 `review/20270102-wo-dsb-morrishk-disaster-recovery-01` | 按 Owner 要求列入引用；**标注跨工单出处矛盾**，不作为 P8 验收结论（见 `EXECUTION_REPORT.md` §4） |

P8 packet 内引用文件（`reviewer_packets/20270102_WO-MORRISHK-DSBIT-PRODUCT-READ-P8-LOCAL-INTEGRATION-FINAL-ACCEPTANCE-01/`）：

- `P8_ISSUER_BASELINE_WRITTEN_EXPLANATION.md`（状态锁定：执行方报告原始建议 `PASS_WITH_DISCLOSURE` 已被 REV2 撤回；独立复核 `BLOCKED`；Owner 验收 `PENDING`；P9 `NOT_GRANTED`）
- `P8_EXECUTION_REPORT.md`（REV2 结论 `BLOCKED / OWNER_ACCEPTANCE_PENDING`）
- `P8_CONFIG_AND_CALL_CHAIN_REVIEW.md`（REV2 撤回错误 PASS；Issuer 匹配 FAIL；获准 JWKS `NOT_VERIFIED`）
- `P8_APPROVED_ISSUER_PROBE.txt`（获准 Issuer Discovery 404）
- `P8_LIVE_HTTP_RESULTS_REDACTED.json`、`P8_PROCESS_AND_GIT_STATE.txt`、`P8_DISCLOSURES_AND_INHERITED_ITEMS.md` 等（执行证据；不改变基线阻断）

状态口径：P8 执行事实及披露 `OWNER_ACCEPTED_WITH_DISCLOSURE`；P8 独立复核/最终验收 `BLOCKED / PENDING`；`-local` 未获批准。

## 2. Issuer 根因 packet（审核仓库 commit `9cfeabcdc0e5c277f4a97029307df70952e6b491`）

路径：`reviewer_packets/20270102_WO-MORRISHK-DSBIT-P8-ISSUER-ROOT-CAUSE-01/`

| 文件 | 内容/关键结论 | 状态/本工单处理 |
|---|---|---|
| `P8_ISSUER_ROOT_CAUSE_D1_REPORT.md` | 根因：F: 原部署 Realm `dsbit-business-api` vs E: 第二部署 `-local`；Q10a/Q10b、P1 基线、时间线、未验证项 | 根因总体 `SUPPORTED_WITH_DISCLOSURE`；其中“可恢复性存在且良好”被本工单降级为恢复能力 `NOT_VERIFIED` |
| `P8_RECOVERY_OPTIONS_D2.md` | 原始方案 A1/A2/B/C（C1/C2）；历史建议优先 A1 | 原始定义保留并逐项评估；其“可恢复性最强/原数据完整”、8081 空闲、F: 自带脚本等表述按本轮证据重新定级 |
| `P8_ROOT_CAUSE_EVIDENCE_D3.md` | 公开探测原始结果、进程链、配置/时间线、pickaxe、F: 备份核验（zip hash、manifest、restore 记录） | 既有证据引用；公开探测本轮未重测；PID/端口为既有记录（`EXISTING_RECORDED_EVIDENCE`） |
| `P8_ROOT_CAUSE_REVIEW_REQUEST.md` | 审核请求与边界声明（全只读、无 Admin REST、无启停） | 引用 |
| `evidence/p8_raw_disc_local.json`、`p8_raw_disc_master.json`、`p8_raw_info_*.json`（公钥已脱敏）、`p8_raw_jwks_local.summary.json`、`p8_public_probes.sh` | 2027-01-02 17:24:55 公开探测证据：基线 Realm 三端点 404；`-local` Discovery 200 issuer=`.../dsbit-business-api-local`；JWKS 2×RSA | 引用；本轮未执行 HTTP 探测（`SUPPORTED_WITH_DISCLOSURE`，来源为既有记录） |

根因状态：Owner 接受只读交付为 `OWNER_ACCEPTED_WITH_DISCLOSURE`（按 Owner 修订）。

## 3. 冻结基线与历史决策材料

| 证据 | 路径/引用 | 结论 |
|---|---|---|
| Q10a/Q10b/Q10c 决策材料 | `E:\workspace\.scratch\q10cd_decision_briefs\Q10C_ISSUER_DECISION_BRIEF.md`（D1/D3 引用 L9/L15/L61/L195-L197/L234） | Q10a realm=`dsbit-business-api`；Q10b audience=`dsbit-business-api`；Q10c issuer 仍 `OPEN`，无 `OWNER_DECISION_*Q10*` 专项裁定（`SUPPORTED_WITH_DISCLOSURE`，本轮未重读该本地文件，引用既有记录） |
| P1 运行时基线 | `E:\workspace\.scratch\product-read-local-integration-evidence\P1_ENVIRONMENT_RUNTIME_BASELINE.md` L10-L15（D1/D3 引用） | Owner 已确认预期 Issuer `http://127.0.0.1:8081/realms/dsbit-business-api`（`SUPPORTED_WITH_DISCLOSURE`） |
| 历史 JWT claims packet | 审核仓库 commit `9035f75`：`JWT_CLAIMS_REVIEW_REPORT.md` L43/L184、`KEYCLOAK_MINIMUM_PERMISSION_RECOMMENDATION.md` L151（D1/D3/P8 书面说明引用） | 称 `-local` 为“Owner 已接受 B-5 偏差”，无 Owner 裁定文书，与 Owner P8 裁定冲突；不采用（矛盾 `CONFIRMED`） |
| Owner P8 复核与书面说明接受记录 | 审核仓库 P8 packet/提交 `42f57ed`/`fa5ed95`；Owner 工单修订 §A/§E | 冻结基线不变；P8 最终验收 `BLOCKED / PENDING`；`-local` 未批准 |

## 4. 本轮 F:/E: 只读核对（新证据，不含敏感内容）

| 核对项 | 结果 | 状态 |
|---|---|---|
| `F:\DsBit-Keycloak\` 存在、版本 | 目录存在；`app\keycloak-26.8.4\version.txt` = 26.8.4 | `CONFIRMED` |
| `F:\DsBit-Keycloak\scripts`、`docs` | **不存在**（`os.path.exists=False`）；D2 所述运维脚本/文档位于原交付包（Doubao 目录，未访问） | `CONFIRMED`（F: 无）；交付包可用性 `NOT_VERIFIED` |
| F: `data\keycloak` 元数据 | `dsbit_auth.mv.db` 2,072,576 B，mtime 2026-12-25 13:48:29；`dsbit_auth.trace.db` 135,394 B，mtime 2026-12-25 12:50:48；未读取 H2 内容 | 存在/元数据 `CONFIRMED`；内容完整性 `NOT_VERIFIED` |
| F: `data\` 快照目录 | `keycloak.pre-restore-20261225-131237/133250/133628/134149`、`keycloak.failed-h2-keyword-20261225T1215` 存在（仅列元数据） | `CONFIRMED`（存在） |
| F: `secrets` 元数据 | `local-secrets.env` 386 B，mtime 2026-12-25 13:40:32；内容未读取 | 存在/元数据 `CONFIRMED`；可用性 `NOT_VERIFIED` |
| F: 最终验收备份 ZIP | `backups\keycloak-backup-acceptance.zip` 419,289 B；SHA-256 实测 `5bb906cb8482496584ba8ff6945ca971d90a42838d576d00527a005f73a650ad` 与 `.sha256` 记录一致；归档清单 3 项（H2 2,076,672 B / trace 135,394 B / manifest 752 B）；未解压 | 存在/哈希/清单 `CONFIRMED`；恢复能力 `NOT_VERIFIED` |
| F: 备份 manifest | `backups\keycloak-backup-acceptance\backup_manifest.json`：`keycloak_version=26.8.4`，`source_data_dir=F:\DsBit-Keycloak\data\keycloak`，`note` 明确 Auth DB only、secrets 单独存放不复制进归档；备份 H2 与当前 H2 大小/哈希不同（备份早于最终 H2 写入） | `CONFIRMED` |
| F: restore 目录/manifest | `backups\restore-20261225-134149\backup_manifest.json` 及 archive-r0/r1 的 restore manifest 存在；5 组 failed-acceptance 存档存在；历史恢复演练结果未读取日志 | 存在 `CONFIRMED`；演练结果/恢复能力 `NOT_VERIFIED` |
| `E:\workspace\keycloak-local\` | 存在；`version.txt`=26.8.4；`conf\keycloak.conf` 1,151 B、有效行 0、无 realm/import；`secrets` 仅列文件名/mtime（未读内容）；部署目录无 start/stop/backup/restore 运维脚本 | `CONFIRMED`（元数据/conf）；其余 `NOT_VERIFIED` |
| 当前 Keycloak/8081/进程状态 | 本轮禁止端口/进程/HTTP 检查；D3 既有记录：17:34 PID 28728 运行、18:21 三服务停止（Owner 确认关闭 TRAE） | `EXISTING_RECORDED_EVIDENCE`；当前实测 `NOT_VERIFIED` |

## 5. 本轮明确未执行的操作（边界确认）

- 未执行任何 Keycloak start/stop/restart/restore，未启动 F: 或 E: 实例；
- 未调用 Keycloak Admin REST，未做任何 HTTP 探测（Discovery/JWKS 等），未做端口/进程/服务检查；
- 未打开/解析/复制/输出 H2 内容、Realm JSON、Client Secret、密码、Token 或任何凭据文件；
- 未解压、导入、恢复任何备份；未读取备份 ZIP 内文件内容（仅 central directory 列表与 ZIP 哈希）；
- 未修改 F:/E: 任何文件、脚本、配置、环境变量；未修改数据库/Schema；
- 未访问 Doubao 交付目录（原配置脚本/文档/配置摘要所在位置）；其可用性 `NOT_VERIFIED`；
- 未执行恢复实施或 P9；未修改/提交/推送业务仓库；仅生成并推送本工单审核包到审核仓库独立分支。
