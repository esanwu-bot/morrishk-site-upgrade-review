<?php

namespace app\controllers\api\v1;

use Throwable;
use Yii;

class ModelController extends BaseApiController
{
    /**
     * GET /api/v1/models/{mpn}
     * $mpn 由 Yii2 路由层完成一次 URL 解码；这里不再二次 urldecode，也不改大小写/去特殊字符。
     */
    public function actionView(string $mpn)
    {
        if ($mpn === '' || strlen($mpn) > 64 || strpos($mpn, "\0") !== false) {
            return $this->notFound();
        }

        try {
            $res = Yii::$app->get('productViewService')->detail($mpn);
            if ($res === null) {
                return $this->notFound();
            }
            return $this->ok($res['data'], null, $res['data_source']);
        } catch (Throwable $e) {
            return $this->errorResponse($e);
        }
    }
}
