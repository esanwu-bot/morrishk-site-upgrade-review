# WO-03 Contract Clarification R03 — F-03 / F-04

| 字段 | 内容 |
|---|---|
| 文件 | `WO03_CONTRACT_CLARIFICATION_R03.md` |
| 日期 | 2026-12-30 |
| 基线 | WO-03 最终合同候选 R02 提交 `c577478ac4a00edde30fbe6bb45e323029385a1f`；审核结论 `PASS_WITH_DISCLOSURE`，保留披露 F-03/F-04 |
| 性质 | 窄范围合同文本澄清；只修订 F-03、F-04 相关合同与验收条件，不重做 D-01～D-14，不冻结合同，不授权实施 |
| 状态 | API v1 合同冻结 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED`；数据库/OAuth/Keycloak/Scope/ACL/源码/部署/生产写入/业务源仓库 Push `NOT_GRANTED` |

## 1. F-03：`include_history` 调用方身份隔离

### 1.1 问题背景

R02 合同以已验证 JWT 的 Client 身份（如 `azp`）映射调用用途，只有 Admin BFF 用途 Client 可请求 `include_history=true`。方向正确，但正式冻结前必须补强身份隔离，避免共用 Client、请求参数或自报身份绕过历史视图限制。

### 1.2 最终澄清规则

1. **独立 Admin Client 身份**：Admin BFF 必须使用独立、可识别的服务端 OAuth Client 身份；前台 BFF 不得复用该 Admin Client 身份。
2. **只信签名验证后的 Token 身份 + 服务端 allowlist**：Business API 仅依据经过签名验证的 JWT Client 身份（如经验证的 `azp`/等价 claim）和服务端 allowlist 判定 `include_history=true` 权限。
3. **禁止信任不可信来源**：不得依据请求 query/body 参数、浏览器传入的角色、前端声明、自报的调用方名称或任何未经验证的 header 判定历史权限。
4. **共用 Client 身份的处理**：如果前台 BFF 与 Admin BFF 实际共用同一个 Client 身份，无法仅凭该身份区分前后台历史权限；**不得以“实际调用主体相同”或“不为了形式增加 Client”为由保留当前历史授权规则**。共用身份不满足历史视图授权前提，必须先重新设计授权边界并完成合同评审；在此之前按 fail-closed 处理，不授予历史视图。
5. **错误语义**：
   - 前台 BFF 使用自己的 Client 身份请求 `include_history=true`：403(b) `FORBIDDEN`，无 challenge（历史版本对其为对象级不可见）。
   - Token 有效但调用方不是 allowlist 登记的 Admin BFF Client：403(b) `FORBIDDEN`，无 challenge。
   - Token 缺少可验证 Client 身份 claim 或 Token 本身无效：401 `INVALID_TOKEN`。
   - 请求参数/浏览器角色/自报调用方名称伪造 Admin：忽略，不作为授权依据；不得提权。
6. **不扩大到配置授权**：具体 Client ID/allowlist、Scope 分配、环境配置属于 OAuth/Keycloak 变更，当前 `NOT_GRANTED`；本条不要求也不授权现在配置 Keycloak。

### 1.3 与 D-08 的关系

- D-08 关于“按环境和实际 BFF 调用用途隔离 OAuth Client”的方向保持。
- 针对 D-13 的“Admin BFF 可只读查看历史版本”，本澄清把独立 Admin Client 身份设为**历史视图的必要前提**；R02 中“若实际调用主体相同可再评估拆分”的一般性说明不能用于保留当前历史授权规则。若未来确需共用 Client，必须先重新设计历史视图授权边界，不能以共用身份继续使用本合同的 `include_history` 规则。

## 2. F-04：128-bit Crockford Base32 规范编码

### 2.1 规范编码规则

1. 随机值 `v` 为 128-bit 无符号整数，范围 `0 ≤ v ≤ 2^128 - 1`。
2. 将 `v` 编码为固定宽度 26 位 Crockford Base32：
   - 使用大写字符集 `0123456789ABCDEFGHJKMNPQRSTVWXYZ`（不含 `I`、`L`、`O`、`U`）；
   - 采用 MSB-first（最高有效位在前）编码，等价于 130-bit 左补 2 个零位后按 5 bit 分组；
   - 因为 26 × 5 = 130 bit，高 2 位固定为 0，所以首字符对应的 5-bit 值为 `0`～`7`，即首字符只能是 `0`～`7`。
3. 最终 `product_business_key` 为：
   - 固定小写前缀 `prd_`
   - 加上 26 位规范编码
   - 正则：`^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`
4. 只接受上述唯一规范编码：
   - 不接受小写；
   - 不接受 Crockford 别名或替代解释（如 `I`/`L` 当 `1`、`O` 当 `0`）；
   - 不接受省略前导零或少于 26 位；
   - 不接受首字符 `8`/`9` 或任何字母（其值 ≥ 8，表示超出 128-bit 范围）；
   - 不对输入做大小写或别名归一化。
5. 示例：
   - 合法格式示例：`prd_01J8M4K7X9N2P6Q3R5T8V0W1YZ`（仅格式示意，非真实已分配 Key）。
   - 边界向量：`v=0` → `prd_` + 26 个 `0`；`v=2^128-1` → `prd_7` + 25 个 `Z`。
6. 生成与校验职责不变：Ds Bit Admin 生成 128-bit 密码学安全随机值并规范编码；Morrishk 仅作为 opaque string 使用，不得自行生成或解析。

## 3. 影响范围与未变更项

- 主要更新最终合同候选 R03 的 §0、§1.1 D-02 行、§1.2 澄清列表、§4.3、§5.3、§6.3、API-02 路径校验、API-04 的 `include_history`/历史视图/无权访问语义，以及 §11/独立验收矩阵中的 F-03/F-04 测试；同时更新标题、参考和检查清单中的版本引用。
- 不修改 D-01～D-14 已裁定内容（D-02 的编码细节按 F-04 明确为规范编码规则，不改变 `prd_` + 26 位 Crockford Base32 的裁定）。
- 不修改 F-01/F-02、C-01/C-02、D-13/D-14 既有结论。
- 不修改已提交审核包 `c577478...` 或更早提交的字节；R03 在新独立审核提交中交付。
- 未连接或修改真实 DB/Keycloak/生产环境；未修改业务源仓库；未执行任何实施操作。