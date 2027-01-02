# BACKUP RECOVERABILITY ASSESSMENT

- 工单：`WO-MORRISHK-DSBIT-P8-ISSUER-BASELINE-RECOVERY-DECISION-01`
- 评估对象：`F:\DsBit-Keycloak\` 原部署数据与备份材料
- 评估性质：只读元数据/哈希/归档目录清单核对；**未解压、未导入、未恢复、未启动 F: 实例、未读取 H2 内容、未读取 secrets 内容**

## 1. 核对结果

| 项 | 结果 | 状态 |
|---|---|---|
| F: 部署目录存在 | `F:\DsBit-Keycloak\` 存在；Keycloak 版本 `26.8.4`（`app\keycloak-26.8.4\version.txt`） | `CONFIRMED` |
| F: 当前 H2 数据文件 | `data\keycloak\dsbit_auth.mv.db` 存在，2,072,576 B，mtime 2026-12-25 13:48:29；`dsbit_auth.trace.db` 存在，135,394 B，mtime 2026-12-25 12:50:48 | `CONFIRMED`（存在/元数据）；内容/Realm 完整性 `NOT_VERIFIED` |
| F: pre-restore 快照 | `data\` 下存在 `keycloak.pre-restore-20261225-131237/133250/133628/134149` 与 `keycloak.failed-h2-keyword-20261225T1215` 目录（仅列元数据，内容未读取） | `CONFIRMED`（存在） |
| F: secrets 目录 | `F:\DsBit-Keycloak\secrets\local-secrets.env` 存在，386 B，mtime 2026-12-25 13:40:32；**内容未读取** | `CONFIRMED`（存在/元数据）；可用性 `NOT_VERIFIED` |
| F: 运维脚本/文档 | `F:\DsBit-Keycloak\scripts` 不存在；`F:\DsBit-Keycloak\docs` 不存在（本轮 `os.path.exists=False`）；D1/D3 记载的 start/stop/backup/restore 脚本与 operations.md 位于原交付包（Doubao 目录），本轮未访问 | F: 无 scripts/docs `CONFIRMED`；交付包可用性 `NOT_VERIFIED` |
| 验收备份 ZIP | `F:\DsBit-Keycloak\backups\keycloak-backup-acceptance.zip` 存在，419,289 B，mtime 2026-12-25 13:41:18 | `CONFIRMED` |
| 备份 ZIP SHA-256 | 实测 `5bb906cb8482496584ba8ff6945ca971d90a42838d576d00527a005f73a650ad`；与 `keycloak-backup-acceptance.zip.sha256` 记录一致（也匹配 D1/D3 记录） | `CONFIRMED` |
| 备份 ZIP 归档目录 | 仅 3 项：`keycloak/dsbit_auth.mv.db`（2,076,672 B）、`keycloak/dsbit_auth.trace.db`（135,394 B）、`backup_manifest.json`（752 B）；未解压/未读取内容 | `CONFIRMED` |
| 备份 manifest | `backup_label=acceptance`，`created_at=2026-12-25T13:41:18+08:00`，`keycloak_version=26.8.4`，`database_backend=keycloak dev-file (H2)`，`source_data_dir=F:\DsBit-Keycloak\data\keycloak`；`note`: Auth database backup only; secrets are kept separately under `F:\DsBit-Keycloak\secrets` and are not copied into the backup archive | `CONFIRMED`（manifest 文本） |
| 历史 restore 目录/manifest | 存在 `backups\restore-20261225-134149\backup_manifest.json` 及 `archive-r0-acceptance-20261225\restore-20261225-131237`、`archive-r1-attempt1-20261225\restore-20261225-133250`、`archive-r1-attempt2-20261225\restore-20261225-133628` 等 manifest；另有 5 组 `failed-acceptance-archive-*` 存档 | `CONFIRMED`（存在）；历史恢复演练结果 `NOT_VERIFIED` |
| 其他归档（r0/r1/失败存档） | 存在多个 `keycloak-backup-acceptance.zip` 及 `.sha256`；本轮仅对最终 `backups\keycloak-backup-acceptance.zip` 计算 SHA-256 并比对，其余归档哈希未逐一重算 | 存在 `CONFIRMED`；逐一哈希 `NOT_VERIFIED` |
| 恢复能力 | 未执行任何恢复/启动验证；无法证明可从 ZIP 或当前 H2 成功恢复并启动基线 Realm | **`NOT_VERIFIED`** |

## 2. 备份覆盖范围与缺口

### 2.1 覆盖的组件

- Keycloak 认证 H2 数据库文件（`keycloak/dsbit_auth.mv.db`）及 trace 文件；
- 备份 manifest（记录文件大小与逐文件 SHA-256）。

### 2.2 不覆盖/缺失的组件

1. **secrets 不在归档内**：manifest 明确注明 secrets 单独保存在 `F:\DsBit-Keycloak\secrets`（`local-secrets.env` 存在，但未读取、未验证其内容/可用性）。因此仅凭备份 ZIP 不能恢复完整可运行部署（缺少凭据）。
2. **不包含应用/运维脚本/文档**：F: 目录无 `scripts/`、`docs/`；脚本位于原交付包（Doubao 目录，本轮未访问，`NOT_VERIFIED`）。
3. **不包含 Realm JSON 导出**：ZIP 只有 H2/trace；A2 所需的 Realm JSON 需从运行中的 F: 实例经 Admin REST 导出，不能直接从备份 ZIP 获得。
4. **备份不是当前 H2 的字节快照**：备份创建于 13:41:18，manifest 记录 H2 为 2,076,672 B、sha256 `136d5784…`；当前 F: `dsbit_auth.mv.db` 为 2,072,576 B、mtime 13:48:29（晚于备份）。若用备份回滚，将回到 13:41 的状态，13:41–13:48 的写入会丢失；该时间窗内变更内容未读取/未知（`NOT_VERIFIED`）。
5. **未验证 H2 内容**：未打开/解析 H2；无法确认当前 F: H2 中 Realm `dsbit-business-api`、Client、用户、密钥是否完整（`NOT_VERIFIED`）。

## 3. 对各恢复方案的支持程度

| 方案 | 备份材料是否足够 | 说明 |
|---|---|---|
| A1（启用 F: 原实例） | 部分支持（启动不依赖 ZIP；ZIP 仅作回滚材料） | A1 直接使用 F: 现有 `data\keycloak` + `secrets\` 启动；ZIP 可作为启动前/失败回滚参考，但不含 secrets、且早于当前 H2 最终写入；启动前应另做冷备份（脚本缺失，方式待 Owner 授权/确认）。恢复能力 `NOT_VERIFIED`。 |
| A2（导出导入 E:） | 不足以直接支持 | 需先启动 F: 实例并经 Admin REST 导出 Realm JSON；备份 ZIP 不含 Realm JSON/密钥导出；导出物含密钥/Secret，需单独 Secret 管控授权。 |
| B（按原配置重建） | 不适用（不依赖备份 ZIP） | 依赖原配置脚本/文档/配置摘要（Doubao 交付目录，未访问，`NOT_VERIFIED`）与重新生成 Secret；备份 ZIP 不能提供原 Client Secret。 |
| C1（改基线 `-local`） | `NOT_APPLICABLE` | 不需要 F: 备份；保持现有 E: `-local` 数据。 |
| C2（新建基线 Realm） | 不适用/与 B 重叠 | 依赖新建流程与 Secret 生成，不依赖 F: 备份。 |

## 4. 结论与证据边界

- **备份存在性与校验一致性**：`CONFIRMED`（最终验收 ZIP 存在、大小 419,289 B、SHA-256 与记录一致、归档目录清单已核对）。
- **备份完整覆盖可运行部署**：**否**（不含 secrets、应用/脚本/文档、Realm JSON；且与当前 H2 存在时间差/大小差）。
- **实际恢复能力**：**`NOT_VERIFIED`**。文件存在、SHA-256 一致不等于恢复成功；本工单禁止解压/导入/恢复/启动，未验证 H2 可被 26.8.4 正常打开、Realm 可加载、issuer/JWKS/Token 可用。
- **历史恢复演练**：存在 restore 目录/manifest 与 5 组 failed-acceptance 存档，但本轮未读取验收日志/结果，未独立确认最终恢复演练是否成功；不得将历史记录直接等同于当前恢复能力 `PASS`。
- **实施前需补充（另行授权）**：核验交付包运维脚本与文档；对 F: 当前 `data\keycloak` 做冷备份；验证 F: H2 可启动与 Realm 可读；明确 secrets 保留/恢复策略；在隔离条件下验证恢复演练后再实施正式切换。
