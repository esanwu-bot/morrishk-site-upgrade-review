# ORY HYDRA PoC 销毁记录（POC-09）

- **关联工单：** `WO_ORY_HYDRA_NONPROD_POC_EVAL_20261223`
- **销毁执行日期：** 2026-12-23（UTC）
- **销毁执行人：** 本地执行 Agent
- **POC-09 销毁核验人：** `wuxiaoxian`
- **当前状态：** `PENDING_OWNER_VERIFICATION`（执行侧已清理并留存命令输出；不代替 `wuxiaoxian` 的核验签字）
- **Reviewer 复核意见：** 第一轮复核认为执行记录基本通过，清理流程完整（容器/卷/镜像/进程/临时目录/挂载清理及 subuid/gid 恢复证据齐全）；第三轮复核确认销毁签收责任分离及 `PENDING_OWNER_VERIFICATION` 状态通过，同时标记 `REVIEWER_CONTENT_REVIEW: PASS`、`REVIEWER_HASH_VERIFICATION: PENDING`。**Owner `wuxiaoxian` 尚未完成 POC-09 核验签收**；执行 Agent 完成清理不等于 POC-09 已完成 Owner 核验。
- **PoC 运行区间：** 2026-12-23T03:00:15Z（PostgreSQL 容器创建）～2026-12-23T03:24:20Z（清理核验结束），约 24 分钟，远低于 7 天上限（2026-12-30）。
- **销毁范围：** 隔离 Docker 内的全部 POC 容器、命名卷、镜像、临时网络命名空间；临时 Docker/rootlesskit 进程；`/tmp/hydra-poc-*` 下临时二进制、镜像 tar、合成密钥、客户端 secret、Token、配置、日志、证据文件；以及 `/etc/subuid`、`/etc/subgid` 临时修改。未触碰生产、G0、业务卷/配置/密钥、正式登记文件、`Reviewer: PENDING` 或 Git。

## 1. 销毁前状态（2026-12-23T03:24:00Z 采集）

```text
--- docker ps -a ---
poc-hydra-as-20261223|oryd/hydra:v2.3.0|Exited (0) 37 seconds ago|
poc-hydra-pg-20261223|postgres:16.9-alpine|Up 23 minutes|

--- docker images ---
python:3.12-slim|723f5e668f12|120MB
postgres:16.9-alpine|dca9c7aa70c7|276MB
oryd/hydra:v2.3.0|f116c8174bd6|50MB

--- docker volume ls ---
poc-hydra-pgdata-20261223|local|/tmp/hydra-poc-docker/data/volumes/poc-hydra-pgdata-20261223/_data

--- docker network ls ---
host|host|local
none|null|local

--- /etc/subuid / /etc/subgid (cleanup temporary changes) ---
before_restore: user:1:1233
original_backup: user:100000:65536
before_restore_hash: d69ca85111c3bee0d7a18434ca5fe6a7ab7322246fa83aa07350d9ae8626b8b5
original_backup_hash: 0c5a56b12c4a3cf2597348d4cb9e57d9d4c25eeeb44b5acc593eb144e3aa647c

--- /tmp/hydra-poc-* dirs before cleanup ---
/tmp/hydra-poc-docker
/tmp/hydra-poc-evidence
/tmp/hydra-poc-images
/tmp/hydra-poc-rootless
/tmp/hydra-poc-run
/tmp/hydra-poc-secrets
/tmp/hydra-poc-tools
```

> 说明：PoC 镜像 tar、临时密钥、客户端 secret、JWT、私钥 JWK 仅存在于 `/tmp/hydra-poc-*` 的受限权限文件中；未写入本记录、报告、Git 或聊天。`poc-hydra-pg-20261223` 的命名卷为 POC-only 卷，不是业务卷或主机 bind mount。

## 2. 销毁操作与命令输出

### 2.1 删除容器、数据卷与镜像（03:24:06Z 起）

执行的命令：`docker rm -f poc-hydra-as-20261223 poc-hydra-pg-20261223`、`docker volume rm poc-hydra-pgdata-20261223`、`docker rmi -f oryd/hydra:v2.3.0 postgres:16.9-alpine python:3.12-slim`。

```text
POC09_CLEANUP_START=2026-12-23T03:24:06Z
--- rm containers ---
poc-hydra-as-20261223
poc-hydra-pg-20261223
rm_containers_rc=0

--- docker ps -a after rm ---
(empty)
ps_rc=0

--- rm volume ---
poc-hydra-pgdata-20261223
rm_volume_rc=0

--- docker volume ls after rm ---
(empty)
volume_ls_rc=0

--- rmi images ---
Untagged: oryd/hydra:v2.3.0
Deleted: sha256:f116c8174bd68d953e094eae204c143515cca04f8bafe1c02911ee989cb5df4f
Deleted: sha256:875f8c8b03f7aeaf230ae6bf0f2f00c2f31a8a44bb1941462e339e65eb511694
Deleted: sha256:e38548af825233e602725c9748a10409deff594f49d3030e5d690414c9858b05
Deleted: sha256:ce5a8cde9eeef09160653b9c3d14f0c1c0e2900033476a5f2a9fc950161c0eb2
Untagged: postgres:16.9-alpine
Deleted: sha256:dca9c7aa70c71caf8bcc48c8ec40658c1fdf2d1e4e8d26bc27d4d18e030d779a
Deleted: sha256:bd760b456873db136bb208aa09c3713c45ba28f2b2808204f161b09767b16f50
Deleted: sha256:cc39f9c4ed2fccf51dda4b69a772d988b88565faaef5b0726b2b7a5d43b474cb
Deleted: sha256:f0931bb216c95347d7b883d6ec4d1ca891dbebb9bb8e6cfd275ce1072d32fd9a
Deleted: sha256:01a6a0388ffa205d44cd67d9f496fb19be18bcbf7c40c4f95083b8d7384bab6b
Deleted: sha256:8358ccf6a9fe95634ca640b16544c484328b31888e8ae0b41e3cfb040f5d4472
Deleted: sha256:a21a088ffa7674b0df9299a634c3568c365b547048087f54c94a52db40749dad
Deleted: sha256:e61f06936fd0e703711256d5e9866070f8b9b913c74451576b0162466240ae15
Deleted: sha256:bae37dd0decffe470f35a93429f888796e1e0d6ce554c022c304bce289b1c4db
Deleted: sha256:08cea51d04d65c3953b68d118a4a7a4a10464e3bc58ccdc2fa95b8a003d5f603
Deleted: sha256:8fa9c7b3f43f82312c49f9a94ea0bb012a53d4cd8b1761ae28b694ebac1a8508
Deleted: sha256:418dccb7d85a63a6aa574439840f7a6fa6fd2321b3e2394568a317735e867d35
Untagged: python:3.12-slim
Deleted: sha256:723f5e668f1236dad0dddf33cafd94cf6761ae91d42885cc04213133fb41d6d9
Deleted: sha256:502c0cf4f79a97d46d2cdca81d7828a72350faee0c04cad2ba74b6e7a33b16e7
Deleted: sha256:463ab3cfd3218e37bd1122fa34c582939556b84486c8835b8c40e816ee6c8231
Deleted: sha256:0782edc06ee5ba29445cc3157c49f861052e2485701f06f96c80685eb0388505
Deleted: sha256:5b11032656790007429937b1b817bd11c005fbae30d9dc7733e7fadbe47c8f92
rmi_rc=0

--- docker images after rmi ---
(empty)
images_rc=0

--- docker network ls ---
host|host|local
none|null|local
net_ls_rc=0
```

**网络清理说明：** 本 PoC 的 `dockerd` 使用 `--bridge=none`，未创建任何自定义 Docker 网络；`docker network ls` 仅显示内置 `host`、`none`，无用户自定义网络可删除。承载隔离通信的 rootlesskit `unshare -n` 网络命名空间随临时 `dockerd`/rootlesskit 进程销毁而消失。

### 2.2 停止临时 Docker 进程、恢复系统文件与删除临时目录（03:24:16Z～03:24:20Z）

```text
POC09_PROCESS_AND_TMP_CLEANUP_START=2026-12-23T03:24:16Z
target_pids=1798 1804 1816 1828   # rootlesskit / child / dockerd / containerd
remaining_hydra_poc_procs: (empty)

--- restore /etc/subuid and /etc/subgid ---
subuid_content=user:100000:65536
subgid_content=user:100000:65536
restored_hashes:
0c5a56b12c4a3cf2597348d4cb9e57d9d4c25eeeb44b5acc593eb144e3aa647c  /etc/subuid
0c5a56b12c4a3cf2597348d4cb9e57d9d4c25eeeb44b5acc593eb144e3aa647c  /etc/subgid
expected_orig_hash=0c5a56b12c4a3cf2597348d4cb9e57d9d4c25eeeb44b5acc593eb144e3aa647c

--- remove temporary POC directories/files ---
rm -rf /tmp/hydra-poc-tools /tmp/hydra-poc-docker /tmp/hydra-poc-rootless /tmp/hydra-poc-run /tmp/hydra-poc-images /tmp/hydra-poc-secrets /tmp/hydra-poc-evidence
rm_rc=0

--- verify tmp cleanup ---
ls: cannot access '/tmp/hydra-poc*': No such file or directory
no_tmp_hydra_poc_i18n_entries
find /tmp -maxdepth 2 -iname "*hydra*poc*" -> (empty)

--- verify mounts ---
no_hydra_poc_mounts

--- verify processes (rootlesskit/dockerd/containerd) ---
no_rootlesskit_dockerd_containerd_processes
POC09_CLEANUP_END=2026-12-23T03:24:20Z
```

### 2.3 被销毁的临时对象清单

- **容器：** `poc-hydra-as-20261223`、`poc-hydra-pg-20261223`。
- **数据卷：** `poc-hydra-pgdata-20261223`（含临时 PostgreSQL 测试数据库及 Hydra 表/临时 JWK 记录）。
- **镜像：** `oryd/hydra:v2.3.0`、`postgres:16.9-alpine`、`python:3.12-slim`（及 `rmi` 输出中的关联层）。
- **临时网络：** 无自定义 Docker 网络；`unshare -n` 隔离网络命名空间随 rootlesskit/dockerd 进程销毁。
- **临时文件与密钥材料：** `/tmp/hydra-poc-tools`（静态 Docker/rootlesskit 二进制、`newuidmap`/`newgidmap` 辅助程序及源码、备份的原 subuid/subgid）、`/tmp/hydra-poc-images`（镜像 tar）、`/tmp/hydra-poc-docker`（Docker data/exec/socket/log）、`/tmp/hydra-poc-rootless`、`/tmp/hydra-poc-run`、`/tmp/hydra-poc-secrets`（合成系统 secret、PostgreSQL 密码、客户端 secret、临时私钥 JWK、JWT 响应）、`/tmp/hydra-poc-evidence`（脱敏证据输出）。
- **系统配置恢复：** `/etc/subuid`、`/etc/subgid` 恢复为 `user:100000:65536`，SHA-256 与原备份一致（`0c5a56b12c4a3cf2597348d4cb9e57d9d4c25eeeb44b5acc593eb144e3aa647c`）。
- **未变更项：** 未安装持久化系统包（静态二进制仅在 `/tmp`）；未修改 DNS/Nginx/TLS/防火墙/路由；未访问生产/G0；未执行任何 Git `commit`/`push`/PR；未修改正式登记文件或 `Reviewer: PENDING`。

## 3. 清理核验清单

| 检查项 | 期望 | 清理后核验结果 |
|---|---|---|
| POC 容器已删除 | 无 `poc-hydra-*` 容器 | PASS：`docker ps -a` 无输出（删除后、停止 dockerd 前） |
| POC 数据卷已删除 | 无 `poc-hydra-pgdata-20261223` | PASS：`docker volume ls` 无输出 |
| POC 镜像已删除 | 无 hydra/postgres/python 镜像 | PASS：`docker images` 无输出；`rmi` 返回 0 |
| 自定义 Docker 网络 | 无自定义网络或 bridge | PASS：仅内置 `host`/`none`；`--bridge=none` |
| 临时 Docker/rootlesskit 进程 | 无残留进程 | PASS：`ps` 检查无 `rootlesskit`/`dockerd`/`containerd` 相关 PoC 进程 |
| `/tmp/hydra-poc-*` 清理 | 全部不存在 | PASS：`ls` 报错 No such file；`find` 无结果 |
| 临时挂载清理 | 无 `hydra-poc` 挂载 | PASS：`mount` 检查无匹配 |
| 系统 subuid/subgid 恢复 | 与原始备份哈希一致 | PASS：均为 `0c5a56b12c4a3cf2597348d4cb9e57d9d4c25eeeb44b5acc593eb144e3aa647c` |
| 密钥/凭据/Token 清除 | 无 `.env`、私钥 JWK、client secret、JWT 残留 | PASS：由临时目录整体删除，未写入报告/校验和 |
| 生产/G0/正式登记/Git 边界 | 无变更 | PASS：未执行相关操作 |

## 4. 核验与签收

- **执行人确认：** 已在 2026-12-23T03:24:20Z 前完成上述 POC-09 清理。
- **Reviewer 复核：** 销毁记录提供的容器/卷/镜像删除、进程停止、`/tmp/hydra-poc-*` 清理、挂载清理及 `/etc/subuid`/`/etc/subgid` 恢复证据完整，执行记录基本通过；第三轮复核确认销毁签收责任分离及 `PENDING_OWNER_VERIFICATION` 状态通过（`REVIEWER_CONTENT_REVIEW: PASS`，`REVIEWER_HASH_VERIFICATION: PENDING`）；但 Reviewer 明确不代 Owner 签收。
- **独立核验：** `wuxiaoxian` 为授权工单指定的 POC-09 销毁核验人，需复核本记录第 2～3 节命令输出后填写核验结论；当前记录**未**代签，状态保持 `PENDING_OWNER_VERIFICATION`。执行 Agent 已完成清理，不等于 POC-09 已完成 Owner 核验。
- **核验结论（待 Owner 填写）：**
  - [ ] 已复核全部清理命令输出，确认无残留容器/镜像/卷/进程/临时文件/密钥材料；
  - [ ] 已确认 `/etc/subuid`、`/etc/subgid` 恢复；
  - [ ] 已确认未发生生产/G0/正式登记/Git 变更。
- **核验备注（待 Owner 填写）：** `________________`
- **核验日期（待 Owner 填写）：** `________________`