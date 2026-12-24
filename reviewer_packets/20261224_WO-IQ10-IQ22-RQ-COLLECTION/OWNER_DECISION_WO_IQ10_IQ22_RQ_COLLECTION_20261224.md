# Owner 决定 — WO-IQ10-IQ22-RQ-COLLECTION

- **决定日期：** 2026-12-24（Asia/Shanghai）
- **签署人：** Owner（wuxiaoxian）
- **决定：** `OWNER_ACCEPTED`
- **批准对象：** 工单 `WO-IQ10-IQ22-RQ-COLLECTION`，基于审核仓库分支 `review/20261224-wo-iq10-iq22-rq-collection` 的提交 `e6fa7b9`（完整提交 `e6fa7b9bcda49d660731c4d8ee4b355bd21a451f`）

## 1. 批准范围

- 收集 IQ-10、IQ-22 所需的运维与安全书面确认；
- 由实际责任方填写、签署确认表，并附原始书面证据；
- 执行侧依据收到的原始证据更新依赖证据与责任矩阵；
- 整理未解决事项，提交独立 Reviewer 核验。

## 2. 约束条件

- 不得代替运维、安全责任方填写、签署或推定确认；
- 14 项确认在取得有效证据前继续保持 `PENDING_CONFIRMATION`；
- IQ-10、IQ-22 在完成证据核验及后续 Owner 决定前继续保持 `OPEN`；
- Q10c 技术建议值的 Owner 决定不因本工单批准而自动转为 `EFFECTIVE`；
- 本决定不授权 WP-02 真实认证实现，不授权 Keycloak、数据库、凭据、JWT 签名密钥、DNS、TLS、Nginx 或网络配置操作；
- `product.read` 继续保持 `NOT_READY`。

## 3. 验收条件

确认材料及原始证据已收集，责任矩阵与未解决事项清单已更新，并经独立 Reviewer 复核。Reviewer 结果提交后，由 Owner 决定工单是否完成。

## 4. 当前状态记录

```text
WORK_ORDER = OWNER_ACCEPTED
APPROVED_BASELINE = e6fa7b9bcda49d660731c4d8ee4b355bd21a451f
ORIGINAL_EVIDENCE_RECEIVED = 0
CONFIRMED_ITEMS = 0 / 14
IQ-10 = OPEN
IQ-22 = OPEN
Q10c = OWNER_DECIDED (not EFFECTIVE；仍待 IQ-10/IQ-22 书面确认)
WP-02 = NOT_AUTHORIZED / BLOCKED
product.read = NOT_READY
```

> 本决定记录仅确认 Owner 接受工单并授权按上述范围开展书面确认收集；被批准的 `e6fa7b9` 基线材料保持原字节不变。在收到实际责任方签署的确认表及原始证据前，不更新任何确认项为 `CONFIRMED`，不将 IQ-10/IQ-22 关闭，不将 Q10c 标记为 `EFFECTIVE`。