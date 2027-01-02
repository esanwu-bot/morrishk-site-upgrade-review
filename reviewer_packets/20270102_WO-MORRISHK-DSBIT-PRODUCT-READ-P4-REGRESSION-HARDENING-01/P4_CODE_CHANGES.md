# P4 CODE CHANGES

## 修改文件

- config/params.php：为 /api/v1/product/read/{document_id} 增加无 .html 后缀路由规则，并增加空 ID 路由到安全 400 处理。
- controllers/ApiV1ProductController.php（新增）：Morrishk BFF 单文档读取代理，含 Client Credentials HTTP Basic、loopback/Scope 校验、超时/连接/无效响应/空 500 安全错误映射、无旧站 MySQL 回退、无 Secret/Token 输出。
- 	ests/unit/ProductReadBffTest.php（新增）：5 个本地无网络单元测试。

## P4 局部修复内容

1. 区分 Token 与上游 API 错误：BFF_TOKEN_TIMEOUT、BFF_TOKEN_UNAVAILABLE、BFF_TOKEN_INVALID_RESPONSE、BFF_TOKEN_ERROR；BFF_UPSTREAM_TIMEOUT、BFF_UPSTREAM_UNAVAILABLE、BFF_UPSTREAM_INVALID_RESPONSE、BFF_UPSTREAM_INTERNAL_ERROR。
2. 严格校验 JSON 顶层类型：decodeJsonObject() 使用 json_decode() + is_object()，仅接受顶层 JSON 对象；JSON 数组（空/非空）、字符串、数字、null 均拒绝；上游 2xx 非对象返回 502 BFF_UPSTREAM_INVALID_RESPONSE，Token 响应非对象/无有效 access_token 返回 502 BFF_TOKEN_INVALID_RESPONSE。
3. 上游非空有效 JSON 错误按原状态码透传；空 body 5xx 安全映射为 502 BFF_UPSTREAM_INTERNAL_ERROR，不再返回空 body 500。
4. 保留 Cache-Control: no-store、仅 GET、输入校验、无 Secret/Token 日志、无旧站 MySQL 回退。

完整差异见 P4_CODE_DIFF.patch。
