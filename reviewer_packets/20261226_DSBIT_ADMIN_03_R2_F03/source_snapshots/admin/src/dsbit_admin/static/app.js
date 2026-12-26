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

async function initLoginPage() {
  const box = document.getElementById("login-users");
  const sel = document.getElementById("oidc-username");
  try {
    const data = await api("/api/auth/local/test-users");
    const meta = await api("/api/meta");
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
    <p class="muted small">仅管理文档元数据、版本与 SHA-256 指纹及可用状态；本后台不提供 <code>/evidence</code> 或原始证据内容展示。文档失效/撤回会触发公开投影重评估，不静默修改生命周期阶段。</p>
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
            <thead><tr><th>版本</th><th>version_id</th><th>SHA-256</th><th>状态</th>${canDoc || canWithdraw ? "<th>状态流转</th>" : ""}</tr></thead>
            <tbody>${d.versions.map((v) => `<tr>
              <td>${esc(v.document_version)}${d.current_version_id === v.version_id ? "（当前）" : ""}</td>
              <td><code>${esc(v.version_id)}</code></td>
              <td><code>${esc(v.file_sha256.slice(0, 16))}…</code></td>
              <td><span class="badge ${v.version_state === "VALID" ? "badge-ok" : v.version_state === "VALID" ? "" : "badge-id"}">${esc(v.version_state)}</span></td>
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
