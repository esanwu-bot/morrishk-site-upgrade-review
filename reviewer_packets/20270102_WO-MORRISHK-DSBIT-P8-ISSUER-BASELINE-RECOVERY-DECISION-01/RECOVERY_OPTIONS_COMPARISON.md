# RECOVERY OPTIONS COMPARISON — A1 / A2 / B / C1 / C2

- 原始定义来源：`WO-MORRISHK-DSBIT-P8-ISSUER-ROOT-CAUSE-01` 的 `P8_RECOVERY_OPTIONS_D2.md`（commit `9cfeabcdc0e5c277f4a97029307df70952e6b491`）。
- 本表保留原始方案名称与含义，**未重命名、未合并**；C1 与 C2 分别评估。
- 所有方案均未执行；方案评估不等于 Owner 决策或实施授权。
- 状态标签：`CONFIRMED` / `SUPPORTED_WITH_DISCLOSURE` / `NOT_VERIFIED` / `NOT_DECIDED` / `NOT_GRANTED` / `NOT_APPLICABLE`。

## 0. 共同前提与事实

| 项 | 事实 | 状态 |
|---|---|---|
| 冻结 Issuer 基线 | `http://127.0.0.1:8081/realms/dsbit-business-api` | `CONFIRMED`（Owner 裁定） |
| 当前实际观测（既有记录） | `http://127.0.0.1:8081/realms/dsbit-business-api-local`；基线 Realm 在 E: 实例 404 | `SUPPORTED_WITH_DISCLOSURE`（D1/D3 2027-01-02 17:24 探测；本轮未重测） |
| 两套部署 | F: `F:\DsBit-Keycloak`（原部署，版本 26.8.4）；E: `E:\workspace\keycloak-local`（第二部署，版本 26.8.4） | `CONFIRMED`（本轮元数据核对） |
| F: 数据在盘 | `F:\DsBit-Keycloak\data\keycloak\dsbit_auth.mv.db` 存在 2,072,576 B，mtime 2026-12-25 13:48:29；trace 135,394 B；4 组 pre-restore 快照目录存在 | `CONFIRMED`（存在/元数据）；Realm 内容完整性 `NOT_VERIFIED` |
| F: 验收备份 ZIP | 419,289 B；SHA-256 `5bb906cb…` 与记录一致；归档仅含 H2/trace/manifest；manifest 注明不含 secrets | `CONFIRMED`（存在/哈希/清单）；恢复能力 `NOT_VERIFIED` |
| F: 运维脚本/文档 | `F:\DsBit-Keycloak\scripts`、`docs` 不存在；D1/D3 记载其在原交付包（Doubao 目录，本轮未访问） | 脚本在 F: 不存在 `CONFIRMED`；交付包可用性 `NOT_VERIFIED` |
| E: 配置 | `conf\keycloak.conf` 无生效项、无 realm/import；启动参数无 `--import-realm`（D1/D3 既有记录） | `CONFIRMED`（conf 本轮核对）；启动参数 `SUPPORTED_WITH_DISCLOSURE` |
| 8081/实例当前状态 | 17:34 记录 E: PID 28728 运行；18:21 记录三服务已停止（Owner 确认关闭 TRAE）；本轮禁止探测 | `EXISTING_RECORDED_EVIDENCE`；当前实测 `NOT_VERIFIED` |
| `-local` 依赖 | Admin 本地登录（`dsbit-admin-login`）、N2b 两个 BFF Client、product-read `morrishk-product-read-local` Client 均只存在于 E: `-local` H2 | `SUPPORTED_WITH_DISCLOSURE`（D1/D3 引用历史证据）；未读 H2 |
| 已知偏差 | TTL `exp-iat=270s`（Q2a 为 300s）；`Full scope allowed` 警告 | `SUPPORTED_WITH_DISCLOSURE`（D2 引用原交付/验收证据） |

---

## 1. 方案 A1：直接启用 F: 原实例作为本地 product-read AS

**原始含义**：停止 E: 实例（或另行安排 E: 端口）后，经原交付脚本启动 F: 原部署实例接管 8081，使用原 `dsbit-business-api` Realm；启动前对 F: `data\keycloak` 再做冷备份。

| # | 评估维度 | 分析 |
|---|---|---|
| 1 | 实际操作内容及必要前置条件 | ① Owner 决定 8081 归属与 E: 实例处置（停止/另排端口）；② 定位并核验原交付包 `start-keycloak.ps1`/`stop/status/backup/restore` 脚本与 `docs\operations.md`（F: 目录无这些脚本，`NOT_VERIFIED`）；③ 启动前冷备份 F: `data\keycloak`（备份脚本位置未验证）；④ 启动 F: 实例（26.8.4，原参数应绑定 127.0.0.1:8081）；⑤ 在基线 Realm 内重建 product-read Client/Scope/Audience Mapper/Secret；⑥ 切换 BFF/DsBit 配置并复验。全部需 Owner 单独授权。 |
| 2 | 对现有 Keycloak 实例、Realm、Client、密钥和数据库的影响 | E: 实例停止期间其 `-local` H2 数据不删除、不改写（停服不等于删数据）；F: 启动后对 F: H2 产生正常读写；F: 原 Realm/Client/密钥沿用原 H2；F: `secrets\` 不被修改（仅运行时读取）；不修改 E: H2。风险：F: H2 自 2026-12-25 13:48 后未启动，首次启动可能触发 H2 迁移/写入；备份 ZIP 早于当前 H2 最终写入且不含 secrets。 |
| 3 | 是否影响现有 `dsbit-business-api-local` Realm 或其他本地应用 | 会：E: 实例停止使 `-local` Realm 上所有依赖中断（Admin 本地登录、N2b 两 BFF Client、product-read 现有 `-local` Client/链路）；`-local` 数据保留但不可用，直到 E: 恢复运行或另排实例/端口。 |
| 4 | 覆盖、删除、迁移、重建或不可逆操作 | 启动 F: 属于对 F: H2 的正常写入（非删除/覆盖）；不删除 E: H2；不迁移/不重建 Realm；但若在 F: 启动后重建 product-read Client/Secret，属新增/修改 F: 原 Realm 配置（需授权）；E: 恢复原状需重启 E:（需授权）。总体可逆性较高，但 F: 启动后的写入不可自动回滚到启动前字节状态（需依赖冷备份）。 |
| 5 | 对端口、Issuer、Discovery、JWKS、Token 验证、Morrishk BFF 配置的影响 | F: 接管 127.0.0.1:8081 后，基线 Realm Discovery 预期返回 issuer `http://127.0.0.1:8081/realms/dsbit-business-api`（逐字符基线）；JWKS 由基线 issuer 派生；Token 的 `iss` 应为基线 issuer、`aud` 需满足 Ds Bit 固定 `dsbit-business-api`（`jwt_verifier.py`）；BFF `MORRISHK_DSBIT_TOKEN_ENDPOINT` 与 Ds Bit `ICPDF_PRODUCT_READ_ISSUER` 必须从 `-local` 切换到基线；现有 `-local` Client 不存在于基线 Realm，需重建 `morrishk-product-read-*` Client/Scope/Mapper/Secret。 |
| 6 | 失败模式及可观察失败信号 | F: 启动失败/H2 迁移失败/端口占用 → 进程退出、8081 无监听、日志错误；Discovery 404/issuer 不符；JWKS 结构异常；Token `iss`/`aud` 不符或验签失败；BFF 502/401；Admin 线不可用；F: 脚本缺失导致无法按原流程启动/备份；E: 停止后未成功接管造成 product-read 全断。 |
| 7 | 回滚条件、回滚步骤及可行性 | 条件：F: 启动失败、基线验证失败或 Owner 决定回退。步骤（需授权）：停止 F: 实例 → 若 F: H2 已被写入且需恢复，按 F: 备份/冷备份恢复（恢复能力 `NOT_VERIFIED`，且备份不含 secrets，需保留原 secrets）→ 以原参数重启 E: 实例 → 将 BFF/DsBit 配置切回 `-local` → 复验原状态。可行性：两套 H2 独立，E: 未删数据，理论上可回退；但 F: 启动后的写入回滚与恢复能力未验证，回滚不是零风险。 |
| 8 | 恢复后必须完成的验证项目 | ① `GET /realms/dsbit-business-api/.well-known/openid-configuration` HTTP 200 且 `issuer` 逐字符等于 `http://127.0.0.1:8081/realms/dsbit-business-api`；② JWKS 200、结构符合原验收（2×RSA：sig RS256 / enc RSA-OAEP，kid 存在）；③ Token 签发/验签闭环（iss/aud/exp/kid/RS256）；④ BFF→Ds Bit `product.read` 成功/403/错误映射回归；⑤ Admin 线影响确认；⑥ 基线 Realm 内 product-read Client/Scope/Mapper/Secret 配置核对；⑦ 检查 TTL/Full scope allowed 偏差处置。均属后续新授权窗口。 |
| 9 | 尚缺少的证据与实施前置条件 | F: 实例可启动性 `NOT_VERIFIED`；F: 交付脚本/文档位置与可用性 `NOT_VERIFIED`（F: 无 scripts/docs）；F: H2 内容级 Realm 完整性 `NOT_VERIFIED`；当前 8081/进程状态 `NOT_VERIFIED`；F: 冷备份方式（脚本缺失）；F: secrets 内容/可用性未验证（仅文件名/大小/mtime）；恢复能力 `NOT_VERIFIED`；Admin 线处置与 8081 归属 `NOT_DECIDED`；实施授权 `NOT_GRANTED`。 |

**A1 状态**：`NOT_DECIDED`；恢复能力 `NOT_VERIFIED`；实施 `NOT_GRANTED`。

---

## 2. 方案 A2：从 F: 实例导出 Realm JSON，导入 E: 实例（E: 内并存两个 Realm）

**原始含义**：在 A1 启停授权基础上，经 Admin REST 从 F: 实例导出基线 Realm JSON，再导入 E: 实例，使 E: 同时存在基线 Realm 与 `-local` Realm；导出物含 Realm 密钥与 Client Secret，必须按 Secret 管理规则处理。

| # | 评估维度 | 分析 |
|---|---|---|
| 1 | 实际操作内容及必要前置条件 | ① 需先启动 F: 实例（同 A1 的启动/脚本前置，或 Owner 明确其他导出方式）；② 需 Keycloak Admin REST 凭据与导出/导入授权（本工单禁止）；③ 导出 Realm JSON（含密钥/Client Secret）并安全暂存（不落明文、不出授权目录）；④ 在 E: 实例导入为 `dsbit-business-api`；⑤ 核对导入配置与历史 `configuration_summary.json` 一致；⑥ 重建 product-read 专属配置/Secret（如导出已含原 Client，需确认原 Client 是否包含 product-read 配置——原基线早于 product-read，预计仍需重建）；⑦ 切换 BFF/DsBit 配置并复验。 |
| 2 | 对现有 Keycloak 实例、Realm、Client、密钥和数据库的影响 | E: 新增一个 Realm（写入 E: H2），`-local` 保留不动；F: 需启动并可能产生 H2 写入/导出读取；导出物含密钥/Secret，敏感度高；导入会在 E: 生成/携带原 Realm 密钥与 Client Secret，可能与 F: 原密钥重复使用；不删除 E: `-local`。 |
| 3 | 是否影响现有 `dsbit-business-api-local` Realm 或其他本地应用 | 较小：E: 保持运行，`-local` 与 Admin 线不受直接修改；但导入 Realm 与 `-local` 同实例并存，需确认端口/主机名/issuer 配置不冲突；BFF/DsBit 切换后原 `-local` product-read 链路才停用（可回退）。 |
| 4 | 覆盖、删除、迁移、重建或不可逆操作 | 属新建写入（E: 新增 Realm）；不覆盖 `-local`；回滚可删除导入 Realm（但删除 Realm 属破坏性 Admin 操作，需确认无残留引用）；导出/导入含密钥材料，存在敏感信息扩散风险；非不可逆但需严格 Secret 管控。 |
| 5 | 对端口、Issuer、Discovery、JWKS、Token 验证、Morrishk BFF 配置的影响 | E: 继续占用 8081；导入后 `GET /realms/dsbit-business-api/...` 应在 E: 返回基线 issuer（与冻结基线逐字符一致）；JWKS 由导入 Realm 密钥生成；Token iss/aud 需验证；BFF/DsBit 配置从 `-local` 切换至基线；`-local` 端点仍存在但不再作为 product-read 基线。 |
| 6 | 失败模式及可观察失败信号 | F: 启动/导出失败；导出物含明文 Secret 泄露风险；导入失败/部分对象缺失（Client/Scope/Mapper/密钥不一致）；导入后 Discovery/JWKS 结构不符；Token 验签失败（密钥/客户端不一致）；E: H2 写入异常；导入 Realm 与 `-local` 同名冲突（若已存在）。 |
| 7 | 回滚条件、回滚步骤及可行性 | 条件：导入失败、验证不通过或 Owner 决定回退。步骤（需授权）：Admin REST 删除 E: 中导入的基线 Realm（不影响 `-local`）→ 将 BFF/DsBit 配置切回 `-local` → 复验原链路；若 F: 仅用于导出，停止 F: 实例恢复原状态。可行性：较高（不触碰 `-local`），但删除 Realm 与 Secret 清理需审计；导出物若泄露需额外处置。 |
| 8 | 恢复后必须完成的验证项目 | 同 A1 的 Discovery/Issuer/JWKS/Token/业务链验证；另核对导入 Realm 的 Client/Scope/Mapper/密钥与历史 `configuration_summary.json`/KC 验收口径一致；确认 `-local` 仍可回退使用；确认 E: 与 F: 的 issuer/audience 配置无冲突。 |
| 9 | 尚缺少的证据与实施前置条件 | F: 启动与导出能力 `NOT_VERIFIED`；Admin REST 凭据/授权 `NOT_GRANTED`；导出物 Secret 管控方案未定义；导入兼容性（同版本 26.8.4 但实际迁移/导入结果）`NOT_VERIFIED`；E: 当前运行状态 `NOT_VERIFIED`；交付脚本可用性 `NOT_VERIFIED`；恢复能力未验证。 |

**A2 状态**：`NOT_DECIDED`；高敏 Secret/Admin REST 前置 `NOT_GRANTED`。

---

## 3. 方案 B：基于已验证原始配置重建基线 Realm（不依赖 F: 运行）

**原始含义**：以原交付包配置（`configure-keycloak.py`、`docs/oauth2-configuration.md`、`evidence/configuration_summary.json`、KC-01～KC-14 验收证据）为依据，在目标实例（E: 或全新实例）创建名为 `dsbit-business-api` 的 Realm + 合成 Client `dsbit-local-synthetic-client` + `product.read`/`evidence.read` Scope + `dsbit-audience` Mapper；合成 Client Secret 重新生成，不读取/迁移 F: Secret。

| # | 评估维度 | 分析 |
|---|---|---|
| 1 | 实际操作内容及必要前置条件 | ① Owner 明确目标实例（E: 或新实例）与 8081 归属；② 获取并只读核对原配置脚本/文档/配置摘要（位于 Doubao 交付目录，本轮未访问，`NOT_VERIFIED`）；③ 按目标实例适配脚本（原脚本面向 12-25 全新 master）；④ Admin REST 写授权创建 Realm/Client/Scope/Mapper；⑤ 重新生成 Client Secret 并按 Secret 规则交付；⑥ 在基线 Realm 内配置 product-read 专属 Client/Scope/Mapper/Secret；⑦ 按 KC-01～KC-14 复验；⑧ 切换 BFF/DsBit 配置并复验。 |
| 2 | 对现有 Keycloak 实例、Realm、Client、密钥和数据库的影响 | 纯新增目标实例内的新 Realm（若选 E:，写入 E: H2；不触碰 `-local`）；不依赖 F: 运行、不读取 F: H2/Secret；新生成的 Client Secret 与原 F: Secret 不同；原 F: 部署保持不动。若选 E:，需确认 8081 实例运行（当前状态 `NOT_VERIFIED`）。 |
| 3 | 是否影响现有 `dsbit-business-api-local` Realm 或其他本地应用 | 较小：不修改 `-local`；Admin 线与原 `-local` 依赖保持；但若最终将 BFF/DsBit 切至新基线 Realm，原 `-local` product-read 链路停用（可回退配置）；若选全新实例需另占端口/实例。 |
| 4 | 覆盖、删除、迁移、重建或不可逆操作 | 纯新增，不覆盖/删除；属“重建”而非“恢复原数据”：原 Realm 的用户/历史/密钥不迁移；回滚可删除新建 Realm（需授权）并切回 `-local`；无 F: 数据风险。 |
| 5 | 对端口、Issuer、Discovery、JWKS、Token 验证、Morrishk BFF 配置的影响 | 新建 Realm 名 `dsbit-business-api` 后，目标实例上 Discovery issuer 应为冻结基线（逐字符）；JWKS 由新密钥生成；Token iss/aud 需按新 Client/Scope 验证；BFF/DsBit 配置切至基线；已知偏差（TTL 270s、Full scope allowed）会复现，需 Owner 处置。 |
| 6 | 失败模式及可观察失败信号 | 配置脚本/文档不可用或与当前版本不兼容；Admin REST 写失败/部分对象缺失；新 Realm 配置与历史摘要不一致；Secret 生成/交付失败；Discovery/JWKS/Token 验签不符；KC-01～KC-14 复验失败；若选 E: 而实例未运行/端口冲突。 |
| 7 | 回滚条件、回滚步骤及可行性 | 条件：创建/验证失败或 Owner 决定回退。步骤（需授权）：删除新建的 `dsbit-business-api` Realm（不影响 `-local`）→ BFF/DsBit 配置切回 `-local` → 复验原链路；若选新实例则停止/移除新实例（需授权）。可行性较高；但删除 Realm/清理 Secret 需审计；新建期间不影响原 `-local`。 |
| 8 | 恢复后必须完成的验证项目 | Discovery issuer 逐字符=基线、JWKS 结构、Token 签发/验签、KC-01～KC-14 复验、product-read Client/Scope/Mapper/Secret 核对、BFF→DsBit 业务链与错误映射回归、TTL/Full scope allowed 偏差处置确认。 |
| 9 | 尚缺少的证据与实施前置条件 | 原配置脚本/文档/配置摘要/验收证据在当前环境中的可读性与适配性 `NOT_VERIFIED`（Doubao 目录未访问）；目标实例选择 `NOT_DECIDED`；Admin REST 写授权/Secret 生成授权 `NOT_GRANTED`；目标实例当前运行状态 `NOT_VERIFIED`；KC 验收脚本可运行性 `NOT_VERIFIED`；偏差处置 `NOT_DECIDED`。 |

**B 状态**：`NOT_DECIDED`；前置证据 `NOT_VERIFIED`。

---

## 4. 方案 C1：Owner 正式把 `-local` 定为新基线

**原始含义**：Owner 书面裁定 `-local` 为新基线（推翻 P8 复核裁定），同步更新 P1 基线记录、契约/审核留档、BFF 与 Ds Bit issuer 环境变量（`MORRISHK_DSBIT_TOKEN_ENDPOINT`、`ICPDF_PRODUCT_READ_ISSUER` 等）。

| # | 评估维度 | 分析 |
|---|---|---|
| 1 | 实际操作内容及必要前置条件 | ① Owner 正式书面裁定改变冻结基线（本工单不裁定、不建议）；② 修订 P1 基线记录、P8 复核/验收留档、契约相关引用；③ 更新 Morrishk BFF token endpoint/issuer 与 Ds Bit `ICPDF_PRODUCT_READ_ISSUER`（若当前已是 `-local`，可能仅需确认/文档化）；④ 处理 `-local` 与原基线的配置差异（TTL 270s、Full scope allowed、Client 命名/语义）；⑤ 复验基线（新值）。 |
| 2 | 对现有 Keycloak 实例、Realm、Client、密钥和数据库的影响 | 不改 Keycloak/H2/Client/密钥/DB（当前 `-local` 继续运行）；但会改变治理基线记录，使 `-local` 成为批准基线；原 F: `dsbit-business-api` 数据不再作为恢复目标（保留在盘）。 |
| 3 | 是否影响现有 `dsbit-business-api-local` Realm 或其他本地应用 | 无技术破坏；继续使用 `-local`，Admin 线与 product-read 现状不变；但需确认原基线其他下游/契约引用同步更新。 |
| 4 | 覆盖、删除、迁移、重建或不可逆操作 | 无技术覆盖/删除；属治理决定与文档/配置更新；裁定撤销可逆性低（需再次 Owner 裁定并回改多处记录）。 |
| 5 | 对端口、Issuer、Discovery、JWKS、Token 验证、Morrishk BFF 配置的影响 | 端口/Discovery/JWKS 仍为 `-local`；若配置已指向 `-local` 则无需切换；Issuer 变为 `.../realms/dsbit-business-api-local`，与现行冻结值不同；Token iss 相应变化；BFF/DsBit 若已为 `-local` 则保持，但基线记录/契约需改写；需重新确认 audience（仍 `dsbit-business-api`）与验签配置一致。 |
| 6 | 失败模式及可观察失败信号 | Owner 裁定与历史 Q10a/P1/P8 复核冲突引发治理争议；文档/配置不同步导致验收口径混乱；`-local` 与原基线差异（TTL 270s、Full scope allowed、Client 语义）未处置；后续审计无法解释基线变更依据。 |
| 7 | 回滚条件、回滚步骤及可行性 | 条件：Owner 改变决定。步骤：再次书面裁定恢复原基线 `dsbit-business-api`、回改 P1/契约/审核记录与配置；若期间未改 Keycloak/数据，技术回滚容易，但治理记录回滚复杂、公信力受损。 |
| 8 | 恢复后必须完成的验证项目 | 按新基线复验 Discovery issuer（`-local` 逐字符）、JWKS、Token、BFF/DsBit 链路、Admin 线；更新并复核所有基线/契约/审核文档；确认 `-local` 配置差异已披露或修复。 |
| 9 | 尚缺少的证据与实施前置条件 | Owner 正式新基线裁定 `NOT_DECIDED`（且与现行裁定冲突）；全量受影响文档/契约/配置清单未盘点；`-local` 与原基线差异的完整清单/处置方案未定义；不建议在本工单内推荐。 |

**C1 状态**：`NOT_DECIDED`；不推荐；与 Owner 现行裁定冲突。

---

## 5. 方案 C2：按契约新建基线 Realm

**原始含义**：以“新基线”而非“恢复原 Realm”的名义，按契约新建名为 `dsbit-business-api` 的 Realm（D2 将 C2 描述为并入 B 的做法，但 C2 单独保留为治理路径）。

| # | 评估维度 | 分析 |
|---|---|---|
| 1 | 实际操作内容及必要前置条件 | ① Owner 正式决定采用“新基线”路径（区别于恢复原 F: Realm）；② 明确目标实例/端口；③ 按契约与配置口径新建 Realm/Client/Scope/Mapper、生成新 Secret（技术步骤与 B 高度重叠）；④ 更新基线/契约/验收记录（“新基线”名义）；⑤ 切换 BFF/DsBit 配置并复验。 |
| 2 | 对现有 Keycloak 实例、Realm、Client、密钥和数据库的影响 | 与 B 类似：在目标实例新增 Realm（若选 E: 写入 E: H2，不触碰 `-local`）；不依赖 F: 运行；生成新密钥/Secret；不改 `-local`；原 F: 保持不动。 |
| 3 | 是否影响现有 `dsbit-business-api-local` Realm 或其他本地应用 | 较小：不修改 `-local`，Admin 线保持；若切换基线后 product-read 改用新 Realm，原 `-local` product-read 链路停用（可回退）；若新实例需另占端口。 |
| 4 | 覆盖、删除、迁移、重建或不可逆操作 | 纯新增/重建（非恢复原数据）；不覆盖 `-local`；回滚删除新建 Realm（需授权）并切回；治理上会产生“新基线”文档变更。 |
| 5 | 对端口、Issuer、Discovery、JWKS、Token 验证、Morrishk BFF 配置的影响 | 新 Realm 名为 `dsbit-business-api`，issuer 预期等于冻结基线；JWKS/Token 由新配置生成；BFF/DsBit 配置需切换；需确认与现行契约/基线文件一致，避免“名称相同但实体为新”的审计歧义。 |
| 6 | 失败模式及可观察失败信号 | 与 B 相同的配置/Secret/验收失败风险；额外治理风险：把“新建”表述为“恢复”造成审计误导；契约/验收文档未同步；目标实例未运行/端口冲突。 |
| 7 | 回滚条件、回滚步骤及可行性 | 条件：失败或 Owner 改变决定。步骤（需授权）：删除新建 Realm → 切回 `-local` → 回退文档/基线变更；技术回滚与 B 相同；治理回滚成本高于 B。 |
| 8 | 恢复后必须完成的验证项目 | Discovery issuer/JWKS/Token/业务链验证；按契约与 KC-01～KC-14 复验；核对新 Realm 与冻结基线的配置口径；明确标注为“新基线/新建”而非恢复原 F: 数据。 |
| 9 | 尚缺少的证据与实施前置条件 | Owner 新基线决策 `NOT_DECIDED`；目标实例/端口 `NOT_DECIDED`；契约新建流程/验收清单未在本轮核验；Admin REST/Secret 授权 `NOT_GRANTED`；与 B 的边界/命名治理需 Owner 明确。 |

**C2 状态**：`NOT_DECIDED`；不推荐；与 B 高度重叠且治理成本更高。

---

## 6. 九维度汇总对照

| 维度 | A1 | A2 | B | C1 | C2 |
|---|---|---|---|---|---|
| 操作内容/前置 | 启动 F: 原实例 + 重建 product-read 配置 + 切配置 | 启动/借用 F: 导出 → 导入 E: + Secret 管控 + 切配置 | 用原配置脚本在目标实例新建 Realm + 新 Secret + 切配置 | Owner 改基线 + 文档/配置同步 | 以新基线名义新建 Realm + 文档/配置 |
| 对 Keycloak/Realm/Client/密钥/DB | E: 停用（数据保留）；F: 启动写入；F: Realm 原样 | E: 新增 Realm；F: 启动/导出；导出物含密钥/Secret | 目标实例新增 Realm；新密钥/Secret；不依赖 F: | 不改 Keycloak/DB | 目标实例新增 Realm；新密钥/Secret |
| 对 `-local`/其他本地应用 | E: 停用期间 Admin 线/product-read 中断 | `-local` 保留；配置切换后 product-read 改基线 | `-local` 保留；配置切换后改基线 | 继续用 `-local` | `-local` 保留；切换后改基线 |
| 覆盖/删除/迁移/重建/不可逆 | 启动写入；不删 E:；重建 product-read 配置 | 新建导入；可删除导入 Realm；Secret 扩散风险 | 纯新增/重建；可删新建 Realm | 无技术破坏；治理变更可逆性低 | 纯新增/重建；治理变更 |
| 端口/Issuer/Discovery/JWKS/Token/BFF | F: 接管 8081；issuer 基线；BFF/DsBit 需切换 | E: 8081 并存；issuer 基线；需切换 | 目标实例 8081（或新实例）；issuer 基线；需切换 | 保持 `-local`；issuer 非冻结值；需改文档/基线 | 新 Realm issuer 基线；需切换 |
| 失败模式/信号 | F: 启动失败/H2 迁移失败/端口占用/脚本缺失；Discovery 404/issuer 不符；Token 验签失败；Admin 线断 | 导出/导入失败、Secret 泄露、对象缺失、Token 验签失败 | 脚本/文档不可用、配置不一致、Secret 失败、验收失败 | 治理冲突、文档/配置不同步、差异未处置 | 同 B + 审计歧义 |
| 回滚条件/步骤/可行性 | 停 F: →（必要时恢复冷备份）→ 重启 E: → 切回配置；可行性中（F: 写入回滚未验证） | 删导入 Realm → 切回 `-local` → 停 F:；可行性较高 | 删新建 Realm → 切回 `-local`；可行性较高 | 再次裁定并回改记录；技术易、治理难 | 删新建 Realm + 回退文档；技术较高、治理难 |
| 恢复后验证 | Discovery issuer 逐字符/JWKS/Token/业务链/Admin 线/Client 配置/偏差处置 | 同 A1 + 导入配置一致性 + `-local` 回退可用 | 同 A1 + KC-01～KC-14 复验 + 偏差处置 | 新基线 Discovery/JWKS/Token/链路/文档一致性 | 同 B + 新基线契约/文档一致性 |
| 缺失证据/前置 | F: 启动/恢复能力、脚本位置、H2 内容、当前端口状态、secrets 可用性均 `NOT_VERIFIED`；Owner 授权缺失 | Admin REST/Secret 授权、导出导入兼容性、F: 启动/脚本、E: 当前状态 `NOT_VERIFIED` | 原配置脚本/文档可读性与适配性 `NOT_VERIFIED`；目标实例/Admin REST/Secret 授权缺失 | Owner 新基线裁定（与现行冲突）；影响面清单缺失 | Owner 新基线决策、目标实例、契约流程、Admin REST/Secret 授权缺失 |

## 7. 独立推荐（仅技术建议）

- **首选：A1（有条件）**。理由：唯一直接恢复原 F: `dsbit-business-api` Realm 数据的路径，issuer 天然匹配冻结基线；F: 数据/版本在盘，备份哈希校验一致；不删除 E: `-local` 数据；回滚路径清晰。
- **不首选 A2**：依赖 F: 启动导出 + Admin REST 导出/导入 + 高敏 Realm 密钥/Secret 管控；复杂度和泄露风险高于 A1。
- **不首选 B**：属重建而非恢复原数据；原配置脚本/文档位于未访问的 Doubao 交付目录，可用性/适配性 `NOT_VERIFIED`；需重新生成 Secret 并复跑 KC 验收。
- **不推荐 C1**：与 Owner 现行裁定直接冲突，且不消除 `-local` 与原基线的配置差异。
- **不推荐 C2**：与 B 高度重叠，属新基线治理决策而非恢复原 Realm，治理与审计成本更高。
- **推荐前置条件**：见 `OWNER_DECISION_REGISTER.md`；在 Owner 授权启动 F: 实例/核验交付脚本/确定 8081 归属前，A1 仍不可执行；若这些前置无法满足，则建议转为 `NO_RECOMMENDATION / BLOCKED`，先补充受限验证，不强行实施。
- **推荐状态**：技术建议，不构成 `OWNER_APPROVED`；A1/A2/B/C1/C2 全部 `NOT_DECIDED`，恢复实施 `NOT_GRANTED`。
