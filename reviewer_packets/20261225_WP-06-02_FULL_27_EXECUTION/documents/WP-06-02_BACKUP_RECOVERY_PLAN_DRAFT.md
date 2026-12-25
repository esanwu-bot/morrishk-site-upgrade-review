# WP-06-02 备份恢复与异常中止方案（草案，不执行复制或恢复）

## 0. 文档控制

| 项目 | 值 |
| --- | --- |
| 文档编号（拟） | `WP-06-02-BACKUP-RECOVERY-PLAN-01` |
| 所属工作包 | `WP-06-02` 独立审计存储本地隔离非生产环境验证 |
| 关联规划工单 | `WO-WP-06-02-LOCAL-ENV-VALIDATION-01`，固定提交 `3361198e42c150377f04cfb6ca3b755a0e545b02` |
| 关联准备清单 | `WP-06-02-IMPLEMENTATION-READINESS-01`，SHA-256 `9fb4c633774d0fc2c05647d18e8f6fcab66b1064c0d7103042e36581632a57bd` |
| 关联授权登记 | `WP-06-02_IMPL_AUTH_RECORD_20261224.md`，SHA-256 `c0ce6a42f2e6f53e4020c32bf306a207f259cae3eff5e407201209e3e676765d`（仅证明 Owner 已登记签发实施授权，不代表剩余执行要素已齐全） |
| 文档状态 | `PLAN_DRAFT_PENDING_OWNER_ACCEPTANCE`（方案尚未经 Owner 确认固定；未授权复制、恢复或创建目录） |
| 候选隔离根目录 | `F:\DsBit-Validation\WP-06-02`（`VERIFY_ROOT` 候选，待 Owner 正式指定；`LAB_ENVIRONMENT=NOT_ASSIGNED`） |
| 授权状态 | `OWNER_IMPLEMENTATION_AUTHORIZATION=ISSUED`（签发已登记，执行基线待补全）；`RECOVERY_COPY_ROOT=H:\DsBit-Validation-Recovery\WP-06-02`（`OWNER_ASSIGNED`，目录尚未创建）；`SOURCE_COPY=NOT_AUTHORIZED`；`DATABASE_OPERATION=NOT_AUTHORIZED` |

---

## 1. 存储与介质现状（只读实测，2026-12-24）

| 盘符 | 物理磁盘 | 类型 | 文件系统 | 总容量 | 可用空间 | 与 Disk 1 关系 |
| --- | --- | --- | --- | --- | --- | --- |
| `C:` | Disk 0（`BR 120G`，SSD，SATA，111.79 GB） | 系统盘 SSD | NTFS | 111.79 GB | **15.91 GB** | 独立于 Disk 1，但为系统盘且余量有限 |
| `D:` | Disk 1（`ST3500418AS`，HDD，SATA，465.76 GB） | 机械硬盘 | NTFS | 100.00 GB | 24.77 GB | 与 F 同盘 |
| `E:` | Disk 1 | 机械硬盘 | NTFS | 183.00 GB | 49.88 GB | 与 F 同盘 |
| `F:` | Disk 1 | 机械硬盘 | NTFS | 182.76 GB | **156.20 GB** | 本工作包候选根目录所在盘 |
| `G:` | 当前**未挂载**（`Test-Path G:\ = False`） | 外部介质（历史文档提及，当前未验证） | — | — | — | 若挂载可能为独立介质，使用前须重新核验 |
| `H:` | Disk 2（`WDC WD12 00BEVS-22UST0`，USB 移动硬盘，MBR，111.79 GB） | 移动硬盘 | NTFS（卷标“数据”，健康） | 111.79 GB | **60.16 GB（53.82%）** | 独立于 Disk 0/Disk 1；Owner 已指定为 `RECOVERY_COPY_ROOT` 所在介质；须使用新目录，不写入既有 `H:\backup` 等目录 |

其他事实：
- `F:\backup` 存在 2026-11-15 的手工离线 Git bundle 快照（`icpdf_extractor_ALL.bundle` 等），历史文档《99_G_drive_offsite_backup.md》记录其曾计划复制至 `G:\backup`；该历史不构成当前 G 盘可用或数据存在的证明。
- 未发现引用 F 盘的自动备份/同步/清理计划任务、服务或启动项；VSS 无 shadow storage，`wbadmin` 无运行中备份。
- Owner 已接受 D/F 共用 Disk 1 的单盘故障风险披露；接受风险不等于具备独立物理灾备能力。

---

## 2. 设计原则（强制）

1. **唯一副本禁止放在 F 盘**：`F:`、`D:`、`E:` 同属 Disk 1，Disk 1 内部任何目录（含 `F:\backup` 与 `<VERIFY_ROOT>\backup`）均不计作独立物理灾备。
2. **破坏性测试前置条件**：没有经 SHA-256 校验、位于 Disk 1 之外（或经验证的独立外部介质）的恢复副本时，不得开展破坏性故障注入、对象/SQLite 篡改或删除类用例。
3. **不触碰既有备份与业务目录**：不写入、不覆盖、不清理 `F:\backup`、`F:\C_Cleanup_Backup_20261109`、`F:\softdata`、`F:\Tencent`。
4. **不手工修库**：恢复只能通过文件级快照恢复，不得手工修改 SQLite、对象文件或审计记录来让用例通过。
5. **两条备份线分离**：
   - 工作线内回滚快照（F 盘，便于快速克隆）；
   - 独立恢复副本（必须在 Disk 1 之外，具备完整性与可读性校验）。
6. **SQLite 一致性快照**：制作基线快照前必须停止该用例对 SQLite 的写入并确认无活动写事务；使用 SQLite 一致性备份机制（如 backup API）或正确执行 checkpoint 并处理 `-wal`/`-shm` 文件后复制，不得在数据库仍有写入时直接复制主数据库文件；数据库与对象目录必须来自同一逻辑时间点（同一冻结/静止点），不得拼接不同时刻状态。
7. **恢复介质身份复核**：每次使用 H 盘（包括创建目录、复制、校验、恢复）前，都必须重新核对物理磁盘身份、卷标、盘符、可用容量与目标目录，确认仍指向登记的独立设备且目标路径精确一致；任何一项不符即中止，不得仅凭盘符 `H:` 判断设备身份。

---

## 3. 备份范围与结构

### 3.1 每个用例的工作基线快照（位于 `<VERIFY_ROOT>\backup\`）

```text
<VERIFY_ROOT>\backup\
  baseline_snapshot\                 # 未篡改基线快照（成对）
    db\<sqlite database file>        # 专用临时 SQLite 数据库文件
    objects\<对象目录完整副本>
    baseline_manifest.json           # 文件数、字节数、生成时间、来源用例/阶段
    baseline_manifest.sha256         # 所有文件原始字节 SHA-256 清单（相对路径，UTF-8 LF）
  per_case\<case_id>\failure_<timestamp>\   # 按用例保存失败现场副本
```

- 适用场景：CR 崩溃恢复、TI 篡改注入、BR 备份恢复、FC fail-closed 用例在独立克隆副本上执行，每次从同一未篡改基线克隆，不串改。
- 基线快照必须成对保存 SQLite 数据库文件与对象目录；仅保存其一视为无效。
- SQLite 快照制作要求：
  1. 先停止该用例写入，确认无活动连接/写事务（仅停止本工作包已登记 PID）；
  2. 优先使用 SQLite 一致性备份 API 生成备份副本；若采用文件复制，必须先正确 checkpoint 并完整保留/处理 `-wal`、`-shm` 文件，禁止在写入状态下直接复制主库文件；
  3. 同一逻辑时间点冻结对象目录后再复制，确保数据库与对象目录、manifest 相互对应；
  4. 在 manifest 中记录快照方式（backup API 或 checkpoint+file copy）、时间、源/目标文件清单及校验结果。

### 3.2 独立恢复副本（必须在 Disk 1 之外）

| 独立恢复副本位置 | 当前状态 | 使用前置条件 |
| --- | --- | --- |
| `H:\` 移动硬盘（已只读核验：Disk 2，USB，`WDC WD12 00BEVS-22UST0`，NTFS，111.79 GB，可用 60.16 GB） | **已挂载并核验为独立物理磁盘**；Owner 于 2026-12-24 正式指定 `RECOVERY_COPY_ROOT=H:\DsBit-Validation-Recovery\WP-06-02`（目录当前不存在，尚未创建） | 仅在完整实施授权基线生效且处于授权操作窗口内，按 VG0-15 复核介质身份后创建专用目录、复制并校验；与既有 `H:\backup`、`H:\morrishk_backup` 等目录隔离；不得覆盖既有文件 |
| `G:\` 外部介质（若挂载） | 当前未挂载，未核验 | 挂载后确认驱动器类型、文件系统、容量与设备身份；创建独立目录并记录介质信息；不得直接使用历史备份目录覆盖 |
| `C:\`（Disk 0 SSD） | 可用 15.91 GB，为系统盘 | 仅在 Owner 授权指定目录且确认容量足够容纳基线快照与所需证据时使用；不得写入系统目录；保留系统盘最低可用空间 |
| 其他独立介质 | 未发现 | 须由 Owner 另行指定并核验 |

独立副本内容至少包括：
- 未篡改基线快照（SQLite + 对象目录 + manifest）；
- 该副本自身的 SHA-256 清单与校验结果记录；
- （可选/建议）最终证据包与关键日志的只读归档副本。

独立副本目录结构（H 盘路径统一以已指定的 `RECOVERY_COPY_ROOT` 为根）：

```text
<RECOVERY_COPY_ROOT>\                 # 实际路径：H:\DsBit-Validation-Recovery\WP-06-02\
  baseline_snapshot\
    db\<sqlite database file>
    objects\
    baseline_manifest.json
    baseline_manifest.sha256
  backup_verification.json
```

**恢复介质身份复核要求**：每次使用 H 盘前记录并核对：`DiskNumber=2`、`BusType=USB`、型号 `WDC WD12 00BEVS-22UST0`、文件系统 NTFS、卷标“数据”、盘符 `H:`、容量 111.79 GB、可用空间不低于授权阈值、目标目录绝对路径精确等于 `H:\DsBit-Validation-Recovery\WP-06-02`；任一不符或目标目录出现非本工作包内容即中止（`AB-11`）。

**Owner 决定（2026-12-24）**：正式指定 `RECOVERY_COPY_ROOT=H:\DsBit-Validation-Recovery\WP-06-02`（当前不存在，未创建）；该目录的创建、复制与校验属于授权范围内准备操作，须以完整实施授权基线生效、操作窗口有效、介质身份复核通过为前提，并按 VG0-15 规定的顺序作为 VG-0 准入准备步骤执行与校验；在未确认前不得开始破坏性用例。

---

## 4. 校验方式

1. 对所有备份文件按实际磁盘字节计算 SHA-256，写入 `*.sha256` 清单；清单本身以 UTF-8 LF 保存，路径统一用正斜杠 `/` 相对路径并按 ASCII 字典序排序。
2. 备份完成后执行“源→副本”双向核对：文件数量、每文件字节数、SHA-256 全量匹配。
3. 副本可读性检查：重新读取副本全部文件并复算 SHA-256；任何缺失、截断或不匹配即判该副本无效。
4. 数据库与对象目录成对一致性由授权执行阶段的 harness 只读核验（如 `read_verify()` / 既有不变量）；本规划阶段不打开或校验任何数据库。
5. 记录生成时间、工具版本、源路径、目标路径、文件总数、总字节数、校验结果到 `backup_verification.json`。

---

## 5. 恢复步骤（未来授权后执行）

1. **触发确认**：当前用例出现硬断言失败、误操作风险或环境异常；记录 `case_id`、时间、当前 PID 与退出码。
2. **停止写入**：仅停止本工作包已登记 PID 的测试进程；不得终止 PostgreSQL、MySQL、Defender 或未知进程。
3. **保存现场**：将失败现场的 SQLite 数据库文件、对象目录、日志复制到 `<VERIFY_ROOT>\backup\per_case\<case_id>\failure_<timestamp>\`，计算 SHA-256 并写入清单；原始失败记录不得删除或覆盖。
4. **选择恢复源**：
   - 普通用例回滚：使用 `<VERIFY_ROOT>\backup\baseline_snapshot\`；
   - 若 F 盘快照不可用或涉及破坏性测试：使用 `<RECOVERY_COPY_ROOT>\baseline_snapshot\`（实际路径 `H:\DsBit-Validation-Recovery\WP-06-02\baseline_snapshot\`），使用前先按 §3.2 复核介质身份，并校验 `baseline_manifest.sha256` 与 `backup_verification.json`。
5. **恢复到全新目录**：恢复到 `<VERIFY_ROOT>\workspace\<case_id>_restored_<n>\`（不得直接覆盖正在使用的失败目录），避免原始现场丢失。
6. **恢复后校验**：对恢复目录计算全部文件 SHA-256，与所用恢复源的 `baseline_manifest.sha256` 全量比对；核对数据库/对象成对完整性；按用例要求记录校验结果。
7. **重新执行**：仅使用恢复并校验通过的新副本；保留失败运行与恢复运行两份记录；不得把恢复后的重跑结果覆盖原始失败记录。
8. **记录与披露**：在 `case_result.json` 中记录恢复来源（完整路径）、备份清单哈希、恢复时间、校验结果及操作人；如涉及人工介入，按已接受清单的披露规则单列，不得豁免硬断言失败。

路径约定：`<VERIFY_ROOT>` 在正式指定前为候选 `F:\DsBit-Validation\WP-06-02`；`<RECOVERY_COPY_ROOT>` 为 Owner 已指定的 `H:\DsBit-Validation-Recovery\WP-06-02`。本文中 `backup\...`、`workspace\...` 相对路径均以 `<VERIFY_ROOT>` 为根；H 盘副本路径均以 `<RECOVERY_COPY_ROOT>` 为根。

---

## 6. 异常中止条件与处理

出现以下任一情形时立即中止当前操作，不进行破坏性操作：

| 编号 | 中止条件 |
| --- | --- |
| `AB-01` | 实施授权缺失、环境标识/路径/操作窗口与授权书不一致，或超出操作窗口 |
| `AB-02` | 目标路径不在 `<VERIFY_ROOT>` 内，或发现指向根目录外的符号链接/联接点 |
| `AB-03` | 候选目录已存在且非本工作包创建，或发现既有业务数据/真实凭据 |
| `AB-04` | 无独立恢复副本、副本 SHA-256 校验失败，或恢复副本不可读 |
| `AB-05` | 任何硬断言失败，或 `read_verify()` 出现非预期错误 |
| `AB-06` | 发现自动同步/备份/清理任务将覆盖验证目录，或 Defender/安全软件出现异常阻断且无法解释 |
| `AB-07` | 磁盘可用空间不足以完成当前用例或备份校验 |
| `AB-08` | 进程无法按登记 PID/路径/父进程确认归属，或需要终止未登记进程 |
| `AB-09` | 出现任何真实业务数据、真实凭据、外网连接或与既有 PostgreSQL/MySQL 的连接迹象 |
| `AB-10` | 需要修改已接受规划口径、产品代码或 WP-06-01 冻结基线才能继续 |
| `AB-11` | H 盘介质身份（Disk 2 / USB / 型号 / NTFS / 卷标 / 盘符 / 容量 / 目标目录）与登记不符，或目标目录意外包含非本工作包内容 |

处理方式：
1. 停止新增写入与故障注入；
2. 保存当前现场快照与 SHA-256；
3. 记录中止原因、时间、已执行步骤、用例状态（`FAIL` 或 `BLOCKED`）与证据路径；
4. 通知 Owner，不擅自清理目录、不删除证据、不修改产品代码或规划文档；
5. 恢复或重试须经 Owner 确认并记录。

---

## 7. 当前阶段声明

- 本文件仅为书面方案，**未执行任何复制、快照、恢复、哈希校验或目录创建操作**。
- Owner 已正式指定 `RECOVERY_COPY_ROOT`；本方案本身仍为 `PLAN_DRAFT_PENDING_OWNER_ACCEPTANCE`，待 Owner 明确接受并固定版本与 SHA-256、完整授权基线补齐并生效后，方可作为授权后执行规程。