# Owner 决定记录：P1-2 Q2a Access Token TTL（2026-12-12 11:29）

| 字段 | 内容 |
|---|---|
| 决定人 | Owner |
| 决定时间 | 2026-12-12 11:29（对话记录） |
| 整理方 | Local Handler（AWS Quick），本文件只转录 Owner 原话，不另作裁定 |

## 一、决定内容
- **Q2a = 300 秒**。适用于 Access Token，不适用于 `client_secret`。
- 取舍：缩短 Token 泄露后的自然有效时间；代价是 Morrishk 取 Token 更频繁，对 Authorization Server 的可用性要求更高。

## 二、仍未决定
| 项目 | 状态 |
|---|---|
| Q2b refresh token | OPEN |
| Q2c 禁用或撤销后的失效时限 | OPEN / CONDITIONAL，要等 Q4 定下 JWT 或 opaque 后再定机制和时限 |

## 三、治理说明
- IQ-12 在 14_ 权威登记中的决策责任方是"Ds Bit 负责人 + 运维"。300s 是本轮选定的 TTL 方向，**写入 14_ 权威登记前，仍需按登记规则取得相应的书面记录**。
- 选定 TTL 不等于撤销机制已经确定（K1 约束仍有效）。
- 本决定不授权认证实现（Q8）、AS、凭证、存储或部署。
