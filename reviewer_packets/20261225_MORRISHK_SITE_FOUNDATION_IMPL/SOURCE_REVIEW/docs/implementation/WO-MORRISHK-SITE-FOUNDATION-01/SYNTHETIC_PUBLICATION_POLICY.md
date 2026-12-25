# Synthetic Publication Policy（synthetic-20261225-v1）

> 状态：本地 Mock-first 开发验收策略，已随 `WO-MORRISHK-SITE-FOUNDATION-01` 实施落地。
> 版本常量：`SyntheticPublicationPolicy::VERSION = 'synthetic-20261225-v1'`
> 适用分支：`feat/20261225-morrishk-site-foundation-01`（基线 `ca9a5615fe24c5882eae6e8286b0073e8afe4524`）

## 1. 目的与边界

本策略只回答一件事：**显式标记为 synthetic 的合成产品数据，在满足哪些技术条件后可以出现在公开 API / 页面 / sitemap / JSON-LD / 公开缓存中。**

明确边界：

- 只作用于 `synthetic === true` 的输入（`ProductView.synthetic` 与 `MorrishkDisplayData.synthetic` 必须同时为 `true`）。
- 不实现真实产品发布策略、Ds Bit `ACTIVE` 生命周期映射或真实产品公开权限；真实生产发布保持 `DISABLED`。
- `MorrishkDisplayData.status = active` 只是本站合成展示字段，**不是** Ds Bit 的 `ACTIVE`；`inquiry_only` 为纯询价合成展示字段；`draft` 永不公开。
- 本策略被 Owner 接受后仅用于 Mock-first 开发验收，不能外推为真实 Ds Bit 发布批准。

## 2. 两层校验

### 2.1 身份技术准入：`IdentityAdmissibilityPolicy`

输入为 `DsBitIdentitySnapshot`（来自 v4 结构校验后的 `uid/pbk1/brand/mpn/identity_status/document_id/document_version/normalizer_version`）：

1. `brand_status ∈ {CONFIRMED, PENDING_BRAND}`，`mpn_status ∈ {CONFIRMED, PENDING}`，两个维度独立保存，不合并为单一枚举。
2. 非法组合（`hasLegalCombination = false`）：
   - 两维均 `CONFIRMED` 时，`uid` 与 `pbk1` 必须均为非空字符串；
   - 任一维度非 `CONFIRMED` 时，`uid` 与 `pbk1` 必须同时为 `null`。
   - 违反时 `ProductMapper` 在生成 `ProductView` 之前抛 `IdentityRejectedException`（对应 SYN-011），不进入仓储/缓存/公开输出。
3. 公开所需技术前置条件（`isTechnicallyAdmissible`）：合法组合且两维均 `CONFIRMED`。
4. 身份 MPN / 展示 MPN 一致性（F-01）：`ProductMapper::map` 用 `ProductLocator::normalizeMpn`（`strtoupper(trim())`）比较 `identity.mpnText` 与 `display.mpn`，任一为空或不相等即抛 `ProviderProtocolException`（拒绝形成公开视图，仓储记为 `protocol` 拒绝类别并跳过）；规范化后相等（如大小写/首尾空白差异）允许映射。

`DsBitIdentitySnapshot::fromV4Array` 还负责结构校验：缺少任一必需字段、字段类型错误、未知枚举、或夹带 `lifecycle_status` / `lifecycle` 字段时抛 `ProviderProtocolException`，不产生部分数据。

### 2.2 合成发布闸门：`SyntheticPublicationPolicy`

`isPublishable(ProductView $view)` 同时满足以下条件才返回 `true`：

1. `view.synthetic === true` 且 `view.display.synthetic === true`；
2. `IdentityAdmissibilityPolicy::isTechnicallyAdmissible(view.identity) === true`；
3. `view.display.status ∈ {active, inquiry_only}`（`draft` 及未知值拒绝）；
4. `view.display.mpn !== ''` 且 `view.display.slug !== ''`。

### 2.3 多文档歧义：`ProductLocator`

同一 MPN 解析到多个候选文档（SYN-012，两个 `document_id` 均单独满足身份条件）时，未裁定前整体 fail-closed：`ProductLocator` 不随机选取，`ProjectionBackedProductRepository` 在构建公开视图集合时剔除歧义 MPN，列表/搜索/详情/首页/sitemap 均不可见。

歧义检测只作用于已通过映射与发布策略的 `ProductView`：身份 MPN 与展示 MPN 不一致的记录在 `ProductMapper::map` 阶段即被拒绝，不进入分组，既不能借展示 MPN 公开，也不会使合法记录被误判为歧义；`ProductLocator` 计数与唯一解析均按归一化后的 `identity.mpnText` 匹配 `document_id`。

## 3. 强制执行位置

策略在 Repository / Service 边界执行，而不是只在 UI 隐藏：

| 层 | 执行点 | 行为 |
|---|---|---|
| 映射 | `ProductMapper::map` | 调 `IdentityAdmissibilityPolicy::assertLegal`，非法身份组合直接拒绝；校验身份 MPN 与展示 MPN 归一化后一致，不一致抛 `ProviderProtocolException` |
| 仓储 | `ProjectionBackedProductRepository`（`publicViews` / `findPublicByMpn` / `searchPublic` / 首页分区） | 所有读取先经 `SyntheticPublicationPolicy` 过滤；身份/协议拒绝与歧义 MPN 整体剔除 |
| 用例 | `ProductViewService`（`home` / `search` / `detail`） | 仅输出仓储已过滤的公开结果；Provider 故障抛错，不降级为空结果或 Mock 回退；统一经 `refreshSingleFlight` 合并并发刷新（持有式 OS `flock` 句柄锁覆盖整个刷新与写缓存生命周期，不因参考租约到期被接管，超预算结果丢弃且不写缓存，等待者不调用仓储、超时 fail-closed） |
| HTTP | `controllers/api/v1/*` | 未批准/不存在/歧义统一 404 `40401 "Not found"`，不泄露具体原因；询盘按契约返回 201/200/409 `40901` |
| 前端 | 页面 / sitemap / JSON-LD | 仅消费公开 API 结果；未批准详情 `notFound()` 返回真实 HTTP 404；sitemap 只枚举公开搜索结果 |
| 缓存 | `ProductViewService` + `ProductCache` | 只缓存成功公开结果；异常、未公开、未批准记录不写缓存；TTL 到期物理删除，无 stale-if-error；刷新锁按本实例持有的 owner token 句柄释放，写缓存在释放锁之前完成 |

## 4. 公开数据源元数据

所有成功响应携带 `data_source`：

```json
{
  "provider": "mock",
  "synthetic": true,
  "fetched_at": "2026-12-25T00:00:00Z",
  "mapping_version": "v4-mapper-1.0",
  "publication_policy_version": "synthetic-20261225-v1",
  "cache_status": "miss | hit | bypass"
}
```

- `fetched_at` 为固定合成时间，不是上游 `updated_at`；页面 `updated_at` 也只记录该 Morrishk 本地时间。
- 页面通过 `SyntheticDataNotice` 展示 `SYNTHETIC DATA / NOT LIVE DSBIT` 徽标与说明，并显示 `mapping_version · cache_status`。
- `document_id` 仅内部关联使用，不出现在任何公开输出、页面、JSON-LD、sitemap 或日志中。

## 5. 与真实发布的隔离

- `PRODUCT_DATA_PROVIDER=dsbit` 或 `DSBIT_PRODUCT_READ_ENABLED=true` 时，`ProductViewService::assertProviderUsable()` 在读取任何缓存之前抛 `ProviderConfigException`，HTTP 返回 503 `50301`，绝不回退 Mock 或 Mock 缓存。
- 生产代码仅存在 `DsBitProductProvider` 接口与零 I/O 的 `DisabledDsBitProductProvider`；不存在 `DsBitProductApiClient`、`TokenProvider`、`ClientCredentialsTokenProvider` 或真实 HTTP/Token 实现。
- 本策略版本不建立真实产品发布规则、生命周期映射或真实产品公开权限。

## 6. 合成询盘（SYN-013）边界

- `POST /api/v1/inquiries` 仅使用 `MockInquiryService` + 内存/本地缓存 `InquiryStore`（`CacheInquiryStore` 键 `inq_`+sha1），不读取产品 Provider，因此产品 Provider 超时或禁用时仍独立返回 synthetic 201/200/409。
- 同一 `Idempotency-Key` 24h 内重放返回首次结果（HTTP 200）；不同 key 同业务指纹（邮箱 + 型号集合）10 分钟内重复返回 409 `40901` + 已有 `lead_no`；超过窗口视为新提交。
- 并发保护：幂等键与指纹的读取、判定与占位写入在同一 `InquiryStore::withExclusiveLock` 临界区完成（`CacheInquiryStore` 以本机 `flock` 互斥锁跨进程串行化）；同 key 并发不同请求体不会双建，同指纹并发不同 key 也不会双建。\n- 不写真实商机、不发邮件、不连接数据库或第三方服务；缓存清理即重置窗口，非持久化、非事务存储；互斥为单机文件锁，跨机分布式并发去重不在本轮范围。
