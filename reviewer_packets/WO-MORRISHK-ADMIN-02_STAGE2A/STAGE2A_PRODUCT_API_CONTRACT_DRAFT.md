# Stage 2-A 产品 API 合同草案

- 工单：WO-MORRISHK-ADMIN-02
- 状态：`PROPOSED_NOT_FROZEN`（Stage 2-A 草案；未写实现代码，不是已冻结合同）
- 适用：独立管理 API（Yii2 + Session/HttpOnly Cookie + CSRF）
- 基线：Stage 1 独立管理后台与 Stage 1 安全修正（F-01～F-04）

## 1. 公共约定

### 1.1 基路径与响应信封

沿用 Stage 1 管理 API 信封：

```json
{
  "code": 0,
  "message": "OK",
  "data": {},
  "request_id": "..."
}
```

- 成功：`code = 0`，HTTP 200（创建资源 201）。
- 失败：`code` 为非 0 业务错误码，`data` 为 `null`，`message` 为可安全展示的中文摘要；不返回 SQL、堆栈、文件路径、数据库连接信息和内部配置。
- JSON 请求头：`Content-Type: application/json`；服务端严格解析 JSON，拒绝非法 JSON（400/40001）。
- 时间：响应只返回 UTC ISO-8601 或显式 `Asia/Shanghai` 字符串；本阶段产品表无时间字段，暂不引入 `created_at`/`updated_at` 假字段。

### 1.2 认证、会话与 CSRF

1. 所有产品接口都要求有效管理 Session + `admin.login` 权限；未登录或会话过期返回 401/40101。
2. 所有写接口（`POST`/`PATCH`）必须携带有效 CSRF Token（Stage 1 `X-CSRF-Token` 头）；缺失/错误返回 403/40302。
3. CSRF 失败不得修改任何业务数据。
4. 前端菜单隐藏或禁用仅用于体验，后端逐接口执行权限检查；默认拒绝未授权请求。
5. 不在日志、审计、响应中记录密码、Session ID、CSRF Token、数据库凭据。

### 1.3 权限模型

| 权限 | 覆盖接口 | 说明 |
| --- | --- | --- |
| `admin.login` | 所有接口（基础登录权限） | Stage 1 已有 |
| `product.read` | `GET /api/admin/products`、`GET /api/admin/products/{id}` | 列表、搜索、分页、详情 |
| `product.create` | `POST /api/admin/products` | 新增 |
| `product.update` | `PATCH /api/admin/products/{id}` | 编辑允许字段 |

- 权限到管理员白名单的映射沿用 Stage 1 环境变量配置，默认拒绝。
- 管理员 `Status` 必须严格存在且等于 1（F-04 修正）；否则拒绝。
- 不提供产品删除权限/接口（工单明确禁止）。

### 1.4 错误码表（草案）

| HTTP | `code` | 含义 | 适用 |
| ---: | ---: | --- | --- |
| 400 | 40001 | 请求参数格式错误/非法 JSON/未知查询参数 | 所有接口 |
| 401 | 40101 | 未登录或 Session 过期 | 所有接口 |
| 403 | 40301 | 缺少接口所需权限 | 所有接口 |
| 403 | 40302 | CSRF 缺失或无效 | 写接口 |
| 404 | 40401 | 产品不存在 | 详情/编辑 |
| 409 | 40901 | 唯一冲突（`PartNumber`/`Md5`/`PartUrl`） | 新增 |
| 409 | 40903 | 并发修订冲突（`revision` 不匹配） | 编辑 |
| 409 | 40902 | 隔离数据库/引擎/一致性保护检查失败 | 写接口 |
| 422 | 42201 | 字段校验失败或提交禁止字段/不可变字段 | 新增/编辑 |
| 500 | 50000 | 未预期服务端错误（脱敏） | 所有接口 |

错误响应示例（字段校验失败，仅示意；实现时可用 `errors` 扩展或 `message` 摘要，需冻结前确认）：

```json
{
  "code": 42201,
  "message": "PartNumber 已存在或字段校验失败",
  "data": null,
  "request_id": "..."
}
```

> Stage 1 `AdminApiException` 当前仅支持 `code/message`，`data` 固定为 `null`。如 Stage 2-B/C 需要逐字段错误列表，应在不破坏 Stage 1 信封的前提下扩展 `AdminApiException` 并补测试；冻结前确认。

## 2. 接口定义

### 2.1 产品列表与搜索

`GET /api/admin/products`

- 权限：`product.read`
- 认证：管理 Session
- 查询参数白名单（其他参数一律返回 400/40001）：

| 参数 | 类型 | 规则 |
| --- | --- | --- |
| `page` | int | 可选，默认 1，最小 1 |
| `pageSize` | int | 可选，默认 20，范围 1..100 |
| `id` | int | 可选，正整数，精确匹配主键 |
| `partNumber` | string | 可选，1..50，按前缀匹配（SQL LIKE 转义 `%`/`_`/`\\`） |
| `partUrl` | string | 可选，1..50，按前缀匹配（转义 LIKE 元字符） |
| `bigCat` | int | 可选，小整数范围，精确匹配 |
| `smallCat` | int | 可选，小整数范围，精确匹配 |
| `mid` | int | 可选，正整数，精确匹配 |

- 组合条件为 AND。
- 排序固定 `ORDER BY id ASC`（禁止客户端传排序字段/方向，避免注入与非索引排序）。
- 分页强制：`page * pageSize <= 100000`（最大偏移上限，草案；超限返回 400/40001）。
- 不提供 `Description` 全表模糊搜索。
- 禁止无参返回全量数据；禁止不执行 `COUNT(*)` 或无界 `SELECT`。
- 响应 200：

```json
{
  "code": 0,
  "message": "OK",
  "data": {
    "items": [
      {
        "id": 10001,
        "partNumber": "SYN-0001",
        "partUrl": "syn-0001",
        "bigCat": 1,
        "smallCat": 5,
        "mid": 1,
        "description": "合成测试产品",
        "quantity": 10,
        "inStock": 0,
        "unitPrice": "12.50000",
        "isPut": 0,
        "lifecycle": 1,
        "rohs": 1,
        "imgId": 0,
        "pdfId": 0,
        "hasImage": false,
        "hasPdf": false
      }
    ],
    "pagination": {
      "page": 1,
      "pageSize": 20,
      "total": 1,
      "totalPages": 1
    }
  },
  "request_id": "..."
}
```

- 列表不返回 `DataAttr`/`PriceNew`、不返回 `Image`/`Pdf` 原始路径；`hasImage`/`hasPdf` 由服务端判断 `Image`/`Pdf` 非空且非空字符串（或按 `ImgId`/`PdfId` 规则，冻结前在实现测试中固定）。
- 空结果返回 200 + `items: []`，不使用 Mock 数据。

### 2.2 产品详情

`GET /api/admin/products/{id}`

- 权限：`product.read`
- 路径参数：`id` 正整数；非法返回 400/40001。
- 响应 200：

```json
{
  "code": 0,
  "message": "OK",
  "data": {
    "product": {
      "id": 10001,
      "partNumber": "SYN-0001",
      "partUrl": "syn-0001",
      "bigCat": 1,
      "smallCat": 5,
      "mid": 1,
      "description": "合成测试产品",
      "quantity": 10,
      "inStock": 0,
      "unitPrice": "12.50000",
      "imgId": 0,
      "pdfId": 0,
      "dataAttr": null,
      "priceNew": null,
      "md5": "...32位...",
      "hasImage": false,
      "hasPdf": false,
      "isPut": 0,
      "lifecycle": 1,
      "rohs": 1,
      "media": {
        "image": { "imgId": 0, "hasImage": false, "readOnly": true },
        "pdf": { "pdfId": 0, "hasPdf": false, "readOnly": true }
      },
      "revision": "sha256-...",
      "permissions": {
        "canUpdate": false
      }
    }
  },
  "request_id": "..."
}
```

- 不返回 `Image`/`Pdf` 原始字符串或服务器路径；`media` 只返回资源编号与布尔标记。
- `revision` 为服务端基于产品当前关键字段计算的不透明修订串（用于编辑并发控制），算法见一致性设计；客户端不得解析或伪造。
- `permissions.canUpdate` 由服务端当前管理员权限计算，仅用于前端展示，不能替代服务端校验。
- 不存在返回 404/40401。

### 2.3 新增产品

`POST /api/admin/products`

- 权限：`product.create`
- CSRF：必须
- 请求体白名单（允许 6 个字段，**所有字段必填**）：

```json
{
  "PartNumber": "SYN-NEW-001",
  "SmallCat": 5,
  "Mid": 1,
  "Description": "合成测试新增产品",
  "Quantity": 10,
  "UnitPrice": "12.50000"
}
```

- 服务端派生/默认值（不得由客户端提交）：

| 字段 | 值 |
| --- | --- |
| `PartUrl` | `Str::getLinks(PartNumber)`，并检查重复 |
| `Md5` | `md5(PartNumber)` |
| `BigCat` | 按 `SmallCat` 查分类表 `Pid` |
| `InStock` | 暂定 `0`（待 Owner 确认 S2A-D01） |
| `IsPut` | 暂定 `0`（待 Owner 确认 S2A-D01） |
| `ImgId` / `PdfId` | `0` / `0` |
| `Image` / `Pdf` | `NULL` |
| `DataAttr` / `PriceNew` | `NULL` |
| `Lifecycle` / `RoHS` | `1` / `1` |

- 若提交任何非白名单字段（如 `PartUrl`、`Md5`、`BigCat`、`InStock`、`Image`、`Pdf` 或未知字段）返回 422/42201，不能静默忽略。
- 成功返回 201 + 与详情结构一致的 `product`（含 `revision`）。
- 失败：
  - `PartNumber` / `Md5` 已存在，或转换后的 `PartUrl` 冲突：409/40901。
  - 字段规则失败：422/42201。
  - 分类不存在：422/42201。
  - 测试库/引擎保护检查失败：409/40902。
- 重复提交：第二次相同 `PartNumber` 返回 409/40901，不创建第二条记录；不新增幂等键字段。

### 2.4 编辑产品

`PATCH /api/admin/products/{id}`

- 权限：`product.update`
- CSRF：必须
- 请求体白名单：

```json
{
  "SmallCat": 5,
  "Mid": 1,
  "Description": "更新后的描述",
  "Quantity": 12,
  "UnitPrice": "13.00000",
  "revision": "sha256-..."
}
```

- 可编辑字段：`SmallCat`、`Mid`、`Description`、`Quantity`、`UnitPrice`；允许部分字段提交，但至少包含一个可编辑字段；`revision` 必填。
- `PartNumber` 不可变；请求体含 `PartNumber`、`PartUrl`、`BigCat`、`Md5`、`InStock`、`IsPut`、`ImgId`、`PdfId`、`Image`、`Pdf`、`DataAttr`、`PriceNew`、`Lifecycle`、`RoHS`、`id` 或未知字段：422/42201。
- 并发：服务端锁定行并重算当前 `revision`；与请求 `revision` 不一致返回 409/40903；前端提示刷新后重试。
- 成功返回 200 + 更新后的详情结构 `product`（含新 `revision`）。
- 不存在：404/40401。
- 修改 `SmallCat` 时重新查分类表并重算 `BigCat`，同时更新 `snsii_product_search` 的 `BigCat`/`SmallCat`/`Mid`/`PartNumber`，同一事务提交或回滚。
- 不提供 `DELETE /api/admin/products/{id}`，不提供图片/PDF 上传、替换、路径写入接口。

### 2.5 健康/诊断边界

- 不新增公开产品调试接口。
- 不在产品 API 中返回数据库 schema、连接信息、服务器绝对路径或内部 token。

## 3. 前端页面与 API 对应关系（Stage 2-B/C 规划，本阶段不编码）

| 页面 | 主要接口 | 状态要求 |
| --- | --- | --- |
| 产品列表 `/admin/products` | `GET /api/admin/products` | 加载中、空结果、错误、无权限、会话过期 |
| 产品详情 `/admin/products/:id` | `GET /api/admin/products/{id}` | 字段只读展示、`Image`/`Pdf` 只读占位、`DataAttr`/`PriceNew` 只读 |
| 新增产品 | `POST /api/admin/products` | 表单校验、服务端错误映射、成功后跳转详情 |
| 编辑产品 | `PATCH /api/admin/products/{id}` | 仅展示可编辑字段、`revision` 冲突提示、成功后刷新详情 |

- 菜单“产品管理（待授权）”仅在对应权限可用时启用；无 `product.read` 时隐藏或禁用并显示无权限。
- 前端不能直接访问数据库；不得在浏览器存储中保存 Session 之外的数据库凭据。

## 4. 合同变更与冻结条件

1. 本文件是 Stage 2-A 草案，状态 `PROPOSED_NOT_FROZEN`；进入 Stage 2-B/C 实施时需先由 Owner/Reviewer 确认字段集合、默认值、错误码和 `revision` 算法，并形成冻结版本。
2. Stage 2-C 写操作还必须满足 `STAGE2A_DATA_MODEL_AND_FIELD_RULES.md` 第 5.2 节 S2A-D01～D06 的确认条件；否则只推进 Stage 2-B 只读列表/详情。
3. 生产数据库连接/写入/迁移、生产管理员接入、产品删除、图片/PDF 写入、品牌/SEO/Datasheet 新字段、远程推送/合并仍不在本工单授权范围。