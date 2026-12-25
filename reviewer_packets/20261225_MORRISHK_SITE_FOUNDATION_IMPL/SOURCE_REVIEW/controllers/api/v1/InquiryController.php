<?php

namespace app\controllers\api\v1;

use app\service\products\InquiryConflictException;
use Throwable;
use Yii;

class InquiryController extends BaseApiController
{
    /**
     * POST /api/v1/inquiries — 仅 deterministic synthetic Mock，不持久化、不发邮件。
     */
    public function actionCreate()
    {
        $request = Yii::$app->request;
        $idempotencyKey = (string) $request->getHeaders()->get('Idempotency-Key', '');
        $body = $request->getBodyParams();
        if (!is_array($body)) {
            $body = [];
        }

        $errors = [];
        if (!preg_match('/^[A-Za-z0-9_-]{8,64}$/', $idempotencyKey)) {
            $errors[] = ['field' => 'Idempotency-Key', 'reason' => 'must be 8..64 chars of A-Za-z0-9_-'];
        }

        $email = isset($body['email']) && is_string($body['email']) ? trim($body['email']) : '';
        if ($email === '' || strlen($email) > 190 || filter_var($email, FILTER_VALIDATE_EMAIL) === false) {
            $errors[] = ['field' => 'email', 'reason' => 'invalid email'];
        }

        $company = isset($body['company']) && is_string($body['company']) ? trim($body['company']) : '';
        if ($company === '' || strlen($company) > 160) {
            $errors[] = ['field' => 'company', 'reason' => 'must be 1..160 chars'];
        }

        if (!array_key_exists('consent', $body) || $body['consent'] !== true) {
            $errors[] = ['field' => 'consent', 'reason' => 'must be true'];
        }

        if (isset($body['honeypot']) && $body['honeypot'] !== '' && $body['honeypot'] !== null) {
            $errors[] = ['field' => 'honeypot', 'reason' => 'must be empty'];
        }

        $optionalLengths = [
            'contact_name' => 80, 'phone' => 40, 'message' => 5000, 'source_page' => 255,
        ];
        foreach ($optionalLengths as $field => $maxLen) {
            if (isset($body[$field]) && (!is_string($body[$field]) || strlen($body[$field]) > $maxLen)) {
                $errors[] = ['field' => $field, 'reason' => 'exceeds max length ' . $maxLen];
            }
        }
        if (isset($body['country']) && (!is_string($body['country']) || strlen($body['country']) !== 2)) {
            $errors[] = ['field' => 'country', 'reason' => 'must be 2-letter code'];
        }
        if (isset($body['lang']) && (!is_string($body['lang']) || !in_array($body['lang'], ['en', 'de', 'ja', 'zh', 'fr', 'es'], true))) {
            $errors[] = ['field' => 'lang', 'reason' => 'unsupported lang'];
        }

        $items = isset($body['items']) && is_array($body['items']) ? $body['items'] : null;
        if ($items === null || count($items) < 1 || count($items) > 500) {
            $errors[] = ['field' => 'items', 'reason' => 'must contain 1..500 items'];
        } else {
            foreach ($items as $idx => $item) {
                if (!is_array($item)) {
                    $errors[] = ['field' => "items[$idx]", 'reason' => 'must be object'];
                    continue;
                }
                $mpn = isset($item['mpn']) && is_string($item['mpn']) ? trim($item['mpn']) : '';
                if ($mpn === '' || strlen($mpn) > 64) {
                    $errors[] = ['field' => "items[$idx].mpn", 'reason' => 'must be 1..64 chars'];
                }
                $qty = $item['qty'] ?? null;
                if (is_int($qty)) {
                    $qtyInt = $qty;
                } elseif (is_string($qty) && preg_match('/^\d+$/', $qty)) {
                    $qtyInt = (int) $qty;
                } else {
                    $qtyInt = 0;
                }
                if ($qtyInt < 1 || $qtyInt > 10000000) {
                    $errors[] = ['field' => "items[$idx].qty", 'reason' => 'must be integer 1..10000000'];
                }
                if (isset($item['target_price']) && $item['target_price'] !== null) {
                    if (!is_numeric($item['target_price']) || (float) $item['target_price'] < 0) {
                        $errors[] = ['field' => "items[$idx].target_price", 'reason' => 'must be non-negative'];
                    }
                }
                if (isset($item['note']) && $item['note'] !== null && (!is_string($item['note']) || strlen($item['note']) > 255)) {
                    $errors[] = ['field' => "items[$idx].note", 'reason' => 'max length 255'];
                }
            }
        }

        if ($errors) {
            return $this->invalidFields($errors);
        }

        try {
            $result = Yii::$app->get('mockInquiryService')->createSyntheticResult($body, $idempotencyKey);
            $dataSource = [
                'provider' => 'mock',
                'synthetic' => true,
                'fetched_at' => \app\service\products\ProjectionBackedProductRepository::FIXED_FETCHED_AT,
                'mapping_version' => \app\service\products\ProductMapper::MAPPING_VERSION,
                'publication_policy_version' => \app\service\products\SyntheticPublicationPolicy::VERSION,
                'cache_status' => 'bypass',
            ];
            // 同一 Idempotency-Key 24h 内重放返回首次结果 + HTTP 200；首次创建 201
            $status = !empty($result['replayed']) ? 200 : 201;
            return $this->ok($result['data'], null, $dataSource, $status);
        } catch (InquiryConflictException $e) {
            // 不同幂等键但业务指纹（邮箱 + 型号集合）在 10 分钟窗口内重复：409 + 已有 lead_no
            return $this->errorResponse($e, [
                'lead_no' => $e->leadNo,
                'created_at' => $e->createdAt,
            ]);
        } catch (Throwable $e) {
            return $this->errorResponse($e);
        }
    }
}
