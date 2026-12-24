# WP-05 evidence.read 契约与数据映射设计交付包

> 工单：`WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING` v1
> 状态：`PROPOSED_NOT_APPROVED`
> 工作类型：技术调查、接口契约设计、数据映射设计
> 应用基线：`96ec641547880910ec3989c3f797d666291e0067`
> WP-03 基线：`27e7227ac61a5beb0c6adf73d9284690f4235766`

## 1. 交付文件

| 文件 | 内容 | 对应验收 |
|---|---|---|
| `WP05_EVIDENCE_DATA_MODEL_INVENTORY.md` | 现有 evidence 模型、表、字段、关联、约束和代码位置 | A01、A08 |
| `WP05_EVIDENCE_STORAGE_BOUNDARY.md` | 证据内容存储方式、引用机制、访问边界和未知事项 | A02、A08 |
| `WP05_EVIDENCE_READ_CONTRACT_DRAFT.md` | 入口 A/B、请求参数、响应字段、权限、错误处理和异常场景 | A04、A05、A06、A07 |
| `WP05_EVIDENCE_DATA_MAPPING.md` | 现有数据字段到 API 字段的逐项映射、来源与可信度 | A03、A08 |
| `WP05_OPEN_ISSUES_AND_NEXT_STAGE.md` | 未决事项、风险、依赖条件及后续阶段建议 | A01–A10 汇总 |
| `WP05_SHA256SUMS.txt` | 本交付包文件的 SHA-256 清单 | A10 |
| `WP05_BASELINE_GIT_EVIDENCE.txt` | 固定基线与只读 worktree 状态记录 | A09、A10 |
| `README_WP05_DELIVERY.md` | 本交付说明 | A10 |

## 2. 核心结论（供快速审阅）

1. 当前仓库没有可供 API 查询的 evidence 实体或 evidence 表；`product_read` schema 只有三张产品读取表，`pending_product_records.evidence_ref` 是无生产读写的 nullable jsonb 占位，只被合成测试夹具使用。
2. `domain.Evidence` 是模型级 PDF 指针证据（含 `raw_text`/`bbox`/`screenshot_reference`），但生产代码未实例化、未持久化；逻辑边界 evidence、`IdentityEvidence`、`Parameter.evidence_ids`、分类 evidence 属于不同体系，不能混用。
3. 当前无法从现有数据直接映射出 `evidence_id`、`evidence_type`、`source`、`evidence_status`、`created_at`、`content_reference` 的权威值；`document_id`、`document_version`、`product_uid` 只能有条件映射，冲突必须 fail closed。
4. 没有证据级租户字段/租户声明解析；没有证据生命周期状态；没有安全受控内容引用；没有逐证据内容完整性机制。
5. 因而 evidence.read Level A 仍为 `NOT_READY_FOR_IMPLEMENTATION`；本工单只提交设计候选，不授权 WP-06/WP-07/WP-08。另需 Owner 先明确 D-C §3D / D-5“首期无 `/evidence` API”的既有决定与本设计的关系。

## 3. 范围声明

本交付包未修改应用业务代码或现有接口行为；未执行 DDL/迁移/数据库写入；未连接数据库或对象存储；未读取、下载、复制或展示真实证据文件正文；未使用真实用户数据、真实业务证据或生产凭据；未部署 Keycloak/Realm/Client/签名密钥；未创建、分发或使用 API 凭据；未接入 staging 或生产；未改变冻结的 `product.read` 契约。所有设计结论均为 `PROPOSED_NOT_APPROVED`。

## 4. 校验方法

在交付包目录执行（LF 文本；清单不含自身）：

```powershell
Get-Content WP05_SHA256SUMS.txt | ForEach-Object {
  $hash, $name = $_ -split '\s+', 2
  $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $name).Hash.ToLower()
  if ($actual -ne $hash) { Write-Output "MISMATCH $name"; exit 1 }
}
Write-Output "SHA256 OK"
```

或在有 `sha256sum` 的环境执行：

```bash
sha256sum -c WP05_SHA256SUMS.txt
```

## 5. Reviewer 复核入口

- 重点核对：交付文件及 `WP05_SHA256SUMS.txt` 完整性；关键结论是否有固定提交中的源码/schema 依据；API 字段映射是否无无依据推导；`product.read` 与 `evidence.read` 是否严格隔离；Level A 与 Level B 是否分离；是否出现超出授权的操作；未决事项是否如实披露。
- 复核结果可为 `PASS`、`PASS_WITH_DISCLOSURE` 或 `CHANGES_REQUIRED`。
- 固定 Git commit 与应用基线记录见 `WP05_BASELINE_GIT_EVIDENCE.txt` 及交付回执。