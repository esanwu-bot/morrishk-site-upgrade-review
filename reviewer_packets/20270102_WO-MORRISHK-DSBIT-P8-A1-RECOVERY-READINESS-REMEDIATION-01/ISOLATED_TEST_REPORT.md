# ISOLATED TEST REPORT — A1 Recovery Readiness Remediation

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01`
- 测试性质：隔离合成环境测试；不触碰真实 F:/E:/H:、真实 H2、真实 Secret、真实 ACL 或真实 Keycloak 服务
- 测试结果：**30/30 PASS**
- 原始证据：`evidence/isolated_test_results.json`、`evidence/isolated_test_raw.log`
- 测试脚本与夹具：`tests/run_isolated_tests.py`、`tests/fakejava.cs`、`tests/fakejava-stubborn.cs`、`tests/mock_keycloak.py`

## 1. 测试环境

- 工作目录：`E:\workspace\.scratch\wo-morrishk-dsbit-p8-a1-recovery-readiness-remediation-01\sandbox`
- Shell：Windows PowerShell 5.1（`powershell.exe`）
- 合成实例根：`sandbox\F`，包含合成 `app\keycloak-26.8.4`、`data\keycloak\dsbit_auth.mv.db`、`run\bootstrap.done`、`secrets\local-secrets.env`、`logs`。
- 合成 Secret 内容仅用于测试文件复制/哈希，不含真实凭据；合成 H2 为随机占位字节，非真实数据库。
- 合成进程：`fakejava.exe`（响应 Ctrl+Break 并写 graceful 标记）、`fakejava-stubborn.exe`（忽略 Ctrl+Break）。
- Mock HTTP：`mock_keycloak.py` 提供 master Discovery、基线 Discovery、JWKS（2 把 RSA）与健康端点；测试端口 18082–18086，不占用真实 8081。
- 测试覆盖的 `-TestSkipSecretAclCheck`、`-TestSkipDestinationAclCheck`、`-TestSkipDeliveryGitCheck` 仅用于合成环境；另有不加跳过开关的 ACL fail-closed 测试。
- 未读取真实 H2/Secret，未调用真实 Keycloak Admin REST，未进行真实环境 HTTP/端口/进程检查。

## 2. 测试结果汇总

| 组别 | 测试项 | 结果 |
|---|---|---|
| 启动前检查 | T1 缺 H2 阻断；T2 端口占用阻断；T3 合法合成根通过；T3b 拒绝 `-local` 基线；T3c Secret 宽泛 ACL fail-closed | 5/5 PASS |
| 停止脚本 | T4 通过当前 PowerShell 主机优雅关闭；T5 默认不强杀（退出 2）；T5b 显式 `-AllowForceFallback` 强制成功 | 3/3 PASS |
| 基线与启动 | T6 mock valid 启动/合法 Discovery 精确 issuer + JWKS 2 RSA；T6b mock local 启动/`-local` issuer 被拒绝；T7 mock 启动/状态/优雅停止/端口释放 | 8/8 PASS |
| 冷备份 | T8 完整合成冷备份 + manifest H2 哈希 + 生成 SHA256SUMS 全匹配 + Secret 独立复制 + Secret 不进入普通清单；T8b 拒绝覆盖；T8c 目标宽泛 ACL fail-closed；T9 优雅停止失败中止；T11 H2 独占锁中止；T12 交付包篡改中止 | 10/10 PASS |
| 恢复 | T10 恢复后 H2 哈希匹配；T10 pre-restore 保留篡改现场；T10b 篡改备份在修改前中止；T10c Secret 缺失在修改前中止 | 4/4 PASS |

总计 30 项，全部通过；详细逐项结果见 `evidence/isolated_test_results.json`。

## 3. 关键回归点

1. **优雅关闭不依赖 `pwsh.exe`**：在当前仅有 PowerShell 5.1 的主机路径下成功发送定向 `CTRL_BREAK_EVENT`，合成进程写出 graceful 标记并退出；调用方未被误伤。
2. **默认不强杀**：忽略 Ctrl+Break 的合成进程在默认停止后仍存活，脚本退出码 2；只有显式 `-AllowForceFallback` 才强制终止。
3. **启动前 fail-closed**：缺 H2、端口占用、`-local` 基线、宽泛 Secret ACL 均在启动前阻断。
4. **启动后基线校验**：mock 实例监听 PID 归属校验通过；Discovery issuer 严格等于 `http://127.0.0.1:18082/realms/dsbit-business-api`；JWKS 2 把 RSA；`-local` issuer 被拒绝。
5. **冷备份完整性**：合成备份包含 app/data/delivery_package/bootstrap/metadata 共 12 个文件；`backup_after_last_h2_write=true`、`stop_graceful=true`；生成的 SHA256SUMS 全匹配；Secret 复制到独立目录且不进入普通 manifest/SHA256SUMS。
6. **备份防覆盖与并发保护**：同 Label 拒绝覆盖；H2 被独占锁时中止；交付包被篡改时中止；优雅停止失败时中止且不生成批次。
7. **恢复保护**：恢复前校验备份全部哈希；现有 data 移入 `data\keycloak.pre-restore-*`；篡改备份/缺失 Secret 在修改数据前中止。

## 4. 测试过程中发现并修正的问题（披露）

1. 初始优雅关闭尝试向控制台广播 Ctrl+C，测试中会误伤调用方 Shell；已改为启动时创建独立进程组 + 定向 `CTRL_BREAK_EVENT`，并重新回归通过。
2. PowerShell 5.1 对 `List[object]` 直接使用 `@($list)` 触发 `Argument types do not match`；已改用 `.ToArray()`，回归通过。
3. 首次 mock 启动测试使用 `Start-Process` 直接启动，无法保证独立进程组；已引入 `launch-keycloak.ps1` 包装器与 `CreateProcess` 新建进程组，回归通过。

## 5. 测试限制（必须保留的披露）

- 未使用真实 Keycloak 26.8.4、真实 Java 服务、真实 H2、真实 Secret 或真实 ACL；因此真实环境下的启动、停止、备份、恢复能力均为 `NOT_VERIFIED`。
- 合成 Secret 目录继承工作目录宽泛 ACL，因此功能测试使用 `-TestSkipSecretAclCheck`/`-TestSkipDestinationAclCheck`；同时通过 T3c/T8c 验证不跳过时 fail-closed。
- 交付包测试为合成小包且跳过 `.git` HEAD 检查；真实交付包需 `-ExpectedDeliveryHead` 默认校验 `abae2188601660bea2aa4eb02db6931755f76ee1`。
- 本测试不构成 A1 实际恢复、真实冷备份或 P9 授权；A1 仍为 `BLOCKED / NOT_GRANTED`，P9 为 `NOT_GRANTED`。
