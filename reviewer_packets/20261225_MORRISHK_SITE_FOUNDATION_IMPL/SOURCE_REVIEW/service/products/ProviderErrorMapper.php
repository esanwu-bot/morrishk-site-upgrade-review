<?php

namespace app\service\products;

use Throwable;
use yii\web\HttpException;

/**
 * 公开错误映射与日志脱敏白名单。
 *
 * 浏览器只收到通用 message、非零数值 code 与 Morrishk request_id：
 * - Provider 超时/认证/权限/协议/配置错误统一对外为 HTTP 503 + code 50301，不区分资源存在性；
 * - 不向浏览器返回上游挑战头、correlation_id（仅服务端日志）、URL、原始响应体或堆栈。
 */
class ProviderErrorMapper
{
    public const PUBLIC_CODE_VALIDATION = 40001;
    public const PUBLIC_CODE_NOT_FOUND = 40401;
    public const PUBLIC_CODE_CONFLICT = 40901;
    public const PUBLIC_CODE_PROVIDER_UNAVAILABLE = 50301;
    public const PUBLIC_CODE_INTERNAL = 50001;

    public function toPublicError(Throwable $e): array
    {
        if ($e instanceof InquiryConflictException) {
            return [
                'httpStatus' => 409,
                'code' => self::PUBLIC_CODE_CONFLICT,
                'message' => 'Duplicate inquiry',
                'category' => 'duplicate_fingerprint',
                'correlation_id' => null,
            ];
        }
        if ($e instanceof ProviderException) {
            return [
                'httpStatus' => 503,
                'code' => self::PUBLIC_CODE_PROVIDER_UNAVAILABLE,
                'message' => 'Service temporarily unavailable',
                'category' => $e->getCategory(),
                'correlation_id' => $e->getCorrelationId(),
            ];
        }
        if ($e instanceof \InvalidArgumentException) {
            return [
                'httpStatus' => 400,
                'code' => self::PUBLIC_CODE_VALIDATION,
                'message' => 'Validation failed',
                'category' => 'invalid_argument',
                'correlation_id' => null,
            ];
        }
        if ($e instanceof HttpException) {
            $status = $e->statusCode;
            if ($status >= 400 && $status < 500) {
                $isNotFound = $status === 404;
                return [
                    'httpStatus' => $status,
                    'code' => $isNotFound ? self::PUBLIC_CODE_NOT_FOUND : self::PUBLIC_CODE_VALIDATION,
                    'message' => $isNotFound ? 'Not found' : ($status === 405 ? 'Method not allowed' : 'Bad request'),
                    'category' => 'http_' . $status,
                    'correlation_id' => null,
                ];
            }
        }
        return [
            'httpStatus' => 500,
            'code' => self::PUBLIC_CODE_INTERNAL,
            'message' => 'Internal server error',
            'category' => 'internal_error',
            'correlation_id' => null,
        ];
    }

    /**
     * 严格按工单 §8.5 白名单生成结构化日志上下文（绝不带原始 message、堆栈、URL、请求头或文档 ID）。
     */
    public function logContext(
        Throwable $e,
        string $requestId,
        string $route,
        int $status,
        int $durationMs,
        string $provider,
        string $cacheStatus = 'bypass'
    ): array {
        $mapped = $this->toPublicError($e);
        return [
            'time' => gmdate('Y-m-d\TH:i:s\Z'),
            'route' => $route,
            'status' => $status,
            'duration_ms' => $durationMs,
            'provider' => $provider,
            'cache_status' => $cacheStatus,
            'request_id' => $requestId,
            'correlation_id' => $mapped['correlation_id'],
            'error_category' => $mapped['category'],
        ];
    }
}
