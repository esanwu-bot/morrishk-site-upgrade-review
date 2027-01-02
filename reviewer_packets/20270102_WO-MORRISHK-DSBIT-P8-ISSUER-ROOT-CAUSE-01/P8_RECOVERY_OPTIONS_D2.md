# P8 Issuer 基线恢复方案（D2）

- 工单：`WO-MORRISHK-DSBIT-P8-ISSUER-ROOT-CAUSE-01`
- 编制：ZCode（仅方案，**全部未执行**）
- 依据：`P8_ISSUER_ROOT_CAUSE_D1_REPORT.md`（根因：基线 Realm 在原 F: 部署、实际运行的 E: 第二部署使用 `-local` Realm）
- **所有方案的任何实施步骤（启停 Keycloak、Admin REST 写、导出/导入、Secret 处理）均超出本工单授权范围，需 Owner 另行明确授权后方可执行。**

## 0. 共同事实与约束

| 项 | 事实 |
| --- | --- |
| 可恢复性 | **原 Realm `dsbit-business-api` 数据完整**：`F:\DsBit-Keycloak\data\keycloak\dsbit_auth.mv.db`（2,072,576 字节，2026-12-25 13:48:29 后无写入）；验收备份 `F:\DsBit-Keycloak\backups\keycloak-backup-acceptance.zip`（419,289 字节，SHA-256 实测 `5bb906cb8482496584ba8ff6945ca971d90a42838d576d00527a005f73a650ad` 与记录一致；manifest 含备份内 H2/trace 逐文件 SHA-256） |
| 原部署运维件 | `F:\DsBit-Keycloak\app\keycloak-26.8.4`（同版本 26.8.4）+ 交付包 `scripts\start/stop/status/backup/restore-keycloak.ps1` + `docs\operations.md` |
| 端口约束 | F: 与 E: 部署均绑定 `127.0.0.1:8081`——**同时只能运行一个**。终态更新（2027-01-02 18:21，Owner 确认）：Owner 关闭 TRAE 后 E: 实例（PID 28728）已停止，**8081 当前空闲**——A1 的端口冲突前提消失；但"8081 归属哪个部署"仍需 Owner 决定（§4.3） |
| 在用依赖 | E: `-local` Realm 当前支撑：Admin 本地登录（`dsbit-admin-login`）、Ds Bit BFF/Admin BFF 两 Client（N2b）、product-read Client（`morrishk-product-read-local`，TRAE 12:12–12:37 配置）、以及今日 P3/P4/P8 验证所用的 live 链路（Ds Bit API PID 78144、Morrishk BFF PID 101644） |
| 已知偏差（原配置自带） | Token TTL `exp-iat=270s`（Q2a 决定为 300s，原交付已披露待 Owner）；`Full scope allowed` 警告（TRAE 披露项） |

## 1. 方案 A：恢复原 `dsbit-business-api` Realm（数据恢复，推荐优先评估）

**A1：直接启用 F: 原实例作为本地 product-read AS**

| 维度 | 说明 |
| --- | --- |
| 前提 | Owner 授权：① 停止 E: 实例（或另行安排 E: 改端口——不建议，会破坏 Admin 线运行约定）；② 经其自带脚本启动 F: 实例（`start-keycloak.ps1`，参数以脚本/文档为准）；③ 启动前按其 `backup-keycloak.ps1` 对 F: `data\keycloak` 再做一次冷备份（防启动写入意外） |
| 影响范围 | E: 实例停止期间：Admin 本地登录、N2b 两 BFF Client、product-read live 链路全部中断；F: 实例接管 8081 后，product-read 可在基线 Realm 上重建 Client（见 §4 下游清单）；**Admin 线依赖的 `-local` 配置在 E: H2 中原样保留、不丢失** |
| 数据风险 | 低。F: H2 自 12-25 后零写入；启动后属正常读写；E: H2 完全不动（停止实例不损数据）。风险点：F: 实例长期未启动过（自 12-25 13:48），需按其 operations.md 验证启动；若启动失败可按 restore 脚本回退备份 |
| 回退 | 停止 F: 实例 → 重启 E: 实例（原参数不变）→ 完全回到现状；两套 H2 文件相互独立 |
| 验证标准 | ① 冻结基线 Discovery `GET http://127.0.0.1:8081/realms/dsbit-business-api/.well-known/openid-configuration` → **HTTP 200，issuer 逐字符 = `http://127.0.0.1:8081/realms/dsbit-business-api`**；② JWKS GET → 200、结构 2×RSA（sig RS256/enc RSA-OAEP，kid 存在）——与其 KC-08 验收证据一致；③ （属后续 P2 范围、另行授权）Token 签发与验签闭环复验 |

**A2：从 F: 实例导出 Realm JSON，导入 E: 实例（E: 内并存两个 Realm）**

| 维度 | 说明 |
| --- | --- |
| 前提 | 在 A1 的启停授权基础上，另需 Admin REST 导出/导入授权；导出物含 Realm 密钥与 Client Secret——**必须按 Secret 管理规则处理**（不落盘明文、不出授权目录） |
| 影响范围 | E: 实例新增基线 Realm（`-local` 保留）；无需长期占用 F: 实例（导出后即可停止） |
| 数据风险 | 中。导入 Realm 属新建写操作；导出/导入跨库需逐项核对（Keycloak 同版本 26.8.4，风险可控）；建议导入后先只读核验再使用 |
| 回退 | Admin REST 删除所导入的基线 Realm → 回到现状 |
| 验证标准 | 同 A1 ①②；另需核对导入后 Realm 配置与 `configuration_summary.json`（原验收留档）一致 |

## 2. 方案 B：基于已验证原始配置重建基线 Realm（不依赖 F: 运行）

- **依据**：原交付包配置是确定性的——`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local\scripts\configure-keycloak.py`（12,804 字节，Admin API 配置脚本）+ `docs\oauth2-configuration.md`（Realm/Client/Scope/Audience Mapper 全量口径）+ `evidence\configuration_summary.json`（配置留档）+ KC-01～KC-14 验收证据。
- **做法**：在目标实例（E: 或全新实例）上以该脚本（按目标实例现状适配后）创建名为 `dsbit-business-api` 的 Realm + 合成 Client `dsbit-local-synthetic-client` + `product.read`/`evidence.read` Scope + `dsbit-audience` Mapper。
- **前提**：Admin REST 写授权 + Owner 明确目标实例；脚本适配（原脚本面向 12-25 的全新 master）需先只读核对后执行。
- **影响范围**：纯新增（不触碰 `-local`）；但合成 Client 的 Secret 需重新生成——原 F: 的 Secret 不读取、不迁移（保持隔离）。
- **数据风险**：中低——重建非恢复，KC 验收清单需复跑；已知偏差（TTL 270s、`Full scope allowed`）会复现，需 Owner 在同一授权中处置。
- **回退**：删除新建 Realm → 回到现状。
- **验证标准**：同 A1 ①② + 按原 KC-01～KC-14 清单复验（脚本 `acceptance-test.py` 可参照）。

## 3. 方案 C：原 Realm 不可恢复时的替代处理（提交 Owner 新基线决策）

> 现状评估：F: 数据完整 + 备份哈希核验通过，A/B 均可行，**C 仅为理论兜底**。

- **C1：Owner 正式把 `-local` 定为新基线**：需 Owner 书面裁定（推翻 P8 复核裁定），并同步更新 P1 基线记录、契约/审核留档、BFF 与 Ds Bit 的 issuer 环境变量（`MORRISHK_DSBIT_TOKEN_ENDPOINT`、`ICPDF_PRODUCT_READ_ISSUER` 等）。注意：`-local` 的 Client 体系与原基线不同（无 `product.read` 合成 Client 语义差异、TTL 等偏差仍在），改基线≠消除全部差异。
- **C2：按契约新建基线 Realm**（并入方案 B 的做法，以"新基线"而非"恢复"名义）。
- C 方案共同要求：任何一种都**不得由执行方自行裁定**；书面裁定前 P8 维持 `BLOCKED`。

## 4. 各方案共同的下游影响清单（实施时必须一并安排）

1. **product-read 专属配置重做**：`morrishk-product-read-local` Client、`product.read` Client Scope、Audience Mapper、Secret 与凭据交付流程（TRAE `WO-KEYCLOAK-MORRISHK-CLIENT-01` 线的全部步骤）需在基线 Realm 内重新执行一遍——现行成果只存在于 `-local`。
2. **运行环境变量切换**：Morrishk BFF 的 token endpoint/issuer、Ds Bit 的 `ICPDF_PRODUCT_READ_ISSUER` 等由 `-local` 值切至基线值（属配置修改，需授权窗口）。
3. **Admin 线归属决策**：Admin 本地登录依赖 `-local`；若采 A1（F: 接管 8081），Admin 线要么暂停、要么另行安排实例/端口归属——**8081 的唯一归属必须由 Owner 先决**。
4. **已知偏差处置**：TTL 270s vs 300s、`Full scope allowed` 警告——建议在基线恢复授权中一并裁定，避免二次返工。
5. **P8 复验**：上述完成后按 P8 复核口径重跑实时核验（Discovery/Issuer/JWKS 逐字符 → Token → 业务链），属新授权窗口，不得自动进行。

## 5. 方案对比与建议（不构成决定）

| 方案 | 可恢复性证据链 | 实施复杂度 | 对现状扰动 | 主要残留风险 |
| --- | --- | --- | --- | --- |
| **A1（启用 F: 实例）** | 最强（原数据+原验收，issuer 天然等于基线） | 低（自带脚本） | E: 实例停机窗口 | Admin 线暂停/端口归属需先决 |
| A2（导出导入 E:） | 强 | 中（跨库导出导入+Secret 处理） | 较小 | 导出物含密钥/Secret，管控要求高 |
| B（按原配置重建） | 中（配置确定性高，但属重建） | 中 | 最小 | 验收复跑成本；已知偏差复现 |
| C1（改基线 `-local`） | 无恢复动作 | 低 | 无 | 与 Owner P8 裁定冲突，需 Owner 自行推翻并修订全部基线记录 |

**建议（仅建议）**：优先评估 A1——它是唯一"数据即证据"的路径（该 Realm 曾按 Q10a 命名并通过 KC-01～KC-14 验收，issuer 无需任何配置即可与冻结基线逐字符一致）；端口/实例归属（§4.3）是它的唯一硬前提。A2/B 为次选，C 仅兜底。

**再次声明**：以上均为未执行方案；每项实施都需 Owner 单独的明确授权工单（写明对象、步骤、回退、验收标准），本工单到此交付为止。
