<?php

/**
 * 独立 /api/v1 应用配置。
 *
 * 安全边界：
 * - 绝不加载 config/web.php、params['UrlRules']、旧后台 Session/登录或数据库；
 * - 绝不注册 db / mailer 组件，不启用 debug/gii，不开启 CORS；
 * - 只读取服务端环境变量 PRODUCT_DATA_PROVIDER / MOCK_SCENARIO / DSBIT_PRODUCT_READ_ENABLED，
 *   浏览器无法通过请求参数切换数据源或故障场景。
 */

use app\components\api\ApiContext;
use app\components\api\ApiErrorHandler;
use app\components\api\ApiLogger;
use app\service\products\CacheInquiryStore;
use app\service\products\MockInquiryService;
use app\service\products\ProductServiceFactory;
use yii\web\Response;

$envOr = static function (string $key, string $default): string {
    $v = getenv($key);
    return ($v === false || $v === '') ? $default : (string) $v;
};
$envBool = static function (string $key) use ($envOr): bool {
    $v = strtolower($envOr($key, 'false'));
    return in_array($v, ['1', 'true', 'yes'], true);
};

return [
    'id' => 'morrishk-api-v1',
    'basePath' => dirname(__DIR__),
    'controllerNamespace' => 'app\\controllers\\api\\v1',
    'bootstrap' => [],
    'runtimePath' => dirname(__DIR__) . '/runtime/api',
    'aliases' => [
        '@bower' => '@vendor/bower-asset',
        '@npm' => '@vendor/npm-asset',
    ],
    'components' => [
        'request' => [
            'enableCookieValidation' => false,
            'cookieValidationKey' => 'api-no-cookie-auth',
            'baseUrl' => '/api/v1',
            'parsers' => [
                'application/json' => 'yii\\web\\JsonParser',
            ],
        ],
        'response' => [
            'format' => Response::FORMAT_JSON,
            'charset' => 'UTF-8',
        ],
        'errorHandler' => [
            'class' => ApiErrorHandler::class,
            'discardExistingOutput' => false,
        ],
        'urlManager' => [
            'enablePrettyUrl' => true,
            'showScriptName' => false,
            'enableStrictParsing' => true,
            'suffix' => '',
            'rules' => [
                'GET health' => 'health/index',
                'GET home' => 'home/index',
                'GET search' => 'search/index',
                'GET models/<mpn:.+>' => 'model/view',
                'POST inquiries' => 'inquiry/create',
            ],
        ],
        'cache' => [
            'class' => 'yii\\caching\\FileCache',
            'cachePath' => '@runtime/cache/api-product',
            'gcProbability' => 10,
        ],
        'log' => [
            'targets' => [],
        ],
        'apiContext' => [
            'class' => ApiContext::class,
        ],
        'apiLogger' => [
            'class' => ApiLogger::class,
            'memoryMode' => false,
            'logFile' => '@runtime/logs/api-audit.jsonl',
        ],
        'productViewService' => static function () {
            return ProductServiceFactory::createViewService(Yii::$app->params, Yii::$app->get('cache'));
        },
        'mockInquiryService' => static function () {
            // 幂等/指纹窗口写入既有本地缓存组件（不接 DB/Redis），不落邮箱或型号原文；
            // 并发占位通过 runtime/api/inquiry-locks 下的本机 flock 互斥锁串行化
            return new MockInquiryService(
                MockInquiryService::DEFAULT_PUBLIC_MPNS,
                new CacheInquiryStore(Yii::$app->get('cache'), Yii::$app->getRuntimePath() . '/inquiry-locks')
            );
        },
    ],
    'params' => [
        'productDataProvider' => $envOr('PRODUCT_DATA_PROVIDER', 'mock'),
        'mockScenario' => $envOr('MOCK_SCENARIO', 'normal'),
        'dsbitReadEnabledFlag' => $envBool('DSBIT_PRODUCT_READ_ENABLED'),
    ],
];
