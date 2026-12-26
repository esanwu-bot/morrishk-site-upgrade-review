import type {
  HomePayload,
  InquiryCreated,
  InquiryRequest,
  ModelDetail,
  ProductDataSourceMetadata,
  SearchQuery,
  SearchResponse,
} from "./types";

/**
 * API Adapter —— 前端唯一与「接口」打交道的地方
 *
 * 规则（见 docs/phase1/04-web-frontend-plan.md §3 分层规则与工单 §6.2）：
 *   - 仅限 Next.js 服务端模块（RSC 页面、Server Actions、route handlers）导入；
 *     "use client" 组件严禁直接 import 本文件（由测试与静态扫描约束）；
 *   - 接口路径与字段名只允许出现在本文件与 schema.d.ts；
 *   - API_MODE=mock 时不发起任何网络请求，直接返回契约 Mock 数据；
 *   - API_MODE=real 时服务端请求 Yii2 `${API_BASE_URL}`（默认 http://127.0.0.1:8080/api/v1），
 *     API_BASE_URL 绝不暴露为 NEXT_PUBLIC_*，也不向浏览器开放 CORS 直连。
 *
 * 关于 MPN：前端只做 encodeURIComponent，不去空格、不改大小写、不删特殊字符。
 * 归一化由后端唯一实现（技术决策 §9-3），前端任何「看起来像同一料号」的判断都算越界。
 */

export type ApiMode = "mock" | "real";

const MODE: ApiMode = process.env.API_MODE === "real" ? "real" : "mock";
const BASE_URL = (process.env.API_BASE_URL ?? "http://127.0.0.1:8080/api/v1").replace(/\/+$/, "");
const TIMEOUT_MS = Number(process.env.API_TIMEOUT_MS ?? 8000);

export type ApiErrorKind = "http" | "timeout" | "network" | "protocol";

export class ApiError extends Error {
  readonly code: number;
  readonly requestId: string;
  readonly httpStatus: number;
  readonly kind: ApiErrorKind;

  constructor(code: number, message: string, requestId: string, httpStatus: number, kind: ApiErrorKind = "http") {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.requestId = requestId;
    this.httpStatus = httpStatus;
    this.kind = kind;
  }
}

export function apiMode(): ApiMode {
  return MODE;
}

interface RequestOptions {
  method?: "GET" | "POST";
  body?: unknown;
  headers?: Record<string, string>;
  /** 服务端缓存秒数；0 表示不缓存 */
  revalidate?: number;
}

interface EnvelopeShape {
  code?: number;
  message?: string;
  data?: unknown;
  request_id?: string;
  data_source?: ProductDataSourceMetadata;
}

function logClientError(kind: ApiErrorKind, code: number, httpStatus: number, requestId: string): void {
  // 服务端可观测性日志：只记录脱敏类别与 request_id 关联，不含 URL、Token、请求体或上游原始响应
  if (typeof window === "undefined") {
    console.error(
      JSON.stringify({ event: "api_client_error", kind, code, http_status: httpStatus, request_id: requestId }),
    );
  }
}

/** 真实模式下的统一请求：返回完整响应包（含 meta 与 data_source），供需要外层元数据的端点使用 */
async function requestEnvelope<T extends { data: unknown }>(
  path: string,
  options: RequestOptions = {},
): Promise<T & { data_source?: ProductDataSourceMetadata }> {
  const { method = "GET", body, headers = {}, revalidate = 300 } = options;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  let envelope: EnvelopeShape | null = null;

  try {
    let res: Response;
    try {
      res = await fetch(`${BASE_URL}${path}`, {
        method,
        signal: controller.signal,
        headers: {
          accept: "application/json",
          ...(body === undefined ? {} : { "content-type": "application/json" }),
          ...headers,
        },
        body: body === undefined ? undefined : JSON.stringify(body),
        next: { revalidate },
      });
    } catch (fetchErr) {
      const isAbort = controller.signal.aborted || (fetchErr instanceof Error && fetchErr.name === "AbortError");
      const kind: ApiErrorKind = isAbort ? "timeout" : "network";
      logClientError(kind, isAbort ? -2 : -3, 0, "unknown");
      throw new ApiError(isAbort ? -2 : -3, "Service temporarily unavailable", "unknown", 0, kind);
    }

    const headerRequestId = res.headers.get("x-request-id") ?? "unknown";
    const text = await res.text();
    try {
      envelope = text ? (JSON.parse(text) as EnvelopeShape) : null;
    } catch {
      logClientError("protocol", -1, res.status, headerRequestId);
      throw new ApiError(-1, "Service temporarily unavailable", headerRequestId, res.status, "protocol");
    }

    if (!res.ok || !envelope || envelope.code !== 0) {
      const code = typeof envelope?.code === "number" ? envelope.code : res.status;
      const reqId = envelope?.request_id ?? headerRequestId;
      logClientError("http", code, res.status, reqId);
      throw new ApiError(
        code,
        envelope?.message ?? "Service temporarily unavailable",
        reqId,
        res.status,
        "http",
      );
    }

    return envelope as T;
  } finally {
    clearTimeout(timer);
  }
}

/** 真实模式下的统一请求（拆掉外层 data）：判错、超时逻辑都在 requestEnvelope 内 */
async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const envelope = await requestEnvelope<{ data: unknown }>(path, options);
  return envelope.data as T;
}

/** 拼接查询串：数组用可重复参数（契约 style=form & explode=true） */
function toQuery(params: Record<string, unknown>): string {
  const sp = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined || value === null || value === "") continue;
    if (Array.isArray(value)) {
      for (const v of value) sp.append(key, String(v));
    } else {
      sp.append(key, String(value));
    }
  }
  const s = sp.toString();
  return s ? `?${s}` : "";
}

/* ------------------------------------------------------------------ */
/* 端点                                                                */
/* ------------------------------------------------------------------ */

export interface DataSourceResult<T> {
  data: T;
  dataSource: ProductDataSourceMetadata | null;
}

export async function getHomeResult(locale: string): Promise<DataSourceResult<HomePayload>> {
  if (MODE === "mock") {
    const { mockHome } = await import("./mock/home");
    return { data: mockHome(locale), dataSource: null };
  }
  const envelope = await requestEnvelope<{ data: HomePayload }>(`/home${toQuery({ locale })}`, {
    revalidate: 300,
  });
  return { data: envelope.data, dataSource: envelope.data_source ?? null };
}

export async function getHome(locale: string): Promise<HomePayload> {
  return (await getHomeResult(locale)).data;
}

export interface SearchModelsResult extends SearchResponse {
  dataSource: ProductDataSourceMetadata | null;
}

export async function searchModelsResult(query: SearchQuery): Promise<SearchModelsResult> {
  if (MODE === "mock") {
    const { mockSearch } = await import("./mock/search");
    const data = await mockSearch(query);
    return { ...data, dataSource: null };
  }
  // /search 的 meta（命中层级、游标）位于响应包顶层而非 data 内
  const envelope = await requestEnvelope<{
    data: SearchResponse["result"];
    meta: SearchResponse["meta"];
  }>(`/search${toQuery({ ...query })}`, { revalidate: 60 });
  return {
    result: envelope.data,
    meta: envelope.meta,
    dataSource: envelope.data_source ?? null,
  };
}

export async function searchModels(query: SearchQuery): Promise<SearchResponse> {
  const { result, meta } = await searchModelsResult(query);
  return { result, meta };
}

export async function getModelResult(mpn: string, locale: string): Promise<DataSourceResult<ModelDetail> | null> {
  if (MODE === "mock") {
    const { findMockModel } = await import("./mock/catalog");
    const model = findMockModel(mpn);
    return model ? { data: model, dataSource: null } : null;
  }
  try {
    const envelope = await requestEnvelope<{ data: ModelDetail }>(
      `/models/${encodeURIComponent(mpn)}${toQuery({ lang: locale })}`,
      { revalidate: 600 },
    );
    return { data: envelope.data, dataSource: envelope.data_source ?? null };
  } catch (err) {
    // 只有确认无可公开条目（404）才返回 null；超时/认证/协议/503 一律向上抛错，绝不伪装 404
    if (err instanceof ApiError && err.httpStatus === 404) return null;
    throw err;
  }
}

export async function getModel(mpn: string, locale: string): Promise<ModelDetail | null> {
  const result = await getModelResult(mpn, locale);
  return result ? result.data : null;
}

export async function createInquiry(
  payload: InquiryRequest,
  idempotencyKey: string,
): Promise<InquiryCreated> {
  if (MODE === "mock") {
    const { mockCreateInquiry } = await import("./mock/inquiry");
    return mockCreateInquiry(payload, idempotencyKey);
  }
  return request<InquiryCreated>("/inquiries", {
    method: "POST",
    body: payload,
    headers: { "Idempotency-Key": idempotencyKey },
    revalidate: 0,
  });
}
