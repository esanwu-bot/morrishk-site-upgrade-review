# WO-DSB-ADMIN-03｜本轮本地开发交付收口与 Owner 验收记录

- 工单：`WO-DSB-ADMIN-03`（`OWNER_AUTHORIZED`，2026-12-26，P0）
- 收口日期：2026-12-26
- **Owner 正式裁定**：**`OWNER_ACCEPTED`**（Owner 于 2026-12-26 在收到 Reviewer 的 `PASS_WITH_DISCLOSURE` 源码审查结论与定案建议后，明确选择“确认 `OWNER_ACCEPTED` 收口”，非开发方代签）。
- 定案依据：Reviewer 对 R2（F-03）的源码审查结论 **`PASS_WITH_DISCLOSURE`**，及 Reviewer 关于“先完成第 1–3 项状态收口（Owner 接受、保留 `PASS_WITH_DISCLOSURE` 披露、冻结本轮范围）、再单独决定下一工作项”的建议。

---

## 1. 验收固定基线（冻结，不再改动）

代码仓库（Codeup，SSH）：`git@codeup.aliyun.com:5f0af04d5fd102f22f6b747c/icpdf-extractor.git`
代码分支：`feat/dsbit-admin-local-dev-wo03`（已同步推送至该分支且 `HEAD` 固定如下）

| 标识项 | 固定值 |
| --- | --- |
| 仓库基线提交 | `96ec641547880910ec3989c3f797d666291e0067` |
| 初审应用 / 测试提交 | `144b9a0a45312bb3964443f16b29e9c0da3a95bc` / `f278b5ea1908ed403b5b38ae9c1e6d868310b4f7` |
| R1 应用 / 测试提交（F-01～F-05） | `c8c67d9ec941fe9bda3b87a4ec2a9990faa7f8fd` / `b31222ee4920c248085c61b5984b315054f9e752` |
| **R2 最终固定应用提交** | **`6372f4817140ed958125af7fc9a45e711b9179ea`** |
| **Owner 接受的目标测试提交（分支冻结 HEAD）** | **`2b4ae719bfc96aedb02633b51cf39a9570971331`** |
| **`2b4ae71` Git Tree SHA-1** | `bea919ea087ca48d01a989580a0b1ca06c979606` |
| Reviewer 本轮源码审查读取的审核提交 | `19eae0ca660ec8fc31fb411f12e1ae3174407170`（6 个源码快照 blob SHA-1 已与 Reviewer 核对一致） |

代码与仓库范围核验（此前已核验，保持有效）：全部交付代码位于新增 `admin/` 目录；根 `pyproject.toml` 与 `src/icpdf/**` 零改动。Codeup 远端 `main`（`853a80dd…`）与审核仓库 `main`（`acab0473…`）未改动。初审、R1、R2 各审核交付目录与既有已推送提交均未改写。

## 2. 保留的 Reviewer 结论与披露事项（原文要点如实登记）

**Reviewer 结论：`PASS_WITH_DISCLOSURE`（源码审查结论，不是完整的独立执行验收）。**
Reviewer 已独立核对 GitHub 返回的 6 个源码快照 blob SHA-1 与目标 `2b4ae71` blob 完全一致，确认 F-03 在默认 `LocalPublicProjection` 下的公开搜索、公开详情、物理残留与可读状态区分、重试与人工处理状态语义符合修复目标；R1 中 F-01、F-02、F-04、F-05 的通过结论不受本轮影响。

**随本轮接受一并保留、不抹除的披露事项：**

1. **Reviewer 尚未在本地独立重建完整 Git Tree**：受 Reviewer 环境文本读取接口限制（无法直接还原二进制增量 bundle 到本地 Git 对象库），`git write-tree == bea919ea…` 未由 Reviewer 本机执行。
2. **Reviewer 尚未独立运行 R2 的 80 项测试**：Reviewer 未把执行方提供的 `80 passed` 记录（执行方干净克隆实测 Python 3.13.14 / pytest 9.2.0 为 `80 passed`）冒充为 Reviewer 独立测试结果。（Reviewer 独立复跑记录为初审与 R1 的 `62 passed` / `76 passed`。）
3. **自定义投影实现的读取守卫契约边界风险**：`create_admin_app()` 允许注入任意 `PublishEffectPort`，基类 `set_read_guard()` 只保存回调，并未在基类层面强制所有自定义实现的 `search_public()` / `get_public()` 调用该回调。当前默认 `LocalPublicProjection` 已正确执行守卫；若未来注入未遵守该契约的自定义 `PublishEffectPort` 实现，公开读取存在绕过该层守卫的可能。

**自定义投影边界的后续约束记录（不改变已冻结代码）**：本轮接受范围内仅承诺默认 `LocalPublicProjection` 行为。后续若接入新的 `PublishEffectPort` 实现，必须把“在 `search_public`/`get_public` 中强制执行 `read_guard`”列为接口强制契约并补注入自定义投影的验证测试；该强化项及 Reviewer 本地独立重建/复跑留作后续独立工作项候选，不回改已冻结提交 `2b4ae71`。

## 3. 本轮范围冻结声明（第 3 项定案内容）

- WO-DSB-ADMIN-03 **本地应用开发交付收口**，接受基线即上述 `6372f48`（应用）与 `2b4ae71`（测试）。
- 本次 `OWNER_ACCEPTED` **仅表示对本地可运行、合成数据、内存存储、模拟 OIDC 开发版本的范围收口认可**，**不自动授权**以下任何事项：
  - 生产或预生产环境部署、对外发布；
  - 真实 Keycloak / OIDC Client 注册或联调、真实凭据配置；
  - 真实数据库接入、DDL / migration 执行、旧站 MySQL 连接、真实业务数据处理；
  - EC 外发（21 份继续保持 `PREPARED_NOT_SENT`）或 `/evidence` 开发。
- 治理与准入边界保持不变：**WP-A 仍为 `BLOCKED`、P0 `1/15`、`G-07` 未豁免**；`ede1b4e` 固定基线及 `EC-OPS-05` 定稿前只保留实际选定环境域名的规则不受影响。Owner 接受 WO-03 不等于豁免 `G-07` 或解除 WP-A 阻塞。

## 4. 下一工作项原则（第 4 项）

下一工作项（例如独立执行环境复验、自定义投影守卫契约强化、后续功能或集成任务）须**单独确定任务范围与授权依据后再启动**，不直接跳入仍为 `BLOCKED` 的 WP-A，不借本轮接受扩大任何真实环境或外部集成权限。
