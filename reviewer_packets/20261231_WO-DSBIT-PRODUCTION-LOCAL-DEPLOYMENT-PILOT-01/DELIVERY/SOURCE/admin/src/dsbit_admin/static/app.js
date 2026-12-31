/* Ds Bit Admin local SPA (WO-DSB-ADMIN-03).
 * No external scripts/CDNs. All requests go to same-origin /api endpoints.
 * Never exposes /evidence, category/price/stock/package filters, or primary-doc auto-pick.
 */
"use strict";

const state = {
  token: sessionStorage.getItem("dsbit_admin_local_token") || "",
  me: null,
  meta: null,
  page: "dashboard",
  prodQuery: { mpn: "", brand: "", stage: "", page: 1, page_size: 10 },
  selectedProductId: null,
  idFilter: "",
  selectedArtifactDocId: "",
  selectedArtifactVersionId: "",
  selectedParserDocId: "",
  selectedParserVersionId: "",
  selectedParserRunId: "",
  parserStatusFilter: "",
  parserPollTimer: null,
};

const ACTION_LABELS = {
  return_to_draft: "退回草稿 (L2→L1)",
  submit_review: "提交审核 (L3→L4)",
  reconfirm_identity: "重新确认身份 (L3→L2)",
  review_approve: "审核通过 (L4→L5)",
  review_reject: "审核驳回 (L4→L3)",
  publish: "发布 (L5→L6)",
  pause: "暂停公开 (L6→L7)",
  revoke: "撤回 (L6/L7→L8)",
  request_change_review: "变更重审 (L6→L4)",
  resume_publish: "恢复公开 (L7→L6)",
  apply_restore_review: "申请恢复重审 (L8→L4)",
  archive: "归档 (→L9 只读)",
};

const ID_STATE_LABELS = {
  RAW: "原始录入（未提交规范化）",
  PENDING_BRAND: "待补 Brand",
  PENDING_CONFLICT: "待人工冲突裁决",
  INVALID: "无效/已失效",
  PENDING_REVIEW: "待人工复核（内部工作流状态，非对外冻结枚举）",
  CONFIRMED: "已确认（CONFIRMED）",
};

const NAV_ITEMS = [
  { key: "dashboard", label: "工作台", perm: "dashboard.read" },
  { key: "products", label: "产品主档", perm: "product.read_admin" },
  { key: "identities", label: "身份复核队列", perm: "identity.read" },
  { key: "documents", label: "文档与版本", perm: "doc.read" },
  { key: "artifacts", label: "PDF 产物追溯", perm: "doc.read" },
  { key: "parser_runs", label: "解析任务与审核", perm: "doc.read" },
  { key: "reconciliation", label: "发布对账", perm: "task.read" },
  { key: "audit", label: "审计查询", perm: null },
  { key: "users", label: "用户与角色", perm: "user.manage" },
  { key: "boundary", label: "Business API 边界", perm: null },
];

function esc(v) {
  return String(v === null || v === undefined ? "" : v)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function hasPerm(perm) {
  if (!perm) return true;
  return !!(state.me && state.me.permissions.includes(perm));
}

function showToast(msg, kind = "ok") {
  const el = document.getElementById("toast");
  el.className = "toast toast-" + kind;
  el.textContent = msg;
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => el.classList.add("hidden"), kind === "system" || kind === "business" ? 8000 : 4000);
}

function showPageBanner(msg, kind = "business") {
  const el = document.getElementById("page-banner");
  el.className = "banner banner-" + kind;
  el.textContent = msg;
  clearTimeout(showPageBanner._t);
  showPageBanner._t = setTimeout(() => el.classList.add("hidden"), 10000);
}

function formatErrorEnvelope(body, status) {
  const err = (body && body.error) || {};
  const code = err.code || ("HTTP_" + status);
  const msg = err.message || "请求失败";
  const cat = err.category || (status >= 500 ? "system" : status === 401 || status === 403 ? "auth" : "business");
  const reqId = err.request_id ? `（Request-ID: ${err.request_id}）` : "";
  let detail = "";
  if (err.details !== undefined) {
    detail = "\n详情：" + (typeof err.details === "string" ? err.details : JSON.stringify(err.details, null, 2));
  }
  return { code, msg: `${msg} [${code}]${reqId}${detail}`, raw: err, cat: cat === "auth" ? "auth" : cat };
}

async function api(path, options = {}) {
  const headers = Object.assign({ "Accept": "application/json" }, options.headers || {});
  if (state.token) headers["Authorization"] = "Bearer " + state.token;
  if (options.body !== undefined) headers["Content-Type"] = "application/json";
  const res = await fetch(path, Object.assign({}, options, { headers }));
  let body = null;
  try { body = await res.json(); } catch (_) { body = null; }
  if (!res.ok) {
    const e = formatErrorEnvelope(body, res.status);
    if (res.status === 401 && state.token) {
      clearSession();
      showToast("会话已失效或未认证：" + e.msg, "auth");
    }
    const err = new Error(e.msg);
    err.kind = e.cat;
    err.code = e.code;
    err.raw = e.raw;
    throw err;
  }
  return body;
}

function reportErr(err) {
  showToast(err.message, err.kind || "business");
}

async function sha256Hex(text) {
  const buf = new TextEncoder().encode(text);
  const digest = await crypto.subtle.digest("SHA-256", buf);
  return Array.from(new Uint8Array(digest)).map((b) => b.toString(16).padStart(2, "0")).join("");
}

/* ---------------- Modal helper ---------------- */

function openModal(title, bodyHtml, onSubmit) {
  const backdrop = document.getElementById("modal-backdrop");
  document.getElementById("modal-title").textContent = title;
  document.getElementById("modal-body").innerHTML = bodyHtml;
  backdrop.classList.remove("hidden");
  const okBtn = document.getElementById("modal-ok");
  const cancelBtn = document.getElementById("modal-cancel");
  const close = () => {
    backdrop.classList.add("hidden");
    okBtn.onclick = null;
    cancelBtn.onclick = null;
  };
  cancelBtn.onclick = close;
  okBtn.onclick = async () => {
    okBtn.disabled = true;
    try {
      const result = await onSubmit(backdrop);
      close();
      if (result !== false) showToast(typeof result === "string" ? result : "操作成功（本地）", "ok");
    } catch (err) {
      reportErr(err);
    } finally {
      okBtn.disabled = false;
    }
  };
}

/* ---------------- Auth ---------------- */

function clearSession() {
  state.token = "";
  state.me = null;
  sessionStorage.removeItem("dsbit_admin_local_token");
  document.getElementById("app-view").classList.add("hidden");
  document.getElementById("login-view").classList.remove("hidden");
}

async function enterApp(token) {
  state.token = token;
  sessionStorage.setItem("dsbit_admin_local_token", token);
  try {
    state.me = await api("/api/auth/me");
    state.meta = await api("/api/meta");
  } catch (err) {
    clearSession();
    reportErr(err);
    return;
  }
  document.getElementById("login-view").classList.add("hidden");
  document.getElementById("app-view").classList.remove("hidden");
  applyRuntimeEnvLabel(state.meta);
  document.getElementById("whoami").textContent = `${state.me.display_name}（${state.me.roles.join(",")}）`;
  document.getElementById("wp-a-badge").textContent = "WP-A BLOCKED · P0 1/15";
  document.getElementById("wp-a-badge").title = state.meta.wp_a_admission;
  renderNav();
  navigate(state.me.roles.includes("R4") && !state.me.roles.includes("R3") ? "products" : state.page || "dashboard");
}

function renderNav() {
  const nav = document.getElementById("sidenav");
  const items = NAV_ITEMS.filter((it) => hasPerm(it.perm));
  if (!items.some((it) => it.key === state.page)) state.page = items[0].key;
  nav.innerHTML = items.map((it) => `<button type="button" data-nav="${it.key}" class="${state.page === it.key ? "active" : ""}">${it.label}</button>`).join("");
  nav.querySelectorAll("button").forEach((b) => {
    b.addEventListener("click", () => navigate(b.dataset.nav));
  });
}

async function navigate(page) {
  if (state.parserPollTimer) { clearTimeout(state.parserPollTimer); state.parserPollTimer = null; }
  state.page = page;
  renderNav();
  const body = document.getElementById("page-body");
  body.innerHTML = '<p class="muted">加载中…</p>';
  document.getElementById("page-banner").classList.add("hidden");
  try {
    switch (page) {
      case "dashboard": return await renderDashboard(body);
      case "products": return await renderProducts(body);
      case "identities": return await renderIdentities(body);
      case "documents": return await renderDocuments(body);
      case "artifacts": return await renderArtifacts(body);
      case "parser_runs": return await renderParserRuns(body);
      case "reconciliation": return await renderReconciliation(body);
      case "audit": return await renderAudit(body);
      case "users": return await renderUsers(body);
      case "boundary": return await renderBoundary(body);
      default: return await renderDashboard(body);
    }
  } catch (err) {
    body.innerHTML = `<div class="empty-box">加载失败：${esc(err.message)}</div>`;
    reportErr(err);
  }
}

function applyRuntimeEnvLabel(meta) {
  const label = meta && meta.environment_label ? String(meta.environment_label) : "";
  if (!label.includes("本地生产试点环境")) return;
  const loginBadge = document.getElementById("login-env-badge");
  const topBadge = document.getElementById("top-env-badge");
  if (loginBadge) loginBadge.textContent = label;
  if (topBadge) topBadge.textContent = label;
}

async function initLoginPage() {
  const box = document.getElementById("login-users");
  const sel = document.getElementById("oidc-username");
  try {
    const data = await api("/api/auth/local/test-users");
    const meta = await api("/api/meta");
    applyRuntimeEnvLabel(meta);
    document.getElementById("oidc-issuer").textContent = meta ? "https://dsbit-admin-oidc.local.invalid/..." : "";
    box.innerHTML = data.users.map((u) => `
      <div class="user-tile">
        <strong>${esc(u.display_name)}</strong>
        <div class="small muted">账号 <code>${esc(u.username)}</code> · 角色 ${u.roles.join(",")}</div>
        <div class="row">
          <input type="password" placeholder="测试口令(留空通过)" data-pw="${esc(u.username)}" autocomplete="off" style="width:140px" />
          <button class="btn btn-sm btn-primary" data-login="${esc(u.username)}" type="button" ${u.active ? "" : "disabled"}>登录</button>
        </div>
      </div>`).join("");
    sel.innerHTML = data.users.map((u) => `<option value="${esc(u.username)}">${esc(u.display_name)} (${u.roles.join(",")})</option>`).join("");
    box.querySelectorAll("button[data-login]").forEach((b) => {
      b.addEventListener("click", async () => {
        const username = b.dataset.login;
        const pwInput = box.querySelector(`input[data-pw="${username}"]`);
        try {
          const res = await api("/api/auth/local-login", {
            method: "POST",
            body: JSON.stringify({ username, test_password: pwInput.value || null }),
          });
          await enterApp(res.access_token);
        } catch (err) { reportErr(err); }
      });
    });
    const loginUrlInfo = await api("/api/auth/oidc/login-url");
    document.getElementById("oidc-issuer").textContent = loginUrlInfo.issuer;
  } catch (err) {
    box.innerHTML = `<p class="muted">无法加载本地测试身份：${esc(err.message)}</p>`;
  }

  document.getElementById("btn-oidc-login").onclick = async () => {
    try {
      const username = document.getElementById("oidc-username").value;
      const start = await api("/api/auth/oidc/login-url");
      const issued = await api("/api/auth/local/simulate-oidc-code", {
        method: "POST",
        body: JSON.stringify({ username, state: start.state }),
      });
      const res = await api("/api/auth/oidc/callback", {
        method: "POST",
        body: JSON.stringify({ code: issued.code, state: start.state }),
      });
      await enterApp(res.access_token);
    } catch (err) { reportErr(err); }
  };

  document.getElementById("btn-logout").onclick = async () => {
    try { if (state.token) await api("/api/auth/logout", { method: "POST" }); } catch (_) {}
    clearSession();
    initLoginPage();
  };
}

/* ---------------- Dashboard ---------------- */

async function renderDashboard(el) {
  const d = await api("/api/dashboard");
  const c = d.counts;
  el.innerHTML = `
    <h2 class="page-title">工作台</h2>
    <p class="muted">${esc(d.environment_label)} · WP-A 准入：<strong>BLOCKED</strong>（本地功能通过不等于 WP-A 准入通过）</p>
    <div class="detail-grid">
      <div class="panel"><h3>产品主档总数</h3><p style="font-size:26px;margin:0">${c.total_products}</p></div>
      <div class="panel"><h3>待处理身份记录（内部状态）</h3><p style="font-size:26px;margin:0">${c.pending_identity_review === null || c.pending_identity_review === undefined ? "—（无身份读取权限）" : c.pending_identity_review}</p></div>
      <div class="panel"><h3>待审核 L4 / 审核通过 L5 / 已发布 L6</h3><p style="font-size:26px;margin:0">${c.pending_review_L4} / ${c.approved_L5} / ${c.published_L6}</p></div>
      <div class="panel"><h3>未闭合衔接任务（失败/待处理）</h3><p style="font-size:26px;margin:0">${c.open_integration_tasks}</p></div>
    </div>
    <div class="panel">
      <h3>当前环境边界与明确排除项</h3>
      <ul>
        <li>规范化器：<code>${esc(state.meta.normalizer_version)}</code>（本地替身，非官方冻结规范）；<code>product_business_key</code> 因编码未冻结始终不生成。</li>
        <li>审计保留期：未决定（<code>null</code>，不自定天数）；来源 IP 默认不记录（可信代理链未确认）。</li>
        <li>明确不包含：分类树/分类筛选、Package/Stock/Price 筛选、<code>/evidence</code>、低置信度自动确认与自动合并。</li>
      </ul>
    </div>`;
}

/* ---------------- Products (W3/W4/W5/W6) ---------------- */

function stageBadge(stage, label) {
  return `<span class="badge badge-stage">${esc(stage)} ${esc(label || "")}</span>`;
}

function identityBadge(st) {
  const cls = st === "CONFIRMED" ? "badge-ok" : st === "INVALID" ? "badge-bad" : "badge-id";
  return `<span class="badge ${cls}">${esc(st || "")}</span>`;
}

async function renderProducts(el) {
  const q = state.prodQuery;
  const params = new URLSearchParams({ page: String(q.page), page_size: String(q.page_size) });
  if (q.mpn) params.set("mpn", q.mpn);
  if (q.brand) params.set("brand", q.brand);
  if (q.stage) params.set("stage", q.stage);
  const data = await api("/api/products?" + params.toString());
  const canIdentityRead = hasPerm("identity.read") && data.identity_fields_included !== false;
  if (!canIdentityRead) { state.prodQuery.mpn = ""; state.prodQuery.brand = ""; }
  const stages = state.meta.stages.map((s) => `<option value="${s.code}" ${q.stage === s.code ? "selected" : ""}>${s.code} ${esc(s.label)}</option>`).join("");

  el.innerHTML = `
    <h2 class="page-title">产品主档</h2>
    <p class="muted small">查询仅支持 MPN 精确匹配、Brand 单值与生命周期阶段；按边界不提供分类树/分类筛选、Package/Stock/Price 筛选。</p>
    ${hasPerm("product.write") ? `
    <div class="panel">
      <h3>新建产品草稿（L1）</h3>
      <div class="row">
        <label>MPN 原始值（逐字保留）<input id="np-mpn" maxlength="128" placeholder="如  abcd-123  " /></label>
        <label>Brand 原始值（单选，可后补）<input id="np-brand" maxlength="128" placeholder="如 Analog Devices" /></label>
        <label>产品名称<input id="np-label" maxlength="200" placeholder="本地合成测试产品" /></label>
      </div>
      <div class="row">
        <label style="flex:1">描述（可选）<input id="np-desc" maxlength="2000" style="width:100%" /></label>
      </div>
      <div id="dup-hint" class="banner banner-business hidden"></div>
      <label class="inline"><input type="checkbox" id="np-dup-ok" /> 已核对相似记录，确认为独立记录（<code>allow_similar_duplicate</code>）</label>
      <div class="row right"><button id="btn-create-prod" class="btn btn-primary" type="button">创建草稿</button></div>
    </div>` : ""}
    <div class="panel">
      <div class="row">
        ${canIdentityRead ? `
        <label>MPN（精确）<input id="flt-mpn" value="${esc(q.mpn)}" /></label>
        <label>Brand（单值）<input id="flt-brand" value="${esc(q.brand)}" /></label>` : '<span class="muted small">当前角色无身份模块读取权限（identity.read），已隐藏 MPN/Brand 字段与筛选。</span>'}
        <label>生命周期阶段<select id="flt-stage"><option value="">全部阶段</option>${stages}</select></label>
        <label>每页条数<select id="flt-size">${[5, 10, 20, 50].map((n) => `<option value="${n}" ${q.page_size === n ? "selected" : ""}>${n}</option>`).join("")}</select></label>
        <button id="btn-filter" class="btn" type="button">查询</button>
      </div>
      <div id="prod-list"></div>
      <div class="row right">
        <button id="pg-prev" class="btn btn-sm" type="button" ${data.page <= 1 ? "disabled" : ""}>上一页</button>
        <span class="muted">第 ${data.page} 页 / 共 ${data.total} 条</span>
        <button id="pg-next" class="btn btn-sm" type="button" ${data.page * data.page_size >= data.total ? "disabled" : ""}>下一页</button>
      </div>
    </div>
    <div id="prod-detail"></div>`;

  const listBox = document.getElementById("prod-list");
  if (data.empty) {
    listBox.innerHTML = '<div class="empty-box">明确空态：当前查询条件下没有匹配的产品记录（非系统异常）。</div>';
  } else {
    listBox.innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>产品ID</th><th>名称</th>${canIdentityRead ? "<th>MPN 原始 / 归一</th><th>Brand</th><th>身份状态</th>" : ""}<th>生命周期</th><th>公开同步</th><th></th></tr></thead>
      <tbody>${data.items.map((r) => `<tr>
        <td><code>${esc(r.product_id)}</code></td>
        <td>${esc(r.product_label)}</td>
        ${canIdentityRead ? `<td><code>${esc(r.mpn_raw)}</code><br/><span class="small muted">${esc(r.mpn_norm || "—")}</span></td>
        <td>${esc(r.brand_raw || "—")}</td>
        <td>${identityBadge(r.identity_state)}</td>` : ""}
        <td>${stageBadge(r.lifecycle_stage, r.lifecycle_label)}</td>
        <td>${esc(r.last_publication_sync)}</td>
        <td><button class="btn btn-sm" data-detail="${esc(r.product_id)}" type="button">详情/操作</button></td>
      </tr>`).join("")}</tbody></table></div>`;
    listBox.querySelectorAll("[data-detail]").forEach((b) => {
      b.onclick = () => loadProductDetail(b.dataset.detail);
    });
  }

  document.getElementById("btn-filter").onclick = () => {
    state.prodQuery = {
      mpn: document.getElementById("flt-mpn") ? document.getElementById("flt-mpn").value.trim() : "",
      brand: document.getElementById("flt-brand") ? document.getElementById("flt-brand").value.trim() : "",
      stage: document.getElementById("flt-stage").value,
      page: 1,
      page_size: Number(document.getElementById("flt-size").value),
    };
    renderProducts(el).catch(reportErr);
  };
  document.getElementById("pg-prev").onclick = () => { state.prodQuery.page -= 1; renderProducts(el).catch(reportErr); };
  document.getElementById("pg-next").onclick = () => { state.prodQuery.page += 1; renderProducts(el).catch(reportErr); };

  const createBtn = document.getElementById("btn-create-prod");
  if (createBtn) {
    createBtn.onclick = async () => {
      try {
        const payload = {
          mpn_raw: document.getElementById("np-mpn").value,
          brand_raw: document.getElementById("np-brand").value || null,
          product_label: document.getElementById("np-label").value,
          description: document.getElementById("np-desc").value || null,
          allow_similar_duplicate: document.getElementById("np-dup-ok").checked,
        };
        const res = await api("/api/products", { method: "POST", body: JSON.stringify(payload) });
        document.getElementById("dup-hint").classList.add("hidden");
        showToast("草稿已创建：" + res.product.product_id + (res.similar_products && res.similar_products.length ? `（存在 ${res.similar_products.length} 条相似 MPN 记录，请复核）` : ""), "ok");
        await renderProducts(el);
        await loadProductDetail(res.product.product_id);
      } catch (err) {
        const hint = document.getElementById("dup-hint");
        if (err.code === "SIMILAR_PRODUCT_EXISTS" && err.raw.details && err.raw.details.similar_products) {
          hint.classList.remove("hidden");
          hint.textContent = "重复提示：" + JSON.stringify(err.raw.details.similar_products) + "。如确认独立请勾选下方确认框后重试。";
        }
        reportErr(err);
      }
    };
  }

  if (state.selectedProductId) await loadProductDetail(state.selectedProductId);
}

async function loadProductDetail(productId) {
  state.selectedProductId = productId;
  const box = document.getElementById("prod-detail");
  if (!box) return;
  box.innerHTML = '<p class="muted">正在加载产品详情…</p>';
  try {
    const d = await api("/api/products/" + encodeURIComponent(productId));
    const p = d.product;
    const id = d.identity;
    const canWrite = hasPerm("product.write");
    const canIdentitySubmit = hasPerm("identity.submit");
    const canDocManage = hasPerm("doc.manage");
    const canLink = canDocManage && p.lifecycle_stage !== "L9";

    box.innerHTML = `
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h3 style="margin:0">产品详情：<code>${esc(p.product_id)}</code> ${stageBadge(p.lifecycle_stage)}</h3>
          <button id="btn-close-detail" class="btn btn-sm" type="button">收起</button>
        </div>
        <div class="detail-grid">
          <div>
            <h4>基础字段（无分类/价格/库存字段）</h4>
            <dl class="kv">
              <dt>产品名称</dt><dd>${esc(p.product_label)}</dd>
              <dt>描述</dt><dd>${esc(p.description || "—")}</dd>
              <dt>版本号 row_version</dt><dd>${p.row_version}</dd>
              <dt>撤回类型 / 可恢复</dt><dd>${esc(p.withdrawal_kind || "—")} / ${esc(p.allow_withdrawn_restore)}</dd>
            </dl>
            ${canWrite && (p.lifecycle_stage === "L1" || p.lifecycle_stage === "L3") ? `
            <div class="row">
              <label>修改名称<input id="ed-label" value="${esc(p.product_label)}" maxlength="200" /></label>
              <label>修改描述<input id="ed-desc" value="${esc(p.description || "")}" maxlength="2000" /></label>
              <button id="btn-save-base" class="btn btn-sm" type="button">保存基础字段</button>
            </div>` : '<p class="muted small">当前阶段基础字段不可直接编辑（已发布内容须先发起变更重审；归档产品只读）。</p>'}
          </div>
          <div>
            ${id ? `
            <h4>身份（Brand 单选 + MPN）</h4>
            <dl class="kv">
              <dt>MPN 原始（逐字）</dt><dd><code>${esc(id.mpn_raw)}</code></dd>
              <dt>MPN 归一</dt><dd><code>${esc(id.mpn_norm || "—")}</code></dd>
              <dt>Brand 原始 / 归一</dt><dd>${esc(id.brand_raw || "—")} / ${esc(id.brand_norm || "—")}</dd>
              <dt>身份状态</dt><dd>${identityBadge(id.identity_state)} <span class="small muted">${esc(ID_STATE_LABELS[id.identity_state] || "")}</span>（active=${id.active}）</dd>
              <dt>Normalizer 版本</dt><dd><code>${esc(id.normalizer_version || "—")}</code>（本地替身，非官方冻结规范）</dd>
              <dt>product_business_key</dt><dd><code>${id.product_business_key === null ? "null（编码未冻结，不伪造）" : esc(id.product_business_key)}</code></dd>
            </dl>
            <div class="row">
              ${canIdentitySubmit && p.lifecycle_stage === "L1" ? '<button id="btn-submit-id" class="btn btn-sm btn-primary" type="button">提交身份规范化与复核</button>' : ""}
              ${canIdentitySubmit && id.identity_state === "PENDING_BRAND" ? '<button id="btn-supp-brand" class="btn btn-sm" type="button">补充 Brand</button>' : ""}
              ${canIdentitySubmit && !["INVALID", "PENDING_CONFLICT"].includes(id.identity_state) ? '<button id="btn-flag-conf" class="btn btn-sm" type="button">人工标记冲突</button>' : ""}
            </div>` : `
            <h4>身份（无读取权限）</h4>
            <p class="muted small">当前角色不具备 <code>identity.read</code> 权限（D06 M03），服务端已隐藏身份对象、MPN/Brand 与内部身份状态，前端亦不渲染身份区域。</p>`}
          </div>
          <div>
            <h4>公开可见性${id ? "三重门控" : "与同步状态"}</h4>
            <dl class="kv">
              ${"triple_gate_passed" in d.public_visibility ? `<dt>三重门控通过</dt><dd>${d.public_visibility.triple_gate_passed}</dd>` : ""}
              ${"identity_confirmed_active" in d.public_visibility ? `<dt>身份 CONFIRMED+active</dt><dd>${d.public_visibility.identity_confirmed_active}</dd>` : ""}
              <dt>本地投影底层残留</dt><dd>${d.public_visibility.present_in_local_public_projection}</dd>
              <dt>公开查询实际可读</dt><dd>${d.public_visibility.publicly_readable}</dd>
              <dt>最近同步状态</dt><dd>${esc(d.public_visibility.last_publication_sync)}</dd>
            </dl>
            <p class="muted small">${esc(d.public_visibility.note)}</p>
          </div>
        </div>

        <h4>可执行生命周期动作（由服务端按角色+阶段计算）</h4>
        <div class="row">
          ${d.available_actions.length ? d.available_actions.map((a) => `<button class="btn btn-sm ${["publish", "revoke", "review_approve"].includes(a) ? "btn-primary" : ""}" data-wf="${esc(a)}" type="button">${esc(ACTION_LABELS[a] || a)}</button>`).join("") : '<span class="muted small">当前角色与阶段下无可执行生命周期动作</span>'}
        </div>

        <h4>关联文档（无权威排序时不自动指定主文档）</h4>
        ${d.links.length ? `<div class="table-wrap"><table>
          <thead><tr><th>文档ID</th><th>标题</th><th>关联角色</th><th>版本与可用状态</th><th>关联人</th><th></th></tr></thead>
          <tbody>${d.links.map((l) => `<tr>
            <td><code>${esc(l.document_id)}</code></td>
            <td>${esc(l.document ? l.document.title : "—")}</td>
            <td>${esc(l.relation_role)}</td>
            <td>${l.document ? l.document.versions.map((v) => `${esc(v.document_version)}:${esc(v.version_state)}`).join("；") : "—"}</td>
            <td><code>${esc(l.linked_by)}</code></td>
            <td>${canLink ? `<button class="btn btn-sm" data-unlink="${esc(l.document_id)}" data-role="${esc(l.relation_role)}" type="button">解除关联</button>` : ""}</td>
          </tr>`).join("")}</tbody></table></div>` : '<p class="muted small">尚未关联文档（空态）。</p>'}
        ${canLink ? `
        <div class="row">
          <label>文档ID<input id="lnk-doc" placeholder="输入已登记文档ID" /></label>
          <label>关联角色<select id="lnk-role"><option value="SUPPORTING">SUPPORTING（默认）</option><option value="PRIMARY">PRIMARY（须人工依据）</option></select></label>
          <label>依据/原因（PRIMARY 必填）<input id="lnk-reason" /></label>
          <button id="btn-link-doc" class="btn btn-sm" type="button">关联文档</button>
        </div>` : ""}

        <h4>状态流转记录（${d.transitions.length}）</h4>
        ${d.transitions.length ? `<pre>${esc(d.transitions.map((t) => `${t.from_stage} → ${t.to_stage}  [${t.action}]  操作人=${t.actor_id}  原因=${t.reason || "—"}`).join("\n"))}</pre>` : '<p class="muted small">暂无状态流转（空态）。</p>'}
      </div>`;

    document.getElementById("btn-close-detail").onclick = () => {
      state.selectedProductId = null;
      box.innerHTML = "";
    };

    box.querySelectorAll("[data-wf]").forEach((b) => {
      b.onclick = () => openLifecycleModal(p, b.dataset.wf);
    });
    const saveBase = document.getElementById("btn-save-base");
    if (saveBase) {
      saveBase.onclick = async () => {
        try {
          await api("/api/products/" + p.product_id, {
            method: "PATCH",
            body: JSON.stringify({
              product_label: document.getElementById("ed-label").value,
              description: document.getElementById("ed-desc").value,
              expected_version: p.row_version,
            }),
          });
          showToast("基础字段已更新", "ok");
          await refreshProductsView(p.product_id);
        } catch (err) { reportErr(err); }
      };
    }
    const submitId = document.getElementById("btn-submit-id");
    if (submitId) submitId.onclick = async () => {
      try {
        await api(`/api/products/${p.product_id}/identity/submit`, { method: "POST" });
        showToast("已提交规范化并进入人工复核（绝不自动确认）", "ok");
        await refreshProductsView(p.product_id);
      } catch (err) { reportErr(err); }
    };
    const suppBtn = document.getElementById("btn-supp-brand");
    if (suppBtn) suppBtn.onclick = () => {
      openModal("补充 Brand（R2）", `
        <label>Brand 原始值<input id="m-brand" /></label>
        <label>原因<input id="m-reason" /></label>`, async (m) => {
          await api(`/api/identities/${id.identity_id}/supplement-brand`, {
            method: "POST",
            body: JSON.stringify({ brand_raw: m.querySelector("#m-brand").value, reason: m.querySelector("#m-reason").value }),
          });
          await refreshProductsView(p.product_id);
          return "Brand 已补充";
        });
    };
    const flagBtn = document.getElementById("btn-flag-conf");
    if (flagBtn) flagBtn.onclick = () => {
      openModal("人工标记身份冲突（R2）", `<label>冲突说明<input id="m-reason" /></label>`, async (m) => {
        await api(`/api/identities/${id.identity_id}/flag-conflict`, {
          method: "POST",
          body: JSON.stringify({ reason: m.querySelector("#m-reason").value }),
        });
        await refreshProductsView(p.product_id);
        return "已标记为 PENDING_CONFLICT";
      });
    };
    box.querySelectorAll("[data-unlink]").forEach((b) => {
      b.onclick = () => {
        openModal("解除文档关联", `<label>原因（PRIMARY 必填）<input id="m-reason" /></label>`, async (m) => {
          await api(`/api/products/${p.product_id}/unlink`, {
            method: "POST",
            body: JSON.stringify({ document_id: b.dataset.unlink, relation_role: b.dataset.role, reason: m.querySelector("#m-reason").value || null }),
          });
          await refreshProductsView(p.product_id);
          return "已解除关联";
        });
      };
    });
    const linkBtn = document.getElementById("btn-link-doc");
    if (linkBtn) linkBtn.onclick = async () => {
      try {
        await api(`/api/products/${p.product_id}/links`, {
          method: "POST",
          body: JSON.stringify({
            document_id: document.getElementById("lnk-doc").value.trim(),
            relation_role: document.getElementById("lnk-role").value,
            reason: document.getElementById("lnk-reason").value || null,
          }),
        });
        showToast("文档关联已建立（默认 SUPPORTING，不自动设主文档）", "ok");
        await refreshProductsView(p.product_id);
      } catch (err) { reportErr(err); }
    };
  } catch (err) {
    box.innerHTML = `<div class="empty-box">详情加载失败：${esc(err.message)}</div>`;
  }
}

async function refreshProductsView(productId) {
  if (state.page === "products") {
    state.selectedProductId = productId;
    await renderProducts(document.getElementById("page-body"));
  } else if (state.page === "identities") {
    await renderIdentities(document.getElementById("page-body"));
  } else if (state.page === "reconciliation") {
    await renderReconciliation(document.getElementById("page-body"));
  }
}

function openLifecycleModal(p, action) {
  const label = ACTION_LABELS[action] || action;
  const isRevoke = action === "revoke";
  openModal(label, `
    <p class="muted small">当前阶段 ${esc(p.lifecycle_stage)} · 操作前 row_version=${p.row_version}</p>
    <label>原因/依据（标注必填项不可为空）<input id="m-reason" /></label>
    ${isRevoke ? `
      <label>撤回类型<select id="m-wkind">
        <option value="OPERATOR_HOLD">OPERATOR_HOLD（允许申请恢复重审 L8→L4）</option>
        <option value="PERMANENT_RECALL">PERMANENT_RECALL（永久召回，不可恢复）</option>
      </select></label>
      <label class="inline"><input type="checkbox" id="m-impact" /> 已知晓撤回影响并确认影响（<code>confirm_impact</code>，撤回必填）</label>` : ""}
    <label class="inline"><input type="checkbox" id="m-confirm" /> 已核对影响并二次确认（敏感操作必填 <code>confirm=true</code>）</label>
    <p class="muted small">不符合状态/权限/资料条件时服务端会明确拒绝且不修改数据；结果可在审计与发布对账中核对。</p>`, async (m) => {
      const body = {
        reason: m.querySelector("#m-reason").value || null,
        confirm: m.querySelector("#m-confirm").checked,
        confirm_impact: isRevoke ? m.querySelector("#m-impact").checked : false,
        withdrawal_kind: isRevoke ? m.querySelector("#m-wkind").value : null,
        expected_version: p.row_version,
      };
      await api(`/api/products/${p.product_id}/actions/${action}`, {
        method: "POST",
        body: JSON.stringify(body),
        headers: { "Idempotency-Key": "ui-" + crypto.randomUUID() },
      });
      await refreshProductsView(p.product_id);
      return `${label} 已提交`;
    });
}

/* ---------------- Identities (W4) ---------------- */

async function renderIdentities(el) {
  const params = state.idFilter ? "?state=" + encodeURIComponent(state.idFilter) : "";
  const data = await api("/api/identities" + params);
  el.innerHTML = `
    <h2 class="page-title">身份复核队列</h2>
    <p class="muted small">低置信度或规范化结果绝不自动确认、绝不自动合并；仅 <code>R3</code> 可在填写依据并二次确认后执行人工确认/驳回/冲突裁决。唯一性约束仅作用于 <code>CONFIRMED</code> 且 <code>active=true</code> 的 (mpn_norm, brand_norm)。</p>
    <div class="panel">
      <div class="row">
        <label>身份状态筛选<select id="id-filter">
          <option value="">全部</option>
          ${["RAW", "PENDING_BRAND", "PENDING_REVIEW", "PENDING_CONFLICT", "CONFIRMED", "INVALID"].map((s) => `<option value="${s}" ${state.idFilter === s ? "selected" : ""}>${s}</option>`).join("")}
        </select></label>
      </div>
      ${data.items.length ? `<div class="table-wrap"><table>
        <thead><tr><th>identity_id</th><th>MPN 原始 → 归一</th><th>Brand 原始 → 归一</th><th>状态</th><th>阶段</th><th>操作</th></tr></thead>
        <tbody>${data.items.map((i) => `<tr>
          <td><code>${esc(i.identity_id)}</code><br/><span class="small muted">${esc(i.product_label || "")}</span></td>
          <td><code>${esc(i.mpn_raw)}</code> → <code>${esc(i.mpn_norm || "—")}</code></td>
          <td>${esc(i.brand_raw || "—")} → ${esc(i.brand_norm || "—")}</td>
          <td>${identityBadge(i.identity_state)}<br/><span class="small muted">${esc(ID_STATE_LABELS[i.identity_state] || "")}（active=${i.active}）</span></td>
          <td>${esc(i.lifecycle_stage || "")}</td>
          <td>
            <button class="btn btn-sm" data-open-prod="${esc(i.product_id)}" type="button">查看产品</button>
            ${hasPerm("identity.confirm") && ["PENDING_REVIEW", "PENDING_CONFLICT"].includes(i.identity_state) ? `<button class="btn btn-sm btn-primary" data-cf="${esc(i.identity_id)}" type="button">确认</button>` : ""}
            ${hasPerm("identity.confirm") && i.identity_state !== "CONFIRMED" ? `<button class="btn btn-sm" data-rj="${esc(i.identity_id)}" type="button">驳回</button>` : ""}
            ${hasPerm("identity.adjudicate") && i.identity_state === "PENDING_CONFLICT" ? `<button class="btn btn-sm" data-adj="${esc(i.identity_id)}" type="button">冲突裁决</button>` : ""}
          </td>
        </tr>`).join("")}</tbody></table></div>` : '<div class="empty-box">当前筛选下没有身份记录（空态）。</div>'}
    </div>`;

  document.getElementById("id-filter").onchange = (ev) => {
    state.idFilter = ev.target.value;
    renderIdentities(el).catch(reportErr);
  };
  el.querySelectorAll("[data-open-prod]").forEach((b) => {
    b.onclick = () => { state.selectedProductId = b.dataset.openProd; navigate("products"); };
  });
  el.querySelectorAll("[data-cf]").forEach((b) => {
    b.onclick = () => openModal("人工确认身份（R3）", `
      <label>确认依据（必填）<input id="m-reason" /></label>
      <label class="inline"><input type="checkbox" id="m-confirm" /> 二次确认（确认后写入 CONFIRMED，若与其他有效 CONFIRMED 撞键将被拒绝且不合并）</label>`, async (m) => {
        await api(`/api/identities/${b.dataset.cf}/confirm`, {
          method: "POST",
          body: JSON.stringify({ reason: m.querySelector("#m-reason").value, confirm: m.querySelector("#m-confirm").checked }),
        });
        await renderIdentities(el);
        return "身份已确认为 CONFIRMED";
      });
  });
  el.querySelectorAll("[data-rj]").forEach((b) => {
    b.onclick = () => openModal("驳回身份（R3）", `
      <label>驳回原因（必填）<input id="m-reason" /></label>
      <label class="inline"><input type="checkbox" id="m-confirm" /> 二次确认</label>`, async (m) => {
        await api(`/api/identities/${b.dataset.rj}/reject`, {
          method: "POST",
          body: JSON.stringify({ reason: m.querySelector("#m-reason").value, confirm: m.querySelector("#m-confirm").checked }),
        });
        await renderIdentities(el);
        return "身份已驳回为 INVALID（非 active）";
      });
  });
  el.querySelectorAll("[data-adj]").forEach((b) => {
    b.onclick = () => openModal("身份冲突人工裁决（R3，不自动合并）", `
      <label>裁决结果<select id="m-dec"><option value="CONFIRM">CONFIRM（确认本条；若撞键会拒绝）</option><option value="INVALIDATE">INVALIDATE（判无效并置为非 active）</option></select></label>
      <label>裁决依据（必填）<input id="m-reason" /></label>
      <label class="inline"><input type="checkbox" id="m-confirm" /> 二次确认</label>`, async (m) => {
        await api(`/api/identities/${b.dataset.adj}/adjudicate`, {
          method: "POST",
          body: JSON.stringify({
            decision: m.querySelector("#m-dec").value,
            reason: m.querySelector("#m-reason").value,
            confirm: m.querySelector("#m-confirm").checked,
          }),
        });
        await renderIdentities(el);
        return "冲突裁决已记录";
      });
  });
}

/* ---------------- Documents (W5) ---------------- */

async function renderDocuments(el) {
  const data = await api("/api/documents");
  const canDoc = hasPerm("doc.manage");
  const canWithdraw = hasPerm("doc.withdraw_mark");
  el.innerHTML = `
    <h2 class="page-title">文档版本与可用状态</h2>
    <p class="muted small">仅管理文档元数据、版本与 SHA-256 指纹及可用状态；本后台不提供 <code>/evidence</code> 或原始证据内容展示。R1 起可按六类结构化产物登记、读取、校验与追溯（见“PDF 产物追溯”页面）。</p>
    ${canDoc ? `
    <div class="panel">
      <h3>登记合成文档元数据</h3>
      <div class="row">
        <label>文档ID<input id="doc-id" placeholder="如 DOC-SYNTH-001" /></label>
        <label>标题<input id="doc-title" /></label>
        <label>版本标识<input id="doc-ver" value="v1" /></label>
      </div>
      <div class="row">
        <label>指纹来源文本（浏览器本地计算 SHA-256，不上传内容）<input id="doc-seed" value="synthetic datasheet content v1" style="width:340px" /></label>
        <button id="btn-calc-fp" class="btn btn-sm" type="button">计算指纹</button>
      </div>
      <div class="row"><label>file_sha256（64位hex）<input id="doc-sha" style="width:420px" /></label></div>
      <label class="inline"><input type="checkbox" id="doc-valid" checked /> 直接登记为 VALID（用于本地完整性验证）</label>
      <div class="row right"><button id="btn-reg-doc" class="btn btn-primary" type="button">登记文档</button></div>
    </div>` : ""}
    <div class="panel">
      <h3>已登记文档（${data.total}）</h3>
      ${data.items.length ? data.items.map((d) => `
        <div class="panel" style="background:#fbfcfe">
          <strong>${esc(d.title)}</strong> · <code>${esc(d.document_id)}</code> · 来源 ${esc(d.source_type)}
          <table style="margin-top:8px">
            <thead><tr><th>版本</th><th>version_id</th><th>SHA-256</th><th>状态</th><th>产物追溯</th>${canDoc || canWithdraw ? "<th>状态流转</th>" : ""}</tr></thead>
            <tbody>${d.versions.map((v) => `<tr>
              <td>${esc(v.document_version)}${d.current_version_id === v.version_id ? "（当前）" : ""}</td>
              <td><code>${esc(v.version_id)}</code></td>
              <td><code>${esc(v.file_sha256.slice(0, 16))}…</code></td>
              <td><span class="badge ${v.version_state === "VALID" ? "badge-ok" : v.version_state === "VALID" ? "" : "badge-id"}">${esc(v.version_state)}</span></td>
              <td><button class="btn btn-sm" data-art-doc="${esc(d.document_id)}" data-art-ver="${esc(v.version_id)}" type="button">查看产物</button></td>
              ${canDoc || canWithdraw ? `<td class="row">
                ${canDoc && v.version_state === "REGISTERED" ? `<button class="btn btn-sm" data-vs="VALID" data-doc="${esc(d.document_id)}" data-ver="${esc(v.version_id)}" type="button">置为 VALID</button>` : ""}
                ${canDoc && ["REGISTERED", "VALID"].includes(v.version_state) ? `<button class="btn btn-sm" data-vs="INVALIDATED" data-doc="${esc(d.document_id)}" data-ver="${esc(v.version_id)}" type="button">标记失效</button>` : ""}
                ${canWithdraw && ["VALID", "SUPERSEDED"].includes(v.version_state) ? `<button class="btn btn-sm" data-vs="WITHDRAWN" data-doc="${esc(d.document_id)}" data-ver="${esc(v.version_id)}" type="button">撤回标记</button>` : ""}
              </td>` : ""}
            </tr>`).join("")}</tbody>
          </table>
          ${canDoc ? `<div class="row" style="margin-top:8px">
            <input placeholder="新版本号" data-nv="${esc(d.document_id)}" style="width:120px" />
            <input placeholder="合成内容种子（用于算SHA-256）" data-ns="${esc(d.document_id)}" style="width:260px" />
            <label class="inline"><input type="checkbox" data-nvalid="${esc(d.document_id)}" checked /> VALID</label>
            <button class="btn btn-sm" data-add-ver="${esc(d.document_id)}" type="button">追加版本</button>
          </div>` : ""}
        </div>`).join("") : '<div class="empty-box">尚未登记文档（空态）。</div>'}
    </div>`;

  const calcBtn = document.getElementById("btn-calc-fp");
  if (calcBtn) {
    calcBtn.onclick = async () => {
      document.getElementById("doc-sha").value = await sha256Hex(document.getElementById("doc-seed").value);
    };
    document.getElementById("doc-sha").value = await sha256Hex(document.getElementById("doc-seed").value);
    document.getElementById("btn-reg-doc").onclick = async () => {
      try {
        const res = await api("/api/documents", {
          method: "POST",
          body: JSON.stringify({
            document_id: document.getElementById("doc-id").value.trim(),
            title: document.getElementById("doc-title").value.trim(),
            source_type: "DATASHEET_SYNTHETIC",
            document_version: document.getElementById("doc-ver").value.trim(),
            file_sha256: document.getElementById("doc-sha").value.trim(),
            make_valid: document.getElementById("doc-valid").checked,
          }),
        });
        if (res.duplicate_fingerprint_documents && res.duplicate_fingerprint_documents.length) {
          showToast("提示：发现相同文件指纹的其他文档：" + res.duplicate_fingerprint_documents.join(", "), "business");
        } else {
          showToast("文档元数据已登记", "ok");
        }
        renderDocuments(el).catch(reportErr);
      } catch (err) { reportErr(err); }
    };
  }
  el.querySelectorAll("[data-art-doc]").forEach((b) => {
    b.onclick = () => {
      state.selectedArtifactDocId = b.dataset.artDoc;
      state.selectedArtifactVersionId = b.dataset.artVer;
      navigate("artifacts");
    };
  });
  el.querySelectorAll("[data-vs]").forEach((b) => {
    b.onclick = () => {
      const needsReason = b.dataset.vs !== "VALID";
      openModal(`文档版本状态流转 → ${b.dataset.vs}`, `<label>原因${needsReason ? "（必填）" : "（可选）"}<input id="m-reason" /></label>`, async (m) => {
        await api(`/api/documents/${encodeURIComponent(b.dataset.doc)}/versions/${b.dataset.ver}/state`, {
          method: "POST",
          body: JSON.stringify({ target_state: b.dataset.vs, reason: m.querySelector("#m-reason").value || null }),
        });
        await renderDocuments(el);
        return "文档版本状态已更新";
      });
    };
  });
  el.querySelectorAll("[data-add-ver]").forEach((b) => {
    b.onclick = async () => {
      try {
        const did = b.dataset.addVer;
        const ver = el.querySelector(`[data-nv="${did}"]`).value.trim();
        const seed = el.querySelector(`[data-ns="${did}"]`).value;
        const makeValid = el.querySelector(`[data-nvalid="${did}"]`).checked;
        await api(`/api/documents/${encodeURIComponent(did)}/versions`, {
          method: "POST",
          body: JSON.stringify({ document_version: ver, file_sha256: await sha256Hex(seed), make_valid: makeValid, supersede_previous: false }),
        });
        showToast("新版本已追加（不自动替换旧版可用状态）", "ok");
        renderDocuments(el).catch(reportErr);
      } catch (err) { reportErr(err); }
    };
  });
}

/* ---------------- PDF Artifacts / Stage B-1 trace (R1) ---------------- */

async function downloadArtifact(url) {
  const headers = {};
  if (state.token) headers["Authorization"] = "Bearer " + state.token;
  const res = await fetch(url, { headers });
  if (!res.ok) {
    let body = null;
    try { body = await res.json(); } catch (_) { body = null; }
    const e = formatErrorEnvelope(body, res.status);
    const err = new Error(e.msg);
    err.kind = e.cat;
    throw err;
  }
  const blob = await res.blob();
  const cd = res.headers.get("Content-Disposition") || "";
  let filename = "artifact.bin";
  const m = /filename\*=UTF-8''([^;]+)/.exec(cd) || /filename="([^"]+)"/.exec(cd);
  if (m) { try { filename = decodeURIComponent(m[1]); } catch (_) { filename = m[1]; } }
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

async function uploadSourcePdf(documentId, versionId, file) {
  const buf = await file.arrayBuffer();
  const headers = { "Authorization": "Bearer " + state.token, "Content-Type": "application/pdf" };
  const url = `/api/documents/${encodeURIComponent(documentId)}/versions/${encodeURIComponent(versionId)}/source-pdf?filename=${encodeURIComponent(file.name || "source.pdf")}`;
  const res = await fetch(url, { method: "POST", headers, body: buf });
  let body = null;
  try { body = await res.json(); } catch (_) { body = null; }
  if (!res.ok) {
    const e = formatErrorEnvelope(body, res.status);
    const err = new Error(e.msg); err.kind = e.cat; err.code = e.code; throw err;
  }
  return body;
}

async function openArtifactInline(artifactPathBase, pageNumber) {
  const headers = {};
  if (state.token) headers["Authorization"] = "Bearer " + state.token;
  const res = await fetch(artifactPathBase + (artifactPathBase.includes("?") ? "&" : "?") + "inline=1", { headers });
  if (!res.ok) {
    let body = null; try { body = await res.json(); } catch (_) {}
    const e = formatErrorEnvelope(body, res.status);
    const err = new Error(e.msg); err.kind = e.cat; throw err;
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const anchor = pageNumber ? `#page=${encodeURIComponent(pageNumber)}` : "";
  const win = window.open(url + anchor, "_blank", "noopener,noreferrer");
  if (!win) {
    const link = document.createElement("a");
    link.href = url + anchor;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    document.body.appendChild(link);
    link.click();
    link.remove();
  }
  setTimeout(() => URL.revokeObjectURL(url), 60000);
}

async function renderArtifacts(el) {
  const docs = await api("/api/documents");
  const canDoc = hasPerm("doc.manage");
  const canImport = hasPerm("config.manage") || hasPerm("doc.manage");
  const entries = [];
  for (const d of docs.items) {
    for (const v of d.versions) {
      entries.push({ doc: d, ver: v });
    }
  }
  let selected = entries.find((e) => e.doc.document_id === state.selectedArtifactDocId && e.ver.version_id === state.selectedArtifactVersionId);
  if (!selected && entries.length) {
    selected = entries.find((e) => e.doc.document_id === state.selectedArtifactDocId) || entries[0];
    state.selectedArtifactDocId = selected.doc.document_id;
    state.selectedArtifactVersionId = selected.ver.version_id;
  }
  let detail = null;
  if (selected) {
    try {
      detail = await api(`/api/documents/${encodeURIComponent(selected.doc.document_id)}/versions/${encodeURIComponent(selected.ver.version_id)}/artifacts`);
    } catch (err) {
      detail = null;
      showToast("产物详情加载失败：" + err.message, err.kind || "business");
    }
  }

  const typeBadge = (t) => {
    const colors = { SOURCE_PDF: "badge-env", DERIVED_PDF: "badge-stage", PARSE_JSON: "badge-stage", PARSE_PARQUET: "badge-stage", QC_REPORT: "badge-id-ok", RUN_MANIFEST: "badge-id" };
    return `<span class="badge ${colors[t] || "badge-stage"}">${esc(t)}</span>`;
  };

  el.innerHTML = `
    <h2 class="page-title">PDF 产物追溯（R1 六类结构化产物）</h2>
    <p class="muted small">登记、存储、读取、校验与追溯六类产物：<code>SOURCE_PDF</code>、<code>DERIVED_PDF</code>、<code>PARSE_JSON</code>、<code>PARSE_PARQUET</code>、<code>QC_REPORT</code>、<code>RUN_MANIFEST</code>。API 不返回存储定位或绝对来源路径；<code>DERIVED_PDF</code> 在 Stage B-1 固定包未产生时仅登记 <code>NOT_PRODUCED_BY_STAGE_B1</code> 状态，不伪造文件、不新增 PDF 转换步骤。</p>
    ${canImport ? `
    <div class="panel">
      <h3>接入固定 Stage B-1 输出包（仅本工单批准目录，R1/R2）</h3>
      <div class="row">
        <label>run_id<input id="sb1-run" value="b1-20261227T014629-048ccb" style="width:260px" /></label>
        <label>document_id（可选）<input id="sb1-doc" placeholder="留空使用默认值" /></label>
        <label>version<input id="sb1-ver" value="v1" style="width:90px" /></label>
        <button id="btn-sb1-import" class="btn btn-primary" type="button">导入并登记</button>
      </div>
      <p class="muted small">只读校验固定包全部物理文件与 SHA-256；V101 样本性质固定为 <code>TEST_FIXTURE_UNVERIFIED_PROVENANCE</code>；保留 <code>PASS_WITH_WARNINGS</code> 与边界披露。</p>
    </div>` : ""}
    <div class="panel">
      <h3>选择文档版本</h3>
      ${entries.length ? `<div class="row">
        <select id="art-select" style="max-width:720px">
          ${entries.map((e) => `<option value="${esc(e.doc.document_id)}@@${esc(e.ver.version_id)}" ${selected && e.doc.document_id === selected.doc.document_id && e.ver.version_id === selected.ver.version_id ? "selected" : ""}>${esc(e.doc.document_id)} / ${esc(e.ver.document_version)} · ${esc(e.ver.version_id)} · ${esc(e.doc.data_origin || "")}</option>`).join("")}
        </select>
      </div>` : '<div class="empty-box">尚未登记文档版本（空态）。可先导入固定 Stage B-1 包。</div>'}
    </div>
    ${detail ? `
    <div class="panel">
      <h3>文档来源与数据性质</h3>
      <div class="small">文档：<strong>${esc(detail.document.title)}</strong> · <code>${esc(detail.document.document_id)}</code> · 来源类型 ${esc(detail.document.source_type)}</div>
      <div class="small" style="margin-top:6px">数据性质：<span class="badge ${detail.document.data_origin === "TEST_FIXTURE_UNVERIFIED_PROVENANCE" ? "badge-id" : detail.document.data_origin === "SYNTHETIC_TEST_DATA" ? "badge-ok" : "badge-bad"}">${esc(detail.document.data_origin)}</span></div>
      ${detail.document.synthetic_notice ? `<p class="muted small">来源状态说明：${esc(detail.document.synthetic_notice)}</p>` : ""}
      <div class="small">版本：${esc(detail.version.document_version)} · <code>${esc(detail.version.version_id)}</code> · 状态 ${esc(detail.version.version_state)} · parse_status=${esc(detail.version.parse_status)} · qc_status=${esc(detail.version.qc_status || "—")} · evidence_count=${esc(detail.version.evidence_count ?? "—")}</div>
    </div>
    <div class="panel">
      <h3>Parser Run 与边界披露</h3>
      ${detail.parser_runs.length ? detail.parser_runs.map((r) => `
        <div class="small" style="margin-bottom:10px">
          <div>parser_run_id <code>${esc(r.parser_run_id)}</code> · 状态 <strong>${esc(r.run_status)}</strong> · QC <strong>${esc(r.qc_status || "—")}</strong> · parser_version ${esc(r.parser_version || "—")} · commit <code>${esc((r.parser_implementation_commit || "").slice(0, 12))}…</code></div>
          <div>页 ${esc(r.page_count)} · 表 ${esc(r.table_count)} · Candidate ${esc(r.candidate_count)} · Evidence ${esc(r.evidence_count)} · 隔离参数 ${esc(r.quarantined_parameter_count)} · 正式参数 ${esc(r.formal_parameter_count)}</div>
          <div>run_manifest_sha256 <code>${esc(r.run_manifest_sha256 || "—")}</code></div>
          ${r.warnings && r.warnings.length ? `<pre>warnings（原样保留，不改写为无警告通过）：${esc(JSON.stringify(r.warnings, null, 2))}</pre>` : ""}
        </div>`).join("") : '<div class="muted small">该版本暂无 Parser Run 记录。</div>'}
      ${detail.summary.stage_b1_qc_disclosure ? `<p class="muted small">${esc(detail.summary.stage_b1_qc_disclosure)}</p>` : ""}
      <div class="small">资产汇总：REGISTERED ${detail.summary.registered_count} · NOT_PRODUCED ${detail.summary.not_produced_count} · 总行 ${detail.summary.total_rows} · DERIVED_PDF：<span class="badge ${detail.summary.derived_pdf_status === "NOT_PRODUCED_BY_STAGE_B1" ? "badge-id" : "badge-ok"}">${esc(detail.summary.derived_pdf_status)}</span></div>
    </div>
    ${canDoc ? `
    <div class="panel">
      <h3>上传 SOURCE_PDF（原始字节，R2）</h3>
      <div class="row">
        <input id="art-src-file" type="file" accept="application/pdf,.pdf" />
        <button id="btn-upload-src" class="btn" type="button">上传并登记</button>
      </div>
      <p class="muted small">仅接受内容哈希与本版本 <code>file_sha256</code> 一致的 PDF；校验 <code>%PDF-</code> 与 <code>%%EOF</code>；拒绝覆盖或重复登记；失败时仅清理本次创建文件。</p>
    </div>` : ""}
    <div class="panel">
      <h3>已登记产物（${detail.artifacts.length} 行，其中 REGISTERED ${detail.summary.registered_count}）</h3>
      <div class="table-wrap"><table>
        <thead><tr><th>类型 / 状态</th><th>file_id / artifact_id</th><th>来源相对路径 / 原文件名</th><th>SHA-256 / 大小 / 行数</th><th>校验 / 读取</th></tr></thead>
        <tbody>${detail.artifacts.map((a) => `<tr>
          <td>${typeBadge(a.artifact_type)}<br/><span class="badge ${a.artifact_status === "REGISTERED" ? "badge-ok" : "badge-id"}">${esc(a.artifact_status)}</span>${a.source_artifact_id ? `<div class="small muted">source_artifact_id: <code>${esc(a.source_artifact_id)}</code></div>` : ""}</td>
          <td><code>${esc(a.file_id || "—")}</code><br/><span class="small muted"><code>${esc(a.artifact_id)}</code></span></td>
          <td>${esc(a.source_relpath || "—")}<br/><span class="small muted">${esc(a.original_filename || "—")}</span></td>
          <td><code class="small" title="${esc(a.file_sha256 || "")}">${a.file_sha256 ? esc(a.file_sha256.slice(0, 20)) + "…" : "—"}</code><br/><span class="small">${a.file_size_bytes === null ? "—" : esc(a.file_size_bytes) + " bytes"}${a.record_count !== null ? " · rows=" + esc(a.record_count) : ""}${a.schema_version ? " · " + esc(a.schema_version) : ""}</span></td>
          <td class="row">
            ${a.artifact_status === "REGISTERED" ? `
              <button class="btn btn-sm" data-verify-art="${esc(a.artifact_id)}" type="button">校验</button>
              <button class="btn btn-sm" data-view-art="${esc(a.artifact_id)}" data-media="${esc(a.media_type || "")}" type="button">读取</button>
              <button class="btn btn-sm" data-download-art="${esc(a.download_url || "")}" type="button">下载</button>` : `<span class="small muted">${esc(a.not_produced_reason || "未产生")}</span>`}
          </td>
        </tr>`).join("")}</tbody>
      </table></div>
      <pre id="artifact-preview" class="hidden" style="white-space:pre-wrap;max-height:360px;overflow:auto"></pre>
    </div>
    <div class="panel">
      <h3>追溯视图 v_artifact_trace（${detail.trace.length} 行）</h3>
      <div class="table-wrap"><table>
        <thead><tr><th>document / version</th><th>data_origin</th><th>parser_run / qc</th><th>artifact_type / status</th><th>file_id / source_relpath</th></tr></thead>
        <tbody>${detail.trace.map((t) => `<tr>
          <td><code>${esc(t.document_id)}</code><br/><code>${esc(t.version_id)}</code></td>
          <td>${esc(t.data_origin)}</td>
          <td>${esc(t.parser_run_id || "—")}<br/>${esc(t.qc_status || "—")}</td>
          <td>${esc(t.artifact_type)} / ${esc(t.artifact_status)}</td>
          <td><code>${esc(t.file_id || "—")}</code><br/><span class="small">${esc(t.source_relpath || "—")}</span></td>
        </tr>`).join("")}</tbody>
      </table></div>
    </div>` : ""}`;

  const importBtn = document.getElementById("btn-sb1-import");
  if (importBtn) {
    importBtn.onclick = async () => {
      try {
        const body = { run_id: document.getElementById("sb1-run").value.trim(), document_version: document.getElementById("sb1-ver").value.trim() || "v1" };
        const docId = document.getElementById("sb1-doc").value.trim();
        if (docId) body.document_id = docId;
        const res = await api("/api/admin/stage-b1/import", { method: "POST", body: JSON.stringify(body) });
        state.selectedArtifactDocId = res.document.document_id;
        state.selectedArtifactVersionId = res.version.version_id;
        showToast(`已登记 ${res.summary.registered_count} 个 REGISTERED 产物 + DERIVED_PDF ${res.summary.derived_pdf_status}`, "ok");
        await renderArtifacts(el);
      } catch (err) { reportErr(err); }
    };
  }
  const sel = document.getElementById("art-select");
  if (sel) {
    sel.onchange = () => {
      const [docId, verId] = sel.value.split("@@");
      state.selectedArtifactDocId = docId;
      state.selectedArtifactVersionId = verId;
      renderArtifacts(el).catch(reportErr);
    };
  }
  const uploadBtn = document.getElementById("btn-upload-src");
  if (uploadBtn && selected) {
    uploadBtn.onclick = async () => {
      const input = document.getElementById("art-src-file");
      const file = input.files && input.files[0];
      if (!file) { showToast("请选择源 PDF 文件", "business"); return; }
      try {
        const res = await uploadSourcePdf(selected.doc.document_id, selected.ver.version_id, file);
        showToast(`SOURCE_PDF 已登记并校验：${res.verified ? "VERIFIED" : res.status}`, "ok");
        await renderArtifacts(el);
      } catch (err) { reportErr(err); }
    };
  }
  const preview = document.getElementById("artifact-preview");
  el.querySelectorAll("[data-verify-art]").forEach((b) => {
    b.onclick = async () => {
      try {
        const r = await api(`/api/artifacts/${encodeURIComponent(b.dataset.verifyArt)}/verify`);
        showToast(`校验结果：${r.status}${r.actual_sha256 ? " · actual " + r.actual_sha256.slice(0, 16) + "…" : ""}`, r.verified ? "ok" : "business");
        if (preview) { preview.classList.remove("hidden"); preview.textContent = JSON.stringify(r, null, 2); }
      } catch (err) { reportErr(err); }
    };
  });
  el.querySelectorAll("[data-download-art]").forEach((b) => {
    b.onclick = async () => {
      try { if (b.dataset.downloadArt) await downloadArtifact(b.dataset.downloadArt); } catch (err) { reportErr(err); }
    };
  });
  el.querySelectorAll("[data-view-art]").forEach((b) => {
    b.onclick = async () => {
      try {
        const headers = { "Authorization": "Bearer " + state.token };
        const res = await fetch(`/api/artifacts/${encodeURIComponent(b.dataset.viewArt)}/content`, { headers });
        if (!res.ok) {
          let body = null; try { body = await res.json(); } catch (_) {}
          const e = formatErrorEnvelope(body, res.status);
          const err = new Error(e.msg); err.kind = e.cat; throw err;
        }
        if ((b.dataset.media || "").includes("json")) {
          const text = await res.text();
          if (preview) {
            preview.classList.remove("hidden");
            preview.textContent = text.length > 20000 ? text.slice(0, 20000) + "\n…（仅预览前 20000 字符；完整内容请下载）" : text;
          }
          showToast("已读取并校验 JSON 产物（仅本地预览）", "ok");
        } else {
          showToast("二进制产物已通过读取校验；请使用“下载”保存原始文件", "ok");
        }
      } catch (err) { reportErr(err); }
    };
  });
}

/* ---------------- WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01 ---------------- */

function fmtTime(v) {
  if (!v) return "—";
  try { return new Date(v).toLocaleString(); } catch (_) { return String(v); }
}

function reviewStatusBadge(status) {
  const cls = status === "CONFIRMED" ? "badge-ok" : status === "REJECTED" ? "badge-bad" : status === "DEFERRED" ? "badge-id" : "badge-stage";
  return `<span class="badge ${cls}">${esc(status || "PENDING")}</span>`;
}

function renderReviewBox(targetType, targetId, expectedRevision, latest) {
  if (!hasPerm("review.act")) return "";
  return `
    <div class="row" data-review-box style="margin-top:6px;flex-wrap:wrap">
      <select data-review-decision>
        <option value="CONFIRMED">CONFIRMED（仅记录确认，不自动发布）</option>
        <option value="REJECTED">REJECTED（保留原始候选）</option>
        <option value="DEFERRED">DEFERRED（暂缓待处理）</option>
      </select>
      <input data-review-note placeholder="审核备注（可选）" style="min-width:220px" />
      <button class="btn btn-sm btn-primary" type="button" data-submit-review
        data-target-type="${esc(targetType)}" data-target-id="${esc(targetId)}"
        data-expected-revision="${esc(expectedRevision)}">提交审核（rev ${esc(expectedRevision)} → ${Number(expectedRevision) + 1}）</button>
      ${latest ? `<span class="small muted">当前最新：${esc(latest.decision)} · rev ${esc(latest.revision)} · ${esc(latest.reviewed_by_name)}</span>` : '<span class="small muted">尚未审核</span>'}
    </div>`;
}

async function renderParserRuns(el) {
  const docs = await api("/api/documents");
  const canManage = hasPerm("doc.manage");
  const canStart = hasPerm("parser.run.start");
  const canReview = hasPerm("review.act");
  const entries = [];
  for (const d of docs.items) for (const v of d.versions) entries.push({ doc: d, ver: v });
  let selected = entries.find((e) => e.doc.document_id === state.selectedParserDocId && e.ver.version_id === state.selectedParserVersionId);
  if (!selected && entries.length) {
    selected = entries.find((e) => e.doc.document_id === state.selectedParserDocId) || entries[0];
    state.selectedParserDocId = selected.doc.document_id;
    state.selectedParserVersionId = selected.ver.version_id;
  }
  const statusBadge = (s) => {
    const cls = s === "COMPLETED" ? "badge-ok" : s === "FAILED" ? "badge-bad" : s === "RUNNING" ? "badge-id" : "badge-stage";
    return `<span class="badge ${cls}">${esc(s)}</span>`;
  };
  let runsData = null;
  try {
    const q = new URLSearchParams();
    if (selected) q.set("version_id", selected.ver.version_id);
    if (state.parserStatusFilter) q.set("status", state.parserStatusFilter);
    runsData = await api("/api/parser-runs" + (q.toString() ? "?" + q.toString() : ""));
  } catch (err) { reportErr(err); runsData = { items: [], total: 0 }; }
  const runs = runsData.items || [];
  let selectedRunId = state.selectedParserRunId;
  if (!runs.some((r) => r.parser_run_id === selectedRunId)) selectedRunId = runs.length ? runs[0].parser_run_id : "";
  state.selectedParserRunId = selectedRunId;

  let detail = null, results = null, reviews = null, loadErr = null;
  if (selectedRunId) {
    try {
      const rid = encodeURIComponent(selectedRunId);
      [detail, results, reviews] = await Promise.all([
        api(`/api/parser-runs/${rid}`),
        api(`/api/parser-runs/${rid}/results`),
        api(`/api/parser-runs/${rid}/reviews`),
      ]);
    } catch (err) { loadErr = err.message; reportErr(err); }
  }

  const run = detail ? detail.parser_run : null;
  const stageRows = run && run.stage_statuses && Object.keys(run.stage_statuses).length ? Object.entries(run.stage_statuses).map(([name, st]) => `
    <tr>
      <td><code>${esc(name)}</code></td>
      <td>${statusBadge(st.status || "UNKNOWN")}</td>
      <td class="small">${esc(fmtTime(st.started_at))} → ${esc(fmtTime(st.finished_at))}</td>
      <td class="small">${esc(st.detail || "—")}</td>
      <td class="small">${st.error ? `<code>${esc(JSON.stringify(st.error))}</code>` : "—"}</td>
    </tr>`).join("") : `<tr><td colspan="5" class="muted small">${run && run.is_active ? "解析器 CLI 同步执行中，完成后按真实 run_manifest.json 写入各阶段状态。" : "尚无阶段状态记录（失败前未生成可校验 Manifest）。"}</td></tr>`;

  const paramsHtml = results && results.parameters && results.parameters.length ? results.parameters.map((p) => {
    const evHtml = p.evidence && p.evidence.length ? p.evidence.map((ev) => {
      if (!ev.available) return `<div class="small" style="margin:6px 0"><code>${esc(ev.evidence_id)}</code>：${esc(ev.location_note || "Evidence 缺失")}</div>`;
      const linksHtml = (ev.links || []).map((l) => `
        <div class="small">candidate <code>${esc(l.candidate_id)}</code> · raw=${esc(l.raw_text || "—")} · normalized=${esc(l.normalized_value ?? "—")} ${esc(l.unit || "")} · role=${esc(l.column_role || "—")} · type=${esc(l.candidate_type || "—")} · reconstruction=${esc(l.reconstruction_status || "—")}</div>`).join("");
      return `
        <div style="border-top:1px dashed #ddd;padding:6px 0">
          <div class="small"><strong><code>${esc(ev.evidence_id)}</code></strong> · page=${esc(ev.page_number ?? "不可用")} · table=${esc(ev.table_id ?? "不可用")} · row=${esc(ev.row_id ?? "不可用")} · cell=${esc(ev.cell_id ?? "不可用")}</div>
          <div class="small">bbox=${esc(ev.bbox ? JSON.stringify(ev.bbox) : "不可用")} · raw_text=${esc(ev.raw_text ?? "—")} · confidence=${esc(ev.confidence_available ? ev.confidence : "解析器未提供")} · quality=${esc(ev.quality ?? "解析器未提供")}</div>
          ${linksHtml}
          <div class="row" style="margin-top:4px">
            ${ev.source_pdf_artifact_id ? `<button class="btn btn-sm" type="button" data-open-art="/api/artifacts/${esc(ev.source_pdf_artifact_id)}/content" data-page="${esc(ev.page_number ?? "")}">打开原始 PDF${ev.page_number ? " 第 " + esc(ev.page_number) + " 页" : ""}</button>` : '<span class="small muted">原始 PDF 不可用</span>'}
            ${reviewStatusBadge(ev.review_status)}
            <span class="small muted">rev ${esc(ev.review_revision ?? 0)}</span>
          </div>
          ${ev.latest_review ? `<div class="small muted">最新 Evidence 审核：${esc(ev.latest_review.decision)} · ${esc(ev.latest_review.reviewed_by_name)} · ${esc(fmtTime(ev.latest_review.reviewed_at))}${ev.latest_review.review_note ? " · 备注：" + esc(ev.latest_review.review_note) : ""}</div>` : ""}
          ${renderReviewBox("EVIDENCE", ev.evidence_id, ev.review_revision || 0, ev.latest_review)}
        </div>`;
    }).join("") : '<div class="small muted">该参数没有 Evidence 引用</div>';
    return `
      <div class="panel" style="margin-bottom:10px">
        <div class="row" style="justify-content:space-between;align-items:flex-start;flex-wrap:wrap">
          <div>
            <strong>${esc(p.name || p.parameter_id)}</strong>
            <span class="small muted"> · <code>${esc(p.parameter_id)}</code> · category=${esc(p.category || "—")} · applicable_mpn=${esc(p.applicable_mpn || "—")} · package=${esc(p.package || "—")}</span>
            <div class="small">候选值：<strong>${esc(p.value ?? "—")}</strong> ${esc(p.unit || "")} · min/typ/max=${esc(p.min ?? "—")}/${esc(p.typ ?? "—")}/${esc(p.max ?? "—")} · verification=${esc(p.verification_status || "—")}</div>
            <div class="small">来源页码=${esc(p.source_page_number ?? "不可用")} · table_id=${esc(p.table_id ?? "不可用")} · Evidence 引用=${esc((p.evidence_ids || []).join(", ") || "无")}</div>
            ${p.unresolved_reason ? `<div class="small muted">unresolved_reason：${esc(p.unresolved_reason)}</div>` : ""}
          </div>
          <div class="right">
            ${reviewStatusBadge(p.review_status)}
            <div class="small muted">rev ${esc(p.review_revision || 0)}</div>
          </div>
        </div>
        <details style="margin-top:6px"><summary>Evidence 详情（${p.evidence ? p.evidence.length : 0}）</summary>${evHtml}</details>
        ${p.latest_review ? `<div class="small muted" style="margin-top:6px">最新参数审核：${esc(p.latest_review.decision)} · ${esc(p.latest_review.reviewed_by_name)} · ${esc(fmtTime(p.latest_review.reviewed_at))}${p.latest_review.review_note ? " · 备注：" + esc(p.latest_review.review_note) : ""}</div>` : ""}
        ${renderReviewBox("CANDIDATE_PARAMETER", p.parameter_id, p.review_revision || 0, p.latest_review)}
      </div>`;
  }).join("") : '<div class="empty-box">当前 Run 没有可展示的隔离候选参数（可能尚未执行到 domain 阶段，或产物不可用）。</div>';

  const artifactsHtml = detail && detail.artifacts && detail.artifacts.length ? `
    <div class="table-wrap"><table>
      <thead><tr><th>类型 / 状态</th><th>来源路径 / 文件</th><th>SHA-256 / 大小 / 行数</th><th>操作</th></tr></thead>
      <tbody>${detail.artifacts.map((a) => `<tr>
        <td><span class="badge badge-stage">${esc(a.artifact_type)}</span><br/><span class="badge ${a.artifact_status === "REGISTERED" ? "badge-ok" : "badge-id"}">${esc(a.artifact_status)}</span></td>
        <td>${esc(a.source_relpath || "—")}<br/><span class="small muted">${esc(a.file_id || "—")}</span></td>
        <td><code class="small" title="${esc(a.file_sha256 || "")}">${a.file_sha256 ? esc(a.file_sha256.slice(0, 20)) + "…" : "—"}</code><br/><span class="small">${a.file_size_bytes === null ? "—" : esc(a.file_size_bytes) + " bytes"}${a.record_count !== null ? " · rows=" + esc(a.record_count) : ""}</span></td>
        <td class="row">
          ${a.artifact_status === "REGISTERED" ? `
            <button class="btn btn-sm" type="button" data-verify-art="${esc(a.artifact_id)}">校验</button>
            <button class="btn btn-sm" type="button" data-open-art="/api/artifacts/${esc(a.artifact_id)}/content">读取/打开</button>
            <button class="btn btn-sm" type="button" data-download-art="${esc(a.download_url || "")}">下载</button>` : `<span class="small muted">${esc(a.not_produced_reason || "未产生")}</span>`}
        </td>
      </tr>`).join("")}</tbody>
    </table></div>
    <pre id="parser-artifact-preview" class="hidden" style="white-space:pre-wrap;max-height:320px;overflow:auto"></pre>` : '<div class="muted small">该 Run 暂无已登记产物。</div>';

  const reviewsHtml = reviews && reviews.items && reviews.items.length ? `
    <div class="table-wrap"><table>
      <thead><tr><th>时间 / 审核人</th><th>对象</th><th>决定 / 版本</th><th>备注 / 替代关系</th></tr></thead>
      <tbody>${reviews.items.map((r) => `<tr>
        <td class="small">${esc(fmtTime(r.reviewed_at))}<br/>${esc(r.reviewed_by_name)} <code>${esc(r.reviewed_by)}</code></td>
        <td class="small">${esc(r.target_type)}<br/><code>${esc(r.target_id)}</code></td>
        <td>${reviewStatusBadge(r.decision)}<br/><span class="small">rev ${esc(r.revision)} ${r.is_current ? "· current" : "· superseded"}</span></td>
        <td class="small">${esc(r.review_note || "—")}<br/><span class="muted">supersedes: ${esc(r.supersedes_review_id || "—")} · auto_published=${esc(r.auto_published)}</span></td>
      </tr>`).join("")}</tbody>
    </table></div>` : '<div class="muted small">尚无人工审核记录。</div>';

  el.innerHTML = `
    <h2 class="page-title">解析任务与人工审核（真实单 PDF Parser Run）</h2>
    <p class="muted small">从已登记并校验通过的 <code>SOURCE_PDF</code> 启动现有 <code>icpdf-extractor</code> Stage B-1 真实 CLI；HTTP 请求只创建 QUEUED 任务，后台独立线程执行并校验 Manifest、逐文件自动登记产物。状态、QC 警告、候选参数和审核记录均来自真实执行结果与 PostgreSQL，不使用 Mock 数据。现有同步 CLI 不支持安全取消，因此不实现也不伪造 <code>CANCELLED</code>。审核仅追加记录，<strong>不自动发布正式参数</strong>。</p>
    <div class="panel">
      <h3>1. 选择文档版本与上传 SOURCE_PDF</h3>
      ${entries.length ? `
        <div class="row">
          <select id="pr-version-select" style="max-width:820px">
            ${entries.map((e) => `<option value="${esc(e.doc.document_id)}@@${esc(e.ver.version_id)}" ${selected && e.doc.document_id === selected.doc.document_id && e.ver.version_id === selected.ver.version_id ? "selected" : ""}>${esc(e.doc.document_id)} / ${esc(e.ver.document_version)} · ${esc(e.ver.version_id)} · parse=${esc(e.ver.parse_status)} · ${esc(e.doc.data_origin || "")}</option>`).join("")}
          </select>
        </div>
        <div class="small" style="margin-top:6px">文档：<strong>${esc(selected.doc.title)}</strong> · source_type=${esc(selected.doc.source_type)} · data_origin=<span class="badge ${selected.doc.data_origin === "TEST_FIXTURE_UNVERIFIED_PROVENANCE" ? "badge-id" : "badge-ok"}">${esc(selected.doc.data_origin)}</span></div>
        <div class="small">版本：${esc(selected.ver.document_version)} · <code>${esc(selected.ver.version_id)}</code> · state=${esc(selected.ver.version_state)} · parse_status=${esc(selected.ver.parse_status)} · qc_status=${esc(selected.ver.qc_status || "—")} · evidence_count=${esc(selected.ver.evidence_count ?? "—")} · file_sha256=<code class="small">${esc((selected.ver.file_sha256 || "").slice(0, 20))}…</code></div>
        ${selected.doc.synthetic_notice ? `<p class="muted small">来源披露：${esc(selected.doc.synthetic_notice)}</p>` : ""}
        ${canManage ? `
          <div class="row" style="margin-top:8px">
            <input id="pr-source-file" type="file" accept="application/pdf,.pdf" />
            <button id="btn-pr-upload" class="btn" type="button">上传 SOURCE_PDF</button>
          </div>` : ""}
        ${canStart ? `
          <div class="row" style="margin-top:8px">
            <label>requested_mpn <input id="pr-mpn" value="ABC-123" style="width:180px" /></label>
            <button id="btn-pr-start" class="btn btn-primary" type="button">开始解析（真实单 PDF）</button>
            <span class="muted small">同一版本存在 QUEUED/RUNNING 时服务端拒绝重复启动；重试会创建新的 Run ID。</span>
          </div>` : `<p class="muted small">当前角色无启动解析权限（仅 R1/R2 可启动）。</p>`}
      ` : '<div class="empty-box">尚未登记文档版本。请先在“文档与版本”中登记合成样本。</div>'}
    </div>
    ${selected ? `
    <div class="panel">
      <h3>2. 该版本的 Parser Run 列表（${runs.length}）</h3>
      <div class="row">
        <label>状态过滤
          <select id="pr-status-filter">
            ${["", "QUEUED", "RUNNING", "COMPLETED", "FAILED"].map((s) => `<option value="${s}" ${state.parserStatusFilter === s ? "selected" : ""}>${s || "全部"}</option>`).join("")}
          </select>
        </label>
      </div>
      ${runs.length ? `<div class="table-wrap"><table>
        <thead><tr><th>Run / 状态</th><th>MPN / QC</th><th>计数（Candidate / Evidence / 隔离 / 正式）</th><th>时间</th><th>错误</th></tr></thead>
        <tbody>${runs.map((r) => `<tr data-select-run="${esc(r.parser_run_id)}" style="cursor:pointer;${r.parser_run_id === selectedRunId ? "background:#eef5ff" : ""}">
          <td><code>${esc(r.parser_run_id)}</code><br/>${statusBadge(r.run_status)} ${r.is_active ? '<span class="small muted">运行中/排队</span>' : ""}</td>
          <td>${esc(r.requested_mpn || "—")}<br/><span class="small">QC=${esc(r.qc_status || "—")}</span></td>
          <td class="small">${esc(r.candidate_count ?? "—")} / ${esc(r.evidence_count ?? "—")} / ${esc(r.quarantined_parameter_count ?? "—")} / ${esc(r.formal_parameter_count ?? "—")}</td>
          <td class="small">创建 ${esc(fmtTime(r.created_at))}<br/>开始 ${esc(fmtTime(r.started_at))}<br/>结束 ${esc(fmtTime(r.finished_at))}</td>
          <td class="small">${esc(r.error_code || "—")}<br/>${esc(r.error_message || "")}</td>
        </tr>`).join("")}</tbody>
      </table></div>` : '<div class="empty-box">该版本尚无 Parser Run。可点击“开始解析”创建首个真实任务。</div>'}
    </div>` : ""}
    ${selectedRunId ? `
    ${loadErr ? `<div class="empty-box">Run 详情加载失败：${esc(loadErr)}</div>` : detail && run ? `
    <div class="panel">
      <h3>3. Parser Run 详情 <code>${esc(run.parser_run_id)}</code> ${statusBadge(run.run_status)}</h3>
      <div class="small">Document <code>${esc(detail.document.document_id)}</code> · Version <code>${esc(detail.version.version_id)}</code> · MPN ${esc(run.requested_mpn || "—")} · QC <strong>${esc(run.qc_status || "—")}</strong> · failed_stage=${esc(run.failed_stage || "—")}</div>
      <div class="small">parser_version=${esc(run.parser_version || "—")} · implementation_commit=<code>${esc(run.parser_implementation_commit || "—")}</code> · manifest_sha256=<code class="small">${esc(run.run_manifest_sha256 || "—")}</code></div>
      <div class="small">页=${esc(run.page_count ?? "—")} · 表=${esc(run.table_count ?? "—")} · Candidate=${esc(run.candidate_count ?? "—")} · Evidence=${esc(run.evidence_count ?? "—")} · 隔离参数=${esc(run.quarantined_parameter_count ?? "—")} · 正式参数=${esc(run.formal_parameter_count ?? "—")}</div>
      <div class="small">创建 ${esc(fmtTime(run.created_at))} · 开始 ${esc(fmtTime(run.started_at))} · 结束 ${esc(fmtTime(run.finished_at))}</div>
      ${run.error_code ? `<p class="small" style="color:#b00020">错误摘要：<strong>${esc(run.error_code)}</strong> — ${esc(run.error_message || "")}</p>` : ""}
      ${run.warnings && run.warnings.length ? `<p class="small"><strong>QC 警告（原样保留 ${run.warnings.length} 条）：</strong></p><pre style="white-space:pre-wrap;max-height:220px;overflow:auto">${esc(JSON.stringify(run.warnings, null, 2))}</pre>` : '<p class="small muted">Manifest warnings：无</p>'}
      ${run.execution_summary && run.execution_summary.command_display ? `<details><summary>执行记录（脱敏命令参数，不含秘密）</summary><pre style="white-space:pre-wrap">${esc(JSON.stringify(run.execution_summary, null, 2))}</pre></details>` : ""}
      <p class="small muted">${esc(detail.cancellation_disclosure || "")}</p>
      <h4>阶段状态（来自真实 run_manifest.json）</h4>
      <div class="table-wrap"><table>
        <thead><tr><th>阶段</th><th>状态</th><th>开始 → 结束</th><th>detail</th><th>error</th></tr></thead>
        <tbody>${stageRows}</tbody>
      </table></div>
      <h4>产物与验证状态（${detail.artifact_summary.registered_count} REGISTERED / ${detail.artifact_summary.not_produced_count} NOT_PRODUCED）</h4>
      ${artifactsHtml}
    </div>
    ${results ? `
    <div class="panel">
      <h3>4. 解析结果、Evidence 与候选参数</h3>
      <div class="small">状态 <strong>${esc(results.summary.run_status)}</strong> · QC <strong>${esc(results.qc.status || "—")}</strong> · Candidate ${esc(results.summary.candidate_count ?? "—")} · Evidence ${esc(results.summary.evidence_count ?? "—")} · 隔离参数 ${esc(results.summary.quarantined_parameter_count ?? "—")} · 正式参数 ${esc(results.summary.formal_parameter_count ?? "—")}</div>
      <div class="small">可用原始产物：domain_result=${esc(results.results_available.domain_result)} · evidence=${esc(results.results_available.evidence)} · qc_report=${esc(results.results_available.qc_report)} · run_manifest=${esc(results.results_available.run_manifest)} · 当前返回参数 ${esc(results.summary.returned_parameter_count)} 条</div>
      <div class="small">QC 警告（${(results.qc.warnings || []).length} 条）：${(results.qc.warnings || []).length ? `<pre style="white-space:pre-wrap;max-height:180px;overflow:auto">${esc(JSON.stringify(results.qc.warnings, null, 2))}</pre>` : "无"}</div>
      ${results.limitations && results.limitations.length ? `<details><summary>Parser limitations（${results.limitations.length}）</summary><pre style="white-space:pre-wrap">${esc(JSON.stringify(results.limitations, null, 2))}</pre></details>` : ""}
      <p class="muted small">${esc(results.note)}</p>
      <h4>隔离候选参数（${results.parameters.length}）</h4>
      ${paramsHtml}
      ${results.formal_parameters && results.formal_parameters.length ? `<h4>正式参数（${results.formal_parameters.length}，只读展示，本阶段不自动发布）</h4><pre style="white-space:pre-wrap">${esc(JSON.stringify(results.formal_parameters, null, 2))}</pre>` : '<p class="small muted">正式参数：0（本阶段不自动发布）</p>'}
      <h4>产物完整性摘要</h4>
      <div class="small">总计 ${esc(results.artifact_verification_summary.total)} · 校验通过 ${esc(results.artifact_verification_summary.verified)} · 未产生占位 ${esc(results.artifact_verification_summary.not_produced)}</div>
    </div>
    <div class="panel">
      <h3>5. 人工审核历史（${reviews ? reviews.total : 0} 条，追加式）</h3>
      <p class="muted small">确认（CONFIRMED）/ 驳回（REJECTED）/ 暂缓（DEFERRED）只记录审核结论与历史版本；不修改原始候选与 Evidence，不自动发布正式参数。</p>
      ${reviewsHtml}
    </div>` : ""}
    ` : ""}
    ` : ""}`;

  const verSel = document.getElementById("pr-version-select");
  if (verSel) verSel.onchange = () => {
    const [docId, verId] = verSel.value.split("@@");
    state.selectedParserDocId = docId; state.selectedParserVersionId = verId; state.selectedParserRunId = "";
    renderParserRuns(el).catch(reportErr);
  };
  const statusSel = document.getElementById("pr-status-filter");
  if (statusSel) statusSel.onchange = () => {
    state.parserStatusFilter = statusSel.value;
    renderParserRuns(el).catch(reportErr);
  };
  el.querySelectorAll("[data-select-run]").forEach((tr) => tr.onclick = () => {
    state.selectedParserRunId = tr.dataset.selectRun;
    renderParserRuns(el).catch(reportErr);
  });
  const uploadBtn = document.getElementById("btn-pr-upload");
  if (uploadBtn && selected) uploadBtn.onclick = async () => {
    const input = document.getElementById("pr-source-file");
    const file = input && input.files && input.files[0];
    if (!file) { showToast("请选择 SOURCE_PDF 文件", "business"); return; }
    try {
      const res = await uploadSourcePdf(selected.doc.document_id, selected.ver.version_id, file);
      showToast(`SOURCE_PDF 已登记并校验：${res.verified ? "VERIFIED" : res.status}`, "ok");
      await renderParserRuns(el);
    } catch (err) { reportErr(err); }
  };
  const startBtn = document.getElementById("btn-pr-start");
  if (startBtn && selected) startBtn.onclick = async () => {
    startBtn.disabled = true;
    try {
      const body = { requested_mpn: (document.getElementById("pr-mpn").value || "").trim() || "UNSPECIFIED" };
      const res = await api(`/api/documents/${encodeURIComponent(selected.doc.document_id)}/versions/${encodeURIComponent(selected.ver.version_id)}/parser-runs`, { method: "POST", body: JSON.stringify(body) });
      state.selectedParserRunId = res.parser_run.parser_run_id;
      showToast("Parser Run 已创建（QUEUED），后台执行真实解析", "ok");
      await renderParserRuns(el);
    } catch (err) { reportErr(err); startBtn.disabled = false; }
  };
  el.querySelectorAll("[data-open-art]").forEach((b) => b.onclick = async () => {
    try { await openArtifactInline(b.dataset.openArt, b.dataset.page ? Number(b.dataset.page) : null); }
    catch (err) { reportErr(err); }
  });
  el.querySelectorAll("[data-download-art]").forEach((b) => b.onclick = async () => {
    try { if (b.dataset.downloadArt) await downloadArtifact(b.dataset.downloadArt); } catch (err) { reportErr(err); }
  });
  el.querySelectorAll("[data-verify-art]").forEach((b) => b.onclick = async () => {
    try {
      const r = await api(`/api/artifacts/${encodeURIComponent(b.dataset.verifyArt)}/verify`);
      showToast(`产物校验：${r.status}${r.actual_sha256 ? " · actual " + r.actual_sha256.slice(0, 16) + "…" : ""}`, r.verified ? "ok" : "business");
      const preview = document.getElementById("parser-artifact-preview");
      if (preview) { preview.classList.remove("hidden"); preview.textContent = JSON.stringify(r, null, 2); }
    } catch (err) { reportErr(err); }
  });
  el.querySelectorAll("[data-submit-review]").forEach((btn) => btn.onclick = async () => {
    const box = btn.closest("[data-review-box]");
    if (!box) return;
    const decision = box.querySelector("[data-review-decision]").value;
    const note = box.querySelector("[data-review-note]").value || "";
    const rid = state.selectedParserRunId;
    btn.disabled = true;
    try {
      await api(`/api/parser-runs/${encodeURIComponent(rid)}/reviews`, {
        method: "POST",
        body: JSON.stringify({
          target_type: btn.dataset.targetType,
          target_id: btn.dataset.targetId,
          decision,
          review_note: note,
          expected_revision: Number(btn.dataset.expectedRevision || 0),
        }),
      });
      showToast(`审核已记录：${decision}；不自动发布正式参数`, "ok");
      await renderParserRuns(el);
    } catch (err) {
      reportErr(err);
      btn.disabled = false;
      if (err.code === "REVIEW_REVISION_CONFLICT") await renderParserRuns(el).catch(reportErr);
    }
  });

  if (run && (run.run_status === "QUEUED" || run.run_status === "RUNNING")) {
    if (state.parserPollTimer) clearTimeout(state.parserPollTimer);
    state.parserPollTimer = setTimeout(() => {
      if (state.page === "parser_runs") renderParserRuns(el).catch(reportErr);
    }, 1500);
  }
}

/* ---------------- Reconciliation (W6/W8) ---------------- */

async function renderReconciliation(el) {
  const data = await api("/api/reconciliation");
  const canRetry = hasPerm("task.retry");
  el.innerHTML = `
    <h2 class="page-title">发布对账与衔接任务</h2>
    <p class="muted small">公开生效失败时保留内部生命周期阶段并标记 <code>MISMATCH</code>，绝不显示为“已生效”；仅 R4 可执行重试或人工处理（须原因与二次确认）。</p>
    <div class="panel">
      ${data.items.length ? `<div class="table-wrap"><table>
        <thead><tr><th>task_id</th><th>类型 / 产品</th><th>状态</th><th>尝试次数</th><th>说明</th>${canRetry ? "<th>处理</th>" : ""}</tr></thead>
        <tbody>${data.items.map((t) => `<tr>
          <td><code>${esc(t.task_id)}</code></td>
          <td>${esc(t.task_type)}<br/><code>${esc(t.product_id)}</code></td>
          <td><span class="badge ${t.status === "SUCCESS" ? "badge-ok" : t.status === "FAILED" ? "badge-bad" : "badge-id"}">${esc(t.status)}</span></td>
          <td>${t.attempt_count}</td>
          <td class="small">${esc(t.last_error || t.resolution_note || "—")}</td>
          ${canRetry ? `<td class="row">
            <button class="btn btn-sm" data-tr="retry" data-tid="${esc(t.task_id)}" type="button">重试</button>
            <button class="btn btn-sm" data-tr="manual_resolved" data-tid="${esc(t.task_id)}" type="button">人工标记已处理</button>
          </td>` : ""}
        </tr>`).join("")}</tbody></table></div>` : '<div class="empty-box">暂无衔接任务（空态）。</div>'}
    </div>`;
  el.querySelectorAll("[data-tr]").forEach((b) => {
    b.onclick = () => openModal("对账任务处理（R4）", `
      <p class="small">处理方式：<code>${esc(b.dataset.tr)}</code> · 任务 <code>${esc(b.dataset.tid)}</code></p>
      <label>处理原因（必填）<input id="m-reason" /></label>
      <label class="inline"><input type="checkbox" id="m-confirm" /> 二次确认</label>`, async (m) => {
        await api(`/api/reconciliation/${b.dataset.tid}/resolve`, {
          method: "POST",
          body: JSON.stringify({ resolution: b.dataset.tr, reason: m.querySelector("#m-reason").value, confirm: m.querySelector("#m-confirm").checked }),
        });
        await renderReconciliation(el);
        return "对账处理已提交";
      });
  });
}

/* ---------------- Audit (W7) ---------------- */

async function renderAudit(el) {
  const codes = ["AUD-ADM-001", "AUD-ADM-002", "AUD-ADM-003", "AUD-ADM-004", "AUD-ADM-005", "AUD-ADM-006", "AUD-ADM-007", "AUD-ADM-009", "AUD-ADM-010"];
  const data = await api("/api/audit?limit=50");
  const scopeNote = state.me.roles.some((r) => r === "R1" || r === "R5")
    ? "当前账号可见全部审计事件（受控）"
    : "当前账号仅可查询本人操作的审计事件";
  el.innerHTML = `
    <h2 class="page-title">审计查询</h2>
    <p class="muted small">${scopeNote}。敏感字段（口令/Token/密钥/Cookie 等）自动脱敏；<code>source_ip</code> 默认不记录；保留期未决定（不自行设定天数）；审计查询本身记录 <code>AUD-ADM-009</code>。</p>
    <div class="panel">
      <div class="row">
        <label>事件代码<select id="aud-code"><option value="">全部</option>${codes.map((c) => `<option value="${c}">${c}</option>`).join("")}</select></label>
        <label>对象ID<input id="aud-obj" /></label>
        <button id="btn-aud" class="btn" type="button">查询</button>
      </div>
      <div id="aud-results"></div>
    </div>`;
  const renderRows = (d) => {
    document.getElementById("aud-results").innerHTML = d.items.length ? d.items.map((i) => `
      <div class="panel" style="background:#fbfcfe">
        <div><span class="badge badge-stage">${esc(i.event_code)}</span> <strong>${esc(i.object_type)}</strong> / <code>${esc(i.object_id)}</code> · ${esc(i.outcome)} · ${esc(i.occurred_at)}</div>
        <div class="small muted">操作人：${esc(i.actor_name)}（<code>${esc(i.actor_id)}</code>） · Request-ID：<code>${esc(i.request_id)}</code> · source_ip=${esc(i.source_ip === null ? "null（未记录）" : i.source_ip)}</div>
        ${i.reason ? `<div class="small">原因：${esc(i.reason)}</div>` : ""}
        ${Object.keys(i.before_values).length || Object.keys(i.after_values).length ? `<pre>变更前: ${esc(JSON.stringify(i.before_values))}\n变更后: ${esc(JSON.stringify(i.after_values))}</pre>` : ""}
      </div>`).join("") : '<div class="empty-box">无匹配审计记录（空态）。</div>';
  };
  renderRows(data);
  document.getElementById("btn-aud").onclick = async () => {
    try {
      const p = new URLSearchParams({ limit: "50" });
      if (document.getElementById("aud-code").value) p.set("event_code", document.getElementById("aud-code").value);
      if (document.getElementById("aud-obj").value.trim()) p.set("object_id", document.getElementById("aud-obj").value.trim());
      renderRows(await api("/api/audit?" + p.toString()));
    } catch (err) { reportErr(err); }
  };
}

/* ---------------- Users & Roles (W2) ---------------- */

async function renderUsers(el) {
  const users = await api("/api/users");
  el.innerHTML = `
    <h2 class="page-title">用户与角色管理（仅 R1）</h2>
    <p class="muted small">权限按服务端 <code>AdminUser.roles</code> 实时映射，不采用令牌中自带 scope/roles。R3 与 R4 职责分离不可合并于同一账号；禁止自我改角色/自我停用。角色变更与停用会立即撤销相关会话。</p>
    <div class="panel">
      <h3>新建本地测试后台用户</h3>
      <div class="row">
        <label>登录名 username<input id="u-name" /></label>
        <label>显示名<input id="u-disp" /></label>
      </div>
      <div class="row" id="u-roles-new">${["R1", "R2", "R3", "R4", "R5"].map((r) => `<label class="inline"><input type="checkbox" value="${r}" /> ${r}</label>`).join("")}</div>
      <div class="row"><label>变更原因（必填）<input id="u-reason" /></label></div>
      <div class="row right"><button id="btn-new-user" class="btn btn-primary" type="button">创建用户</button></div>
    </div>
    <div class="panel">
      <h3>本地策略配置</h3>
      <div class="row">
        <label class="inline"><input type="checkbox" id="cfg-doc" checked /> 本地完整性规则：L3→L4 与发布须至少关联一份 VALID 文档（正式清单待外部确认，非保留期设置）</label>
        <input id="cfg-reason" placeholder="修改原因（必填）" />
        <button id="btn-cfg" class="btn btn-sm" type="button">保存策略</button>
      </div>
      <p class="muted small">审计保留期与可信代理来源 IP 未确认，不提供配置入口（<code>audit_retention_days=null</code>、<code>record_source_ip=false</code>）。</p>
    </div>
    <div class="panel">
      <h3>账号列表（${users.items.length}）</h3>
      <div class="table-wrap"><table>
        <thead><tr><th>用户</th><th>当前角色</th><th>启用</th><th>修改角色 / 启停</th></tr></thead>
        <tbody>${users.items.map((u) => `<tr>
          <td>${esc(u.display_name)}<br/><code>${esc(u.username)}</code> <code>${esc(u.user_id)}</code></td>
          <td>${u.roles.join(", ")}</td>
          <td>${u.active}</td>
          <td>
            ${u.user_id === state.me.user_id ? '<span class="small muted">（当前登录账号：防自我提权不可改）</span>' : `
            <div class="row">${["R1", "R2", "R3", "R4", "R5"].map((r) => `<label class="inline"><input type="checkbox" data-ur="${esc(u.user_id)}" value="${r}" ${u.roles.includes(r) ? "checked" : ""} />${r}</label>`).join("")}</div>
            <div class="row">
              <input placeholder="原因（必填）" data-ureason="${esc(u.user_id)}" style="width:180px" />
              <button class="btn btn-sm" data-save-roles="${esc(u.user_id)}" type="button">保存角色</button>
              <button class="btn btn-sm" data-toggle-act="${esc(u.user_id)}" data-act="${u.active ? "0" : "1"}" type="button">${u.active ? "停用" : "启用"}</button>
            </div>`}
          </td>
        </tr>`).join("")}</tbody></table></div>
    </div>`;

  document.getElementById("btn-new-user").onclick = async () => {
    try {
      const roles = Array.from(document.querySelectorAll("#u-roles-new input:checked")).map((i) => i.value);
      await api("/api/users", {
        method: "POST",
        body: JSON.stringify({
          username: document.getElementById("u-name").value,
          display_name: document.getElementById("u-disp").value,
          roles,
          reason: document.getElementById("u-reason").value,
        }),
      });
      showToast("用户已创建（需通过模拟 OIDC 或测试会话登录）", "ok");
      renderUsers(el).catch(reportErr);
    } catch (err) { reportErr(err); }
  };
  document.getElementById("btn-cfg").onclick = async () => {
    try {
      await api("/api/config", {
        method: "POST",
        body: JSON.stringify({ require_valid_doc_for_review: document.getElementById("cfg-doc").checked, reason: document.getElementById("cfg-reason").value }),
      });
      showToast("本地策略已更新（已记录 AUD-ADM-010）", "ok");
    } catch (err) { reportErr(err); }
  };
  el.querySelectorAll("[data-save-roles]").forEach((b) => {
    b.onclick = async () => {
      try {
        const uid = b.dataset.saveRoles;
        const roles = Array.from(el.querySelectorAll(`input[data-ur="${uid}"]:checked`)).map((i) => i.value);
        const reason = el.querySelector(`input[data-ureason="${uid}"]`).value;
        await api(`/api/users/${uid}/roles`, { method: "PUT", body: JSON.stringify({ roles, reason }) });
        showToast("角色已更新，该用户现有会话已撤销", "ok");
        renderUsers(el).catch(reportErr);
      } catch (err) { reportErr(err); }
    };
  });
  el.querySelectorAll("[data-toggle-act]").forEach((b) => {
    b.onclick = async () => {
      try {
        const uid = b.dataset.toggleAct;
        const reason = el.querySelector(`input[data-ureason="${uid}"]`).value || "管理员调整启停状态";
        await api(`/api/users/${uid}/active`, { method: "POST", body: JSON.stringify({ active: b.dataset.act === "1", reason }) });
        showToast("启停状态已更新", "ok");
        renderUsers(el).catch(reportErr);
      } catch (err) { reportErr(err); }
    };
  });
}

/* ---------------- Business API boundary (W8) ---------------- */

async function renderBoundary(el) {
  el.innerHTML = `
    <h2 class="page-title">Business API 协调边界验证（本地适配层）</h2>
    <p class="muted small">首期仅验证 <code>product.read</code> 冻结 8 字段契约与 OD-WPA-04 精确查询参数守卫。<strong>未配置上游传输时默认 fail-closed（返回 503 系统异常，绝不回退 Mock/空结果/过期缓存）</strong>。这不是对外发布的 Business API。</p>
    <div class="detail-grid">
      <div class="panel">
        <h3>product.read 适配器探测</h3>
        <div class="row"><label>document_id<input id="pr-doc" value="DOC-SYNTH-001" /></label><button id="btn-pr" class="btn" type="button">读取</button></div>
        <pre id="pr-out">（尚未请求）</pre>
      </div>
      <div class="panel">
        <h3>OD-WPA-04 公开搜索参数守卫</h3>
        <div class="row">
          <label>q（精确 MPN，禁通配）<input id="sp-q" value="TEST-MPN" /></label>
          <label>brand（单值）<input id="sp-brand" /></label>
          <label>limit（1..50）<input id="sp-limit" value="10" /></label>
        </div>
        <div class="row">
          <label>cursor（不透明字符串）<input id="sp-cursor" placeholder="可留空" /></label>
          <label>附加拒绝测试参数名<input id="sp-badk" placeholder="如 category 或 price_min" /></label>
        </div>
        <button id="btn-sp" class="btn" type="button">验证参数守卫</button>
        <pre id="sp-out">（尚未请求）</pre>
      </div>
    </div>`;
  document.getElementById("btn-pr").onclick = async () => {
    const out = document.getElementById("pr-out");
    try {
      const res = await api("/api/business-api/product-read/" + encodeURIComponent(document.getElementById("pr-doc").value) + "?use_cache=true");
      out.textContent = JSON.stringify(res, null, 2);
    } catch (err) {
      out.textContent = `请求被拒（fail-closed，不回退 Mock）:\n${err.message}\n\n完整错误体:\n${JSON.stringify(err.raw, null, 2)}`;
    }
  };
  document.getElementById("btn-sp").onclick = async () => {
    const out = document.getElementById("sp-out");
    const p = new URLSearchParams({ q: document.getElementById("sp-q").value, limit: document.getElementById("sp-limit").value });
    if (document.getElementById("sp-brand").value) p.set("brand", document.getElementById("sp-brand").value);
    if (document.getElementById("sp-cursor").value) p.set("cursor", document.getElementById("sp-cursor").value);
    if (document.getElementById("sp-badk").value) p.set(document.getElementById("sp-badk").value, "x");
    try {
      const res = await api("/api/business-api/search-preview?" + p.toString());
      out.textContent = JSON.stringify(res, null, 2);
    } catch (err) {
      out.textContent = `参数守卫拒绝:\n${err.message}\n\n完整错误体:\n${JSON.stringify(err.raw, null, 2)}`;
    }
  };
}

initLoginPage();
if (state.token) enterApp(state.token);
