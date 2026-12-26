<?php

namespace app\controllers\api\v1;

use Throwable;
use Yii;

class SearchController extends BaseApiController
{
    private const STOCK_ENUM = ['in_stock', 'low_stock', 'out_of_stock', 'eol'];
    private const SORT_ENUM = ['relevance', 'price_asc', 'price_desc', 'stock_desc', 'newest'];

    /**
     * GET /api/v1/search
     */
    public function actionIndex()
    {
        $rawParams = $this->queryParamsWithRepeats();
        $errors = [];

        $q = '';
        if (array_key_exists('q', $rawParams)) {
            if (!is_string($rawParams['q'])) {
                $errors[] = ['field' => 'q', 'reason' => 'must be string'];
            } else {
                $q = $rawParams['q'];
                $len = function_exists('mb_strlen') ? mb_strlen($q, 'UTF-8') : strlen($q);
                if ($len > 120) {
                    $errors[] = ['field' => 'q', 'reason' => 'max length 120'];
                }
            }
        }

        $query = ['q' => $q];

        foreach (['brand', 'category', 'package'] as $multiKey) {
            if (!array_key_exists($multiKey, $rawParams)) {
                continue;
            }
            $values = is_array($rawParams[$multiKey]) ? $rawParams[$multiKey] : [$rawParams[$multiKey]];
            foreach ($values as $v) {
                if (!is_string($v) || $v === '' || strlen($v) > 100) {
                    $errors[] = ['field' => $multiKey, 'reason' => 'invalid filter value'];
                    break;
                }
            }
            $query[$multiKey] = array_values(array_map('strval', $values));
        }

        if (array_key_exists('stock', $rawParams) && $rawParams['stock'] !== '') {
            if (!is_string($rawParams['stock']) || !in_array($rawParams['stock'], self::STOCK_ENUM, true)) {
                $errors[] = ['field' => 'stock', 'reason' => 'unsupported stock status'];
            } else {
                $query['stock'] = $rawParams['stock'];
            }
        }

        $sort = 'relevance';
        if (isset($rawParams['sort']) && $rawParams['sort'] !== '') {
            if (!is_string($rawParams['sort']) || !in_array($rawParams['sort'], self::SORT_ENUM, true)) {
                $errors[] = ['field' => 'sort', 'reason' => 'unsupported sort'];
            } else {
                $sort = $rawParams['sort'];
            }
        }
        $query['sort'] = $sort;

        $limit = 20;
        if (isset($rawParams['limit']) && $rawParams['limit'] !== '') {
            $rawLimit = $rawParams['limit'];
            if (!is_string($rawLimit) || !preg_match('/^\d+$/', $rawLimit) || (int) $rawLimit < 1 || (int) $rawLimit > 50) {
                $errors[] = ['field' => 'limit', 'reason' => 'must be integer between 1 and 50'];
            } else {
                $limit = (int) $rawLimit;
            }
        }
        $query['limit'] = $limit;

        $priceMin = null;
        $priceMax = null;
        foreach (['price_min' => &$priceMin, 'price_max' => &$priceMax] as $pKey => &$pVar) {
            if (isset($rawParams[$pKey]) && $rawParams[$pKey] !== '') {
                $rawPrice = $rawParams[$pKey];
                if (!is_string($rawPrice) || !is_numeric($rawPrice) || (float) $rawPrice < 0) {
                    $errors[] = ['field' => $pKey, 'reason' => 'must be non-negative number'];
                } else {
                    $pVar = (float) $rawPrice;
                }
            }
        }
        unset($pVar);
        if ($priceMin !== null) {
            $query['price_min'] = $priceMin;
        }
        if ($priceMax !== null) {
            $query['price_max'] = $priceMax;
        }
        if ($priceMin !== null && $priceMax !== null && $priceMin > $priceMax) {
            $errors[] = ['field' => 'price_min', 'reason' => 'price_min cannot exceed price_max'];
        }

        if (isset($rawParams['cursor']) && $rawParams['cursor'] !== '') {
            $cursor = $rawParams['cursor'];
            if (!is_string($cursor) || strlen($cursor) > 512 || !preg_match('/^synth:\d+$/', $cursor)) {
                $errors[] = ['field' => 'cursor', 'reason' => 'invalid cursor'];
            } else {
                $query['cursor'] = $cursor;
            }
        }

        if ($errors) {
            return $this->invalidFields($errors);
        }

        try {
            $res = Yii::$app->get('productViewService')->search($query);
            return $this->ok($res['data'], $res['meta'], $res['data_source']);
        } catch (Throwable $e) {
            return $this->errorResponse($e);
        }
    }

    /**
     * 支持 OpenAPI explode=true（brand=a&brand=b）与 PHP 数组语法（brand[]=a&brand[]=b）。
     */
    private function queryParamsWithRepeats(): array
    {
        $out = [];
        $raw = (string) Yii::$app->request->queryString;
        if ($raw === '') {
            $fromParams = Yii::$app->request->getQueryParams();
            return is_array($fromParams) ? $fromParams : [];
        }
        foreach (explode('&', $raw) as $pair) {
            if ($pair === '') {
                continue;
            }
            $parts = explode('=', $pair, 2);
            $key = rawurldecode(str_replace('+', ' ', $parts[0]));
            $value = isset($parts[1]) ? rawurldecode(str_replace('+', ' ', $parts[1])) : '';
            $isBracket = substr($key, -2) === '[]';
            if ($isBracket) {
                $key = substr($key, 0, -2);
            }
            if (!isset($out[$key]) && !$isBracket) {
                $out[$key] = $value;
            } elseif (isset($out[$key])) {
                if (!is_array($out[$key])) {
                    $out[$key] = [$out[$key]];
                }
                $out[$key][] = $value;
            } else {
                $out[$key] = [$value];
            }
        }
        return $out;
    }
}
