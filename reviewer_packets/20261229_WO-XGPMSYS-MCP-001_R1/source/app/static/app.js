/* xgPmSys frontend - vanilla SPA */
const state = {
  user: null,
  meta: null,
  projects: [],
  users: [],
  modulesByProject: {},
};

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

function esc(v) {
  if (v === null || v === undefined) return "";
  return String(v)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function fmtDate(v) {
  return v ? String(v).slice(0, 10) : "—";
}
function fmtDateTime(v) {
  return v ? String(v).replace("T", " ").slice(0, 16) : "—";
}
function nl2br(v) {
  return v ? esc(v).replace(/\n/g, "<br/>") : "—";
}
function sameId(a, b) {
  return Number(a) === Number(b);
}

function hasRole(...roles) {
  return !!state.user && state.user.roles.some((r) => roles.includes(r));
}
const canManage = () => hasRole("admin", "manager");
const canContribute = () => hasRole("admin", "manager", "developer");
const isAdmin = () => hasRole("admin");

function toast(message, type = "info") {
  const root = $("#toast-root");
  const el = document.createElement("div");
  el.className = "toast " + (type === "error" ? "error" : type === "success" ? "success" : "");
  el.textContent = message;
  root.appendChild(el);
  setTimeout(() => el.remove(), 3600);
}

async function api(url, options = {}) {
  const opts = { credentials: "same-origin", ...options };
  if (opts.body && !(opts.body instanceof FormData)) {
    opts.headers = { ...(opts.headers || {}), "Content-Type": "application/json" };
    if (typeof opts.body !== "string") opts.body = JSON.stringify(opts.body);
  }
  const res = await fetch(url, opts);
  const ct = res.headers.get("content-type") || "";
  let data = null;
  if (ct.includes("application/json")) {
    data = await res.json();
  } else {
    data = await res.text();
  }
  if (!res.ok) {
    let msg = data;
    if (data && typeof data === "object") {
      msg = data.detail || data.message || JSON.stringify(data);
      if (Array.isArray(msg)) msg = msg.map((x) => x.msg || JSON.stringify(x)).join("; ");
      else if (typeof msg === "object") msg = JSON.stringify(msg);
    }
    const err = new Error(msg || `请求失败 (${res.status})`);
    err.status = res.status;
    throw err;
  }
  return data;
}

function openModal(title, bodyHtml, wide = false) {
  const root = $("#modal-root");
  root.innerHTML = `<div class="modal-mask" id="modal-mask">
    <div class="modal ${wide ? "wide" : ""}">
      <div class="modal-head"><h3>${esc(title)}</h3><button type="button" class="icon-btn" id="modal-close">✕</button></div>
      <div class="modal-body">${bodyHtml}</div>
    </div>
  </div>`;
  const close = () => { root.innerHTML = ""; };
  $("#modal-close").onclick = close;
  $("#modal-mask").addEventListener("click", (e) => { if (e.target.id === "modal-mask") close(); });
  return { root, close };
}

function optionsHtml(values, selected, labels = {}) {
  return values.map((v) => `<option value="${esc(v)}" ${v === selected ? "selected" : ""}>${esc(labels[v] || v)}</option>`).join("");
}

function badge(text, cls = "gray") {
  return `<span class="badge ${cls}">${esc(text)}</span>`;
}

const FN_STATUS_CLASS = {
  "未实现": "gray",
  "开发中": "blue",
  "待测试": "amber",
  "已实现": "green",
  "已验收": "purple",
  "暂停": "red",
};
const WO_STATUS_CLASS = {
  "待处理": "gray",
  "进行中": "blue",
  "待审核": "amber",
  "待验收": "purple",
  "已完成": "green",
  "阻塞": "red",
  "取消": "gray",
};
const OWNER_CLASS = {
  NOT_SUBMITTED: "gray",
  PENDING: "amber",
  OWNER_ACCEPTED: "green",
  OWNER_ACCEPTED_WITH_DISCLOSURE: "teal",
  OWNER_REJECTED: "red",
};
const PRIORITY_CLASS = { P0: "red", P1: "amber", P2: "blue", P3: "gray" };

function fnStatusBadge(status) {
  return badge(status || "未实现", FN_STATUS_CLASS[status] || "gray");
}
function woStatusBadge(status) {
  return badge(status || "待处理", WO_STATUS_CLASS[status] || "gray");
}
function ownerBadge(status) {
  const labels = (state.meta && state.meta.owner_acceptance_labels) || {};
  return badge(labels[status] || status || "未提交验收", OWNER_CLASS[status] || "gray");
}
function priorityBadge(p) {
  return badge(p || "P2", PRIORITY_CLASS[p] || "gray");
}
function progressBar(value) {
  const v = Math.max(0, Math.min(100, Number(value) || 0));
  return `<div class="progress-label"><span>整体进度</span><span>${v.toFixed(1)}%</span></div><div class="progress"><span style="width:${v}%"></span></div>`;
}
function fnCountChips(counts = {}) {
  const order = (state.meta && state.meta.function_statuses) || ["未实现", "开发中", "待测试", "已实现", "已验收", "暂停"];
  return `<div class="chips">${order
    .filter((s) => counts[s])
    .map((s) => `<span class="status-chip">${fnStatusBadge(s)}<b>${counts[s]}</b></span>`)
    .join("") || `<span class="cell-sub">暂无功能点</span>`}</div>`;
}

function projectSelectHtml(selectedId, includeAll = false) {
  let html = includeAll ? `<option value="">全部项目</option>` : "";
  html += state.projects
    .map((p) => `<option value="${p.id}" ${sameId(p.id, selectedId) ? "selected" : ""}>${esc(p.name)}</option>`)
    .join("");
  return html;
}
function userSelectHtml(selectedId, emptyLabel = "未指定") {
  return `<option value="">${esc(emptyLabel)}</option>` + state.users
    .map((u) => `<option value="${u.id}" ${sameId(u.id, selectedId) ? "selected" : ""}>${esc(u.display_name)}（${esc(u.username)}）</option>`)
    .join("");
}

function parseHash() {
  const raw = location.hash.replace(/^#\/?/, "") || "dashboard";
  const [path, qs = ""] = raw.split("?");
  const parts = path.split("/").filter(Boolean);
  return { parts, params: new URLSearchParams(qs) };
}
function go(hash) {
  if (location.hash === hash) renderRoute();
  else location.hash = hash;
}

function getProjectModules(projectId, force = false) {
  const key = String(projectId);
  if (!force && state.modulesByProject[key]) return Promise.resolve(state.modulesByProject[key]);
  return api(`/api/projects/${projectId}/modules`).then((data) => {
    state.modulesByProject[key] = data.items || [];
    return state.modulesByProject[key];
  });
}
function getProjectFunctions(projectId) {
  return api(`/api/function-points?project_id=${projectId}&limit=1000`).then((d) => d.items || []);
}

async function refreshProjects() {
  const data = await api("/api/projects");
  state.projects = data.items || [];
  state.modulesByProject = {};
  return state.projects;
}
async function refreshUsers() {
  const data = await api("/api/users");
  state.users = data.items || [];
  return state.users;
}

/* ============ App init/login ============ */
function showLogin() {
  state.user = null;
  $("#app-shell").classList.add("hidden");
  $("#login-view").classList.remove("hidden");
}

async function enterApp() {
  $("#login-view").classList.add("hidden");
  $("#app-shell").classList.remove("hidden");
  const avatar = state.user.display_name ? state.user.display_name.slice(0, 1) : state.user.username.slice(0, 1).toUpperCase();
  $("#user-avatar").textContent = avatar;
  $("#user-name").textContent = state.user.display_name;
  $("#user-roles").textContent = state.user.roles.map((r) => (ROLE_LABELS[r] || r)).join(" / ");
  await renderRoute();
}

const ROLE_LABELS = { admin: "系统管理员", manager: "项目经理", developer: "开发/执行", viewer: "只读成员" };

async function bootstrap() {
  try {
    state.meta = await api("/api/meta/options");
  } catch (e) {
    if (e.status === 401) return showLogin();
    throw e;
  }
  try {
    const me = await api("/api/auth/me");
    state.user = me.user;
    await refreshProjects();
    await refreshUsers();
    await enterApp();
  } catch (e) {
    showLogin();
  }
}

function bindLogin() {
  $("#login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const errEl = $("#login-error");
    errEl.classList.add("hidden");
    const btn = $("#login-submit");
    btn.disabled = true;
    btn.textContent = "登录中...";
    try {
      await api("/api/auth/login", {
        method: "POST",
        body: { username: $("#login-username").value.trim(), password: $("#login-password").value },
      });
      await bootstrap();
    } catch (err) {
      errEl.textContent = err.message || "登录失败";
      errEl.classList.remove("hidden");
    } finally {
      btn.disabled = false;
      btn.textContent = "登录系统";
    }
  });
  $$(".chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      $("#login-username").value = btn.dataset.account;
      $("#login-password").value = "XgPm@2026";
    });
  });
  $("#logout-btn").addEventListener("click", async () => {
    try { await api("/api/auth/logout", { method: "POST" }); } catch (e) {}
    showLogin();
    location.hash = "#/dashboard";
  });
}

/* ============ Router ============ */
const TITLES = {
  dashboard: "项目概览",
  projects: "项目与模块",
  functions: "功能点管理",
  "work-orders": "开发工单",
  users: "用户与角色",
};

async function renderRoute() {
  if (!state.user) return;
  const { parts, params } = parseHash();
  const section = parts[0] || "dashboard";
  $$(".nav-link").forEach((a) => a.classList.toggle("active", a.dataset.route === section));
  $("#topbar-title").textContent = TITLES[section] || "xgPmSys";
  $("#topbar-subtitle").textContent = `${state.user.display_name} · ${state.user.roles.map((r) => ROLE_LABELS[r] || r).join(" / ")}`;
  const page = $("#page");
  page.innerHTML = `<div class="loading">加载中...</div>`;
  try {
    if (section === "dashboard") await renderDashboard(page);
    else if (section === "projects" && parts[1]) await renderProjectDetail(page, Number(parts[1]));
    else if (section === "projects") await renderProjects(page);
    else if (section === "functions" && parts[1]) await renderFunctionDetail(page, Number(parts[1]));
    else if (section === "functions") await renderFunctions(page, params);
    else if (section === "work-orders" && parts[1] === "new") await renderWorkOrderForm(page, params);
    else if (section === "work-orders" && parts[1]) await renderWorkOrderDetail(page, Number(parts[1]));
    else if (section === "work-orders") await renderWorkOrders(page, params);
    else if (section === "users") await renderUsers(page);
    else page.innerHTML = `<div class="card empty-state"><strong>页面不存在</strong>请从左侧导航选择功能。</div>`;
  } catch (err) {
    if (err.status === 401) return showLogin();
    page.innerHTML = `<div class="card empty-state"><strong>加载失败</strong>${esc(err.message || "未知错误")}</div>`;
  }
}

/* ============ Dashboard ============ */
async function renderDashboard(page) {
  const data = await api("/api/dashboard");
  const s = data.stats;
  const fnOrder = state.meta.function_statuses;
  const woOrder = state.meta.work_order_statuses;
  page.innerHTML = `
    <div class="grid-4">
      <div class="card stat-card blue"><div class="stat-accent"></div><div class="stat-label">项目</div><div class="stat-value">${s.project_count}</div><div class="stat-foot">统一管理平台项目</div></div>
      <div class="card stat-card green"><div class="stat-accent"></div><div class="stat-label">模块</div><div class="stat-value">${s.module_count}</div><div class="stat-foot">每个模块可维护 N 个功能点</div></div>
      <div class="card stat-card amber"><div class="stat-accent"></div><div class="stat-label">功能点</div><div class="stat-value">${s.function_count}</div><div class="stat-foot">已验收 ${s.function_status_counts["已验收"] || 0} 个，已实现 ${s.function_status_counts["已实现"] || 0} 个</div></div>
      <div class="card stat-card purple"><div class="stat-accent"></div><div class="stat-label">开发工单</div><div class="stat-value">${s.work_order_count}</div><div class="stat-foot">进行中 ${s.work_order_status_counts["进行中"] || 0} 个</div></div>
    </div>

    <div class="card">
      <div class="card-title-row"><div><h3 class="card-title">功能点状态分布</h3><div class="card-sub">原始清单状态保留在 source_status，规范状态用于筛选与统计</div></div></div>
      <div class="chips">
        ${fnOrder.map((st) => `<span class="status-chip">${fnStatusBadge(st)}<b>${s.function_status_counts[st] || 0}</b></span>`).join("")}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="card-title-row"><div><h3 class="card-title">项目进度</h3><div class="card-sub">基于功能点实现状态加权计算（已验收=100%，已实现=80%，待测试=60%，开发中=30%）</div></div><a class="btn ghost small" href="#/projects">查看全部</a></div>
        <div class="project-grid">
          ${data.projects.map((p) => `
            <a class="module-card" href="#/projects/${p.id}" style="text-decoration:none;color:inherit">
              <div><span class="project-code">${esc(p.code)}</span><h4 style="margin:4px 0 2px">${esc(p.name)}</h4><div class="cell-sub">${esc(p.owner_name || "未指定负责人")} · ${esc(p.status)}</div></div>
              ${progressBar(p.progress)}
              <div class="meta-row"><span>模块 <b>${p.module_count}</b></span><span>功能点 <b>${p.function_count}</b></span><span>工单 <b>${p.work_order_count}</b></span></div>
            </a>`).join("") || `<div class="empty-state">暂无项目</div>`}
        </div>
      </div>
      <div class="card">
        <div class="card-title-row"><div><h3 class="card-title">工单状态与 Owner 验收</h3><div class="card-sub">开发状态与 Owner 验收状态分开统计</div></div><a class="btn primary small" href="#/work-orders/new" ${!canContribute() ? "disabled" : ""}>新建工单</a></div>
        <div class="chips" style="margin-bottom:14px">
          ${woOrder.map((st) => `<span class="status-chip">${woStatusBadge(st)}<b>${s.work_order_status_counts[st] || 0}</b></span>`).join("")}
        </div>
        <div class="chips">
          ${state.meta.owner_acceptance_statuses.map((st) => `<span class="status-chip">${ownerBadge(st)}<b>${s.owner_acceptance_counts[st] || 0}</b></span>`).join("")}
        </div>
        <div style="margin-top:16px">
          <div class="card-sub" style="margin-bottom:8px">最近更新工单</div>
          ${data.recent_work_orders.length ? `<div class="table-wrap"><table><thead><tr><th>工单</th><th>状态</th><th>Owner 验收</th></tr></thead><tbody>
            ${data.recent_work_orders.map((wo) => `<tr>
              <td><a href="#/work-orders/${wo.id}"><span class="mono">${esc(wo.work_order_no)}</span></a><div class="cell-sub">${esc(wo.title)}</div></td>
              <td>${woStatusBadge(wo.status)}</td>
              <td>${ownerBadge(wo.owner_acceptance_status)}</td>
            </tr>`).join("")}
          </tbody></table></div>` : `<div class="empty-state">还没有工单。从「开发工单 → 新建工单」开始登记开发任务。</div>`}
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-title-row"><div><h3 class="card-title">模块功能概览</h3><div class="card-sub">每个模块下的功能点数量与实现进度</div></div></div>
      <div class="module-grid">
        ${data.modules.map((m) => `<div class="module-card">
          <div><span class="project-code">${esc(m.code)}</span><h4>${esc(m.name)}</h4><div class="cell-sub">${esc(m.project_name || "")} · ${esc(m.status)}</div></div>
          ${progressBar(m.progress)}
          <div>${fnCountChips(m.function_status_counts)}</div>
          <div><a class="btn ghost small" href="#/functions?project_id=${m.project_id}&module_id=${m.id}">查看功能点</a></div>
        </div>`).join("") || `<div class="empty-state">暂无模块</div>`}
      </div>
    </div>`;
}

/* ============ Projects ============ */
function projectFormHtml(p = {}) {
  const statuses = state.meta.project_statuses;
  return `<form id="project-form" class="form-grid">
    <label class="field"><span>项目编号 *</span><input name="code" value="${esc(p.code || "")}" ${p.id ? "disabled" : ""} placeholder="例如 MORRISHK_DSBIT" required /></label>
    <label class="field"><span>项目名称 *</span><input name="name" value="${esc(p.name || "")}" required /></label>
    <label class="field"><span>项目负责人</span><select name="owner_id">${userSelectHtml(p.owner_id, "未指定")}</select></label>
    <label class="field"><span>项目状态</span><select name="status">${optionsHtml(statuses, p.status || "进行中")}</select></label>
    <label class="field"><span>开始日期</span><input type="date" name="start_date" value="${esc(p.start_date || "")}" /></label>
    <label class="field"><span>结束日期</span><input type="date" name="end_date" value="${esc(p.end_date || "")}" /></label>
    <label class="field full"><span>项目描述</span><textarea name="description">${esc(p.description || "")}</textarea></label>
    <div class="full modal-actions"><button type="button" class="btn ghost" id="cancel-project">取消</button><button class="btn primary" type="submit">保存项目</button></div>
  </form>`;
}

async function renderProjects(page) {
  await refreshProjects();
  const rows = state.projects;
  page.innerHTML = `
    <div class="page-head">
      <div><h1>项目与模块</h1><p>项目 → 模块 → 功能点 → 工单，所有项目统一在一个平台管理。</p></div>
      ${canManage() ? `<button class="btn primary" id="new-project-btn">＋ 新建项目</button>` : ""}
    </div>
    <div class="card">
      <div class="table-wrap" style="border:none">
        <table>
          <thead><tr><th>项目</th><th>负责人</th><th>状态</th><th>进度</th><th>模块 / 功能点 / 工单</th><th>操作</th></tr></thead>
          <tbody>
            ${rows.map((p) => `<tr>
              <td><a class="cell-main" href="#/projects/${p.id}">${esc(p.name)}</a><div class="cell-sub"><span class="project-code">${esc(p.code)}</span></div></td>
              <td>${esc(p.owner_name || "—")}</td>
              <td>${badge(p.status, p.status === "进行中" ? "blue" : p.status === "已完成" ? "green" : "gray")}</td>
              <td style="min-width:150px">${progressBar(p.progress)}</td>
              <td><span class="cell-main">${p.module_count} / ${p.function_count} / ${p.work_order_count}</span><div class="cell-sub">${fnCountChips(p.function_status_counts)}</div></td>
              <td><div class="actions"><a class="btn ghost small" href="#/projects/${p.id}">进入项目</a><a class="btn ghost small" href="#/functions?project_id=${p.id}">功能点</a></div></td>
            </tr>`).join("") || `<tr><td colspan="6"><div class="empty-state"><strong>还没有项目</strong>点击右上角「新建项目」开始。</div></td></tr>`}
          </tbody>
        </table>
      </div>
    </div>`;
  const newBtn = $("#new-project-btn");
  if (newBtn) {
    newBtn.onclick = () => {
      const { root, close } = openModal("新建项目", projectFormHtml());
      $("#cancel-project", root).onclick = close;
      $("#project-form", root).addEventListener("submit", async (e) => {
        e.preventDefault();
        const fd = new FormData(e.target);
        const body = Object.fromEntries(fd.entries());
        ["start_date", "end_date", "owner_id"].forEach((k) => { if (!body[k]) body[k] = null; });
        try {
          const created = await api("/api/projects", { method: "POST", body });
          close();
          toast("项目创建成功", "success");
          state.modulesByProject = {};
          go(`#/projects/${created.id}`);
        } catch (err) { toast(err.message, "error"); }
      });
    };
  }
}

async function renderProjectDetail(page, projectId) {
  const [project, workOrdersData] = await Promise.all([
    api(`/api/projects/${projectId}`),
    api(`/api/work-orders?project_id=${projectId}&limit=100`),
  ]);
  state.modulesByProject[String(projectId)] = project.modules || [];
  const modules = project.modules || [];
  const workOrders = workOrdersData.items || [];
  const members = project.members || [];

  page.innerHTML = `
    <div class="breadcrumb"><a href="#/projects">项目与模块</a> / ${esc(project.name)}</div>
    <div class="page-head">
      <div>
        <span class="project-code">${esc(project.code)}</span>
        <h1>${esc(project.name)}</h1>
        <p>${esc(project.description || "暂无描述")}</p>
      </div>
      <div class="actions">
        ${canManage() ? `<button class="btn ghost" id="edit-project-btn">编辑项目</button><button class="btn ghost" id="add-module-btn">＋ 添加模块</button>` : ""}
        ${canContribute() ? `<a class="btn primary" href="#/work-orders/new?project_id=${project.id}">＋ 新建工单</a>` : ""}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="card-title-row"><h3 class="card-title">项目概况</h3>${badge(project.status, project.status === "进行中" ? "blue" : "gray")}</div>
        ${progressBar(project.progress)}
        <div class="meta-row" style="margin-top:14px">
          <span>负责人：<b>${esc(project.owner_name || "未指定")}</b></span>
          <span>模块：<b>${project.module_count}</b></span>
          <span>功能点：<b>${project.function_count}</b></span>
          <span>工单：<b>${project.work_order_count}</b></span>
          <span>开始：<b>${fmtDate(project.start_date)}</b></span>
          <span>结束：<b>${fmtDate(project.end_date)}</b></span>
        </div>
        <div style="margin-top:14px">${fnCountChips(project.function_status_counts)}</div>
      </div>
      <div class="card">
        <div class="card-title-row"><h3 class="card-title">项目成员</h3></div>
        <div style="display:flex;flex-direction:column;gap:6px;margin-bottom:12px">
          ${members.map((m) => `<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 8px;background:#f8f9fc;border-radius:8px">
            <span><b>${esc(m.display_name || m.username)}</b> <span class="cell-sub">@${esc(m.username)} · ${esc(m.project_role)}</span></span>
            ${canManage() ? `<button class="btn danger small remove-member-btn" data-id="${m.id}">移除</button>` : ""}
          </div>`).join("") || `<span class="cell-sub">暂无成员</span>`}
        </div>
        ${canManage() ? `<form id="add-member-form" class="filter-row">
          <label class="filter-item" style="flex:1"><span>添加成员</span><select name="user_id">${userSelectHtml("", "选择用户")}</select></label>
          <label class="filter-item"><span>项目角色</span><input name="project_role" value="成员" /></label>
          <button class="btn ghost" type="submit">添加</button>
        </form>` : ""}
      </div>
    </div>

    <div class="card">
      <div class="card-title-row"><div><h3 class="card-title">项目模块</h3><div class="card-sub">每个模块可包含 N 个功能点；没有功能点的模块也可以先存在</div></div>${canManage() ? `<button class="btn ghost small" id="add-module-btn-2">＋ 添加模块</button>` : ""}</div>
      <div class="module-grid">
        ${modules.map((m) => `<div class="module-card">
          <div style="display:flex;justify-content:space-between;gap:8px;align-items:flex-start">
            <div><span class="project-code">${esc(m.code)}</span><h4>${esc(m.name)}</h4><div class="cell-sub">${esc(m.description || "暂无描述")}</div></div>
            ${badge(m.status, m.status === "启用" ? "green" : "gray")}
          </div>
          ${progressBar(m.progress)}
          <div>${fnCountChips(m.function_status_counts)}</div>
          <div class="actions">
            <a class="btn ghost small" href="#/functions?project_id=${project.id}&module_id=${m.id}">功能点 (${m.function_count})</a>
            ${canManage() ? `<button class="btn ghost small edit-module-btn" data-id="${m.id}">编辑</button>` : ""}
            ${canManage() && m.function_count === 0 ? `<button class="btn danger small delete-module-btn" data-id="${m.id}">删除</button>` : ""}
          </div>
        </div>`).join("") || `<div class="empty-state">暂无模块</div>`}
      </div>
    </div>

    <div class="card">
      <div class="card-title-row"><div><h3 class="card-title">项目工单</h3><div class="card-sub">共 ${workOrders.length} 个工单</div></div><a class="btn ghost small" href="#/work-orders?project_id=${project.id}">查看全部</a></div>
      <div class="table-wrap" style="border:none">
        <table>
          <thead><tr><th>工单</th><th>类型</th><th>状态</th><th>Owner 验收</th><th>负责人</th><th>更新时间</th></tr></thead>
          <tbody>
            ${workOrders.map((wo) => `<tr>
              <td><a class="mono" href="#/work-orders/${wo.id}">${esc(wo.work_order_no)}</a><div class="cell-main">${esc(wo.title)}</div></td>
              <td>${esc(wo.type)}</td><td>${woStatusBadge(wo.status)}</td><td>${ownerBadge(wo.owner_acceptance_status)}</td><td>${esc(wo.owner_name || "—")}</td><td>${fmtDateTime(wo.updated_at)}</td>
            </tr>`).join("") || `<tr><td colspan="6"><div class="empty-state">暂无工单</div></td></tr>`}
          </tbody>
        </table>
      </div>
    </div>`;

  const bindEditProject = () => {
    const btn = $("#edit-project-btn");
    if (!btn) return;
    btn.onclick = () => {
      const { root, close } = openModal("编辑项目", projectFormHtml(project));
      $("#cancel-project", root).onclick = close;
      $("#project-form", root).addEventListener("submit", async (e) => {
        e.preventDefault();
        const fd = new FormData(e.target);
        const body = Object.fromEntries(fd.entries());
        delete body.code;
        ["start_date", "end_date", "owner_id"].forEach((k) => { if (!body[k]) body[k] = null; });
        try {
          await api(`/api/projects/${project.id}`, { method: "PATCH", body });
          close(); toast("项目已更新", "success"); renderRoute();
        } catch (err) { toast(err.message, "error"); }
      });
    };
  };
  bindEditProject();

  const bindAddModule = () => {
    const html = `<form id="module-form" class="form-grid">
      <label class="field"><span>模块编号 *</span><input name="code" placeholder="例如 PAYMENT" required /></label>
      <label class="field"><span>模块名称 *</span><input name="name" required /></label>
      <label class="field"><span>排序</span><input name="sort_order" type="number" value="40" /></label>
      <label class="field"><span>状态</span><select name="status">${optionsHtml(state.meta.module_statuses, "启用")}</select></label>
      <label class="field full"><span>模块描述</span><textarea name="description"></textarea></label>
      <div class="full modal-actions"><button type="button" class="btn ghost" id="cancel-module">取消</button><button class="btn primary" type="submit">保存模块</button></div>
    </form>`;
    const { root, close } = openModal("添加模块", html);
    $("#cancel-module", root).onclick = close;
    $("#module-form", root).addEventListener("submit", async (e) => {
      e.preventDefault();
      const body = Object.fromEntries(new FormData(e.target).entries());
      body.sort_order = Number(body.sort_order || 0);
      try {
        await api(`/api/projects/${project.id}/modules`, { method: "POST", body });
        close(); toast("模块已添加", "success"); renderRoute();
      } catch (err) { toast(err.message, "error"); }
    });
  };
  const addBtn = $("#add-module-btn");
  const addBtn2 = $("#add-module-btn-2");
  if (addBtn) addBtn.onclick = bindAddModule;
  if (addBtn2) addBtn2.onclick = bindAddModule;

  $$(".edit-module-btn").forEach((btn) => {
    btn.onclick = () => {
      const m = modules.find((x) => x.id === Number(btn.dataset.id));
      const { root, close } = openModal("编辑模块", `<form id="edit-module-form" class="form-grid">
        <label class="field"><span>模块名称 *</span><input name="name" value="${esc(m.name)}" required /></label>
        <label class="field"><span>排序</span><input name="sort_order" type="number" value="${m.sort_order}" /></label>
        <label class="field"><span>状态</span><select name="status">${optionsHtml(state.meta.module_statuses, m.status)}</select></label>
        <label class="field full"><span>模块描述</span><textarea name="description">${esc(m.description || "")}</textarea></label>
        <div class="full modal-actions"><button type="button" class="btn ghost" id="cancel-edit-module">取消</button><button class="btn primary" type="submit">保存</button></div>
      </form>`);
      $("#cancel-edit-module", root).onclick = close;
      $("#edit-module-form", root).addEventListener("submit", async (e) => {
        e.preventDefault();
        const body = Object.fromEntries(new FormData(e.target).entries());
        body.sort_order = Number(body.sort_order || 0);
        try {
          await api(`/api/modules/${m.id}`, { method: "PATCH", body });
          close(); toast("模块已更新", "success"); renderRoute();
        } catch (err) { toast(err.message, "error"); }
      });
    };
  });
  $$(".delete-module-btn").forEach((btn) => {
    btn.onclick = async () => {
      if (!confirm("确认删除该模块？仅当模块下没有功能点时可删除。")) return;
      try {
        await api(`/api/modules/${btn.dataset.id}`, { method: "DELETE" });
        toast("模块已删除", "success"); renderRoute();
      } catch (err) { toast(err.message, "error"); }
    };
  });
  const memberForm = $("#add-member-form");
  if (memberForm) {
    memberForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const body = Object.fromEntries(new FormData(e.target).entries());
      if (!body.user_id) return toast("请选择用户", "error");
      body.user_id = Number(body.user_id);
      try {
        await api(`/api/projects/${project.id}/members`, { method: "POST", body });
        toast("成员已添加", "success"); renderRoute();
      } catch (err) { toast(err.message, "error"); }
    });
  }
  $$(".remove-member-btn").forEach((btn) => {
    btn.onclick = async () => {
      if (!confirm("确认从项目移除该成员？")) return;
      try {
        await api(`/api/project-members/${btn.dataset.id}`, { method: "DELETE" });
        toast("成员已移除", "success"); renderRoute();
      } catch (err) { toast(err.message, "error"); }
    };
  });
}

/* ============ Function points ============ */
function inContractLabel(v) {
  if (v === true) return badge("合同范围内", "green");
  if (v === false) return badge("不在默认范围", "gray");
  return badge("合同待确认", "amber");
}

function functionFormHtml(fp = {}, fixedProjectId = null) {
  const statuses = state.meta.function_statuses;
  const priorities = state.meta.priorities;
  return `<form id="fp-form" class="form-grid">
    <label class="field"><span>所属项目 *</span><select name="project_id" id="fp-project" required>${projectSelectHtml(fp.project_id || fixedProjectId || (state.projects[0] && state.projects[0].id))}</select></label>
    <label class="field"><span>所属模块 *</span><select name="module_id" id="fp-module" required></select></label>
    <label class="field"><span>功能编号 *</span><input name="function_code" value="${esc(fp.function_code || "")}" ${fp.id ? "disabled" : ""} placeholder="例如 M-101 / D-001 / I-001" required /></label>
    <label class="field"><span>功能名称 *</span><input name="name" value="${esc(fp.name || "")}" required /></label>
    <label class="field"><span>优先级</span><select name="priority">${optionsHtml(priorities, fp.priority || "P2")}</select></label>
    <label class="field"><span>当前状态</span><select name="status">${optionsHtml(statuses, fp.status || "未实现")}</select></label>
    <label class="field"><span>是否属于合同范围</span><select name="in_contract">
      <option value="true" ${fp.in_contract === true ? "selected" : ""}>是</option>
      <option value="false" ${fp.in_contract === false ? "selected" : ""}>否</option>
      <option value="unknown" ${fp.in_contract === null || fp.in_contract === undefined ? "selected" : ""}>待确认</option>
    </select></label>
    <label class="field"><span>当前版本</span><input name="current_version" value="${esc(fp.current_version || "")}" placeholder="可选，例如 v1.0.0" /></label>
    <label class="field"><span>Owner 已确认规则/范围</span><select name="owner_confirmed"><option value="false" ${!fp.owner_confirmed ? "selected" : ""}>否</option><option value="true" ${fp.owner_confirmed ? "selected" : ""}>是</option></select></label>
    <div class="field"><span>功能描述</span><textarea name="description" placeholder="功能说明、业务背景">${esc(fp.description || "")}</textarea></div>
    <label class="field full"><span>验收标准 / 验收要点</span><textarea name="acceptance_criteria">${esc(fp.acceptance_criteria || "")}</textarea></label>
    <label class="field full"><span>备注</span><textarea name="remarks">${esc(fp.remarks || "")}</textarea></label>
    <div class="full modal-actions"><button type="button" class="btn ghost" id="cancel-fp">取消</button><button class="btn primary" type="submit">保存功能点</button></div>
  </form>`;
}

async function fillModuleOptions(projectSelect, moduleSelect, selectedModuleId) {
  const pid = projectSelect.value;
  moduleSelect.innerHTML = `<option value="">加载中...</option>`;
  try {
    const modules = await getProjectModules(pid, true);
    moduleSelect.innerHTML = modules.map((m) => `<option value="${m.id}" ${sameId(m.id, selectedModuleId) ? "selected" : ""}>${esc(m.name)}（${esc(m.code)}）</option>`).join("") || `<option value="">该项目暂无模块，请先添加模块</option>`;
  } catch (e) {
    moduleSelect.innerHTML = `<option value="">加载失败</option>`;
  }
}

function bindFunctionForm(root, fp = null) {
  const form = $("#fp-form", root);
  const projectSel = $("#fp-project", root);
  const moduleSel = $("#fp-module", root);
  fillModuleOptions(projectSel, moduleSel, fp ? fp.module_id : null);
  projectSel.addEventListener("change", () => fillModuleOptions(projectSel, moduleSel, null));
  $("#cancel-fp", root).onclick = () => { root.innerHTML = ""; };
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(form);
    const raw = Object.fromEntries(fd.entries());
    if (!raw.module_id) return toast("请选择所属模块", "error");
    const body = {
      project_id: Number(raw.project_id),
      module_id: Number(raw.module_id),
      name: raw.name.trim(),
      description: raw.description || null,
      priority: raw.priority,
      status: raw.status,
      in_contract: raw.in_contract === "unknown" ? null : raw.in_contract === "true",
      acceptance_criteria: raw.acceptance_criteria || null,
      current_version: raw.current_version || null,
      remarks: raw.remarks || null,
      owner_confirmed: raw.owner_confirmed === "true",
    };
    if (!fp) body.function_code = raw.function_code.trim();
    try {
      if (fp) await api(`/api/function-points/${fp.id}`, { method: "PATCH", body });
      else await api("/api/function-points", { method: "POST", body });
      root.innerHTML = "";
      toast(fp ? "功能点已更新" : "功能点已创建", "success");
      renderRoute();
    } catch (err) { toast(err.message, "error"); }
  });
}

async function renderFunctions(page, params) {
  const projectId = params.get("project_id") || "";
  const moduleId = params.get("module_id") || "";
  const status = params.get("status") || "";
  const priority = params.get("priority") || "";
  const inContract = params.get("in_contract") || "";
  const keyword = params.get("keyword") || "";

  if (!state.projects.length) await refreshProjects();
  const qs = new URLSearchParams();
  if (projectId) qs.set("project_id", projectId);
  if (moduleId) qs.set("module_id", moduleId);
  if (status) qs.set("status", status);
  if (priority) qs.set("priority", priority);
  if (inContract) qs.set("in_contract", inContract);
  if (keyword) qs.set("keyword", keyword);
  qs.set("limit", "1000");
  const [data, modules] = await Promise.all([
    api(`/api/function-points?${qs.toString()}`),
    projectId ? getProjectModules(projectId, true) : Promise.resolve([]),
  ]);

  page.innerHTML = `
    <div class="page-head">
      <div><h1>功能点管理</h1><p>功能点是长期业务需求，独立于工单管理；一个功能点可关联多个开发/修复/测试工单。</p></div>
      ${canManage() ? `<button class="btn primary" id="new-fp-btn">＋ 新增功能点</button>` : ""}
    </div>
    <div class="card">
      <form id="fp-filter" class="filter-row">
        <label class="filter-item"><span>项目</span><select name="project_id">${projectSelectHtml(projectId, true)}</select></label>
        <label class="filter-item"><span>模块</span><select name="module_id" id="filter-module">
          <option value="">全部模块</option>
          ${modules.map((m) => `<option value="${m.id}" ${sameId(m.id, moduleId) ? "selected" : ""}>${esc(m.name)}</option>`).join("")}
        </select></label>
        <label class="filter-item"><span>状态</span><select name="status"><option value="">全部状态</option>${optionsHtml(state.meta.function_statuses, status)}</select></label>
        <label class="filter-item"><span>优先级</span><select name="priority"><option value="">全部</option>${optionsHtml(state.meta.priorities, priority)}</select></label>
        <label class="filter-item"><span>合同范围</span><select name="in_contract">
          <option value="">全部</option><option value="true" ${inContract === "true" ? "selected" : ""}>是</option><option value="false" ${inContract === "false" ? "selected" : ""}>否</option><option value="unknown" ${inContract === "unknown" ? "selected" : ""}>待确认</option>
        </select></label>
        <label class="filter-item" style="flex:1;min-width:180px"><span>关键词</span><input name="keyword" value="${esc(keyword)}" placeholder="编号 / 名称 / 验收要点 / 原始状态" /></label>
        <button class="btn primary" type="submit">筛选</button>
        <button class="btn ghost" type="button" id="fp-reset">重置</button>
      </form>
    </div>
    <div class="card">
      <div class="card-title-row"><div><h3 class="card-title">功能点列表</h3><div class="card-sub">共 ${data.total} 个，当前显示 ${data.items.length} 个</div></div></div>
      <div class="table-wrap" style="border:none">
        <table>
          <thead><tr><th>编号</th><th>功能名称</th><th>模块</th><th>状态</th><th>优先级</th><th>合同范围</th><th>版本</th><th>关联工单</th><th>操作</th></tr></thead>
          <tbody>
            ${data.items.map((fp) => `<tr>
              <td><a class="mono" href="#/functions/${fp.id}">${esc(fp.function_code)}</a></td>
              <td><a class="cell-main" href="#/functions/${fp.id}">${esc(fp.name)}</a><div class="cell-sub">${esc((fp.acceptance_criteria || "").slice(0, 64))}${(fp.acceptance_criteria || "").length > 64 ? "…" : ""}</div></td>
              <td>${esc(fp.module_name || "—")}</td>
              <td>${fnStatusBadge(fp.status)}${fp.source_status ? `<div class="cell-sub" title="${esc(fp.source_status)}">源：${esc(fp.source_status.slice(0, 22))}${fp.source_status.length > 22 ? "…" : ""}</div>` : ""}</td>
              <td>${priorityBadge(fp.priority)}</td>
              <td>${inContractLabel(fp.in_contract)}</td>
              <td>${esc(fp.current_version || "—")}</td>
              <td>${fp.linked_work_order_count || 0}</td>
              <td><div class="actions"><a class="btn ghost small" href="#/functions/${fp.id}">详情</a>${canContribute() ? `<a class="btn ghost small" href="#/work-orders/new?project_id=${fp.project_id}&function_id=${fp.id}">建工单</a>` : ""}</div></td>
            </tr>`).join("") || `<tr><td colspan="9"><div class="empty-state"><strong>没有符合条件的功能点</strong>调整筛选条件或新增功能点。</div></td></tr>`}
          </tbody>
        </table>
      </div>
    </div>`;

  const filterForm = $("#fp-filter");
  const projSel = filterForm.project_id;
  projSel.addEventListener("change", async () => {
    const modSel = $("#filter-module");
    modSel.innerHTML = `<option value="">全部模块</option>`;
    if (projSel.value) {
      const mods = await getProjectModules(projSel.value, true);
      modSel.innerHTML += mods.map((m) => `<option value="${m.id}">${esc(m.name)}</option>`).join("");
    }
  });
  filterForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(filterForm).entries());
    const p = new URLSearchParams();
    Object.entries(fd).forEach(([k, v]) => { if (v) p.set(k, v); });
    location.hash = `#/functions${p.toString() ? "?" + p.toString() : ""}`;
  });
  $("#fp-reset").onclick = () => { location.hash = "#/functions"; };

  const newBtn = $("#new-fp-btn");
  if (newBtn) {
    newBtn.onclick = () => {
      const fp = { project_id: projectId ? Number(projectId) : undefined };
      const { root, close } = openModal("新增功能点", functionFormHtml(fp, projectId || null), true);
      $("#cancel-fp", root).onclick = close;
      bindFunctionForm(root, null);
    };
  }
}

async function renderFunctionDetail(page, functionId) {
  const fp = await api(`/api/function-points/${functionId}`);
  const linked = fp.linked_work_orders || [];
  page.innerHTML = `
    <div class="breadcrumb"><a href="#/functions">功能点</a> / <a href="#/projects/${fp.project_id}">${esc(fp.project_name || "")}</a> / ${esc(fp.function_code)}</div>
    <div class="page-head">
      <div>
        <span class="project-code">${esc(fp.function_code)}</span> ${fnStatusBadge(fp.status)} ${priorityBadge(fp.priority)} ${inContractLabel(fp.in_contract)}
        <h1>${esc(fp.name)}</h1>
        <p>${esc(fp.project_name || "")} / ${esc(fp.module_name || "")}</p>
      </div>
      <div class="actions">
        ${canManage() ? `<button class="btn ghost" id="edit-fp-btn">编辑功能点</button>` : ""}
        ${canContribute() ? `<a class="btn primary" href="#/work-orders/new?project_id=${fp.project_id}&function_id=${fp.id}">＋ 新建关联工单</a>` : ""}
      </div>
    </div>
    <div class="grid-2">
      <div class="card">
        <div class="card-title-row"><h3 class="card-title">功能点信息</h3></div>
        <div class="detail-grid">
          <div class="detail-item"><span class="detail-label">所属项目</span><span class="detail-value"><a href="#/projects/${fp.project_id}">${esc(fp.project_name || "—")}</a></span></div>
          <div class="detail-item"><span class="detail-label">所属模块</span><span class="detail-value"><a href="#/functions?project_id=${fp.project_id}&module_id=${fp.module_id}">${esc(fp.module_name || "—")}</a></span></div>
          <div class="detail-item"><span class="detail-label">当前版本</span><span class="detail-value">${esc(fp.current_version || "—")}</span></div>
          <div class="detail-item"><span class="detail-label">Owner 已确认</span><span class="detail-value">${fp.owner_confirmed ? "是" : "否"}</span></div>
          <div class="detail-item full"><span class="detail-label">功能描述</span><span class="detail-value">${nl2br(fp.description)}</span></div>
          <div class="detail-item full"><span class="detail-label">验收标准 / 验收要点</span><span class="detail-value">${nl2br(fp.acceptance_criteria)}</span></div>
          <div class="detail-item full"><span class="detail-label">备注</span><span class="detail-value">${nl2br(fp.remarks)}</span></div>
        </div>
      </div>
      <div class="card">
        <div class="card-title-row"><h3 class="card-title">清单来源</h3><span class="badge gray">原样保留</span></div>
        <div class="detail-grid">
          <div class="detail-item full"><span class="detail-label">来源文件</span><span class="detail-value">${esc(fp.source_file || "手工创建")}</span></div>
          <div class="detail-item full"><span class="detail-label">来源章节</span><span class="detail-value">${esc(fp.source_section || "—")}</span></div>
          <div class="detail-item full"><span class="detail-label">清单原始状态（source_status）</span><span class="detail-value">${esc(fp.source_status || "—")}</span></div>
          <div class="detail-item"><span class="detail-label">创建时间</span><span class="detail-value">${fmtDateTime(fp.created_at)}</span></div>
          <div class="detail-item"><span class="detail-label">更新时间</span><span class="detail-value">${fmtDateTime(fp.updated_at)}</span></div>
        </div>
        <div class="section-note" style="margin-top:14px">规范状态为导入时的保守映射；不自动标记「已验收」，原始状态全文保留用于追溯。</div>
      </div>
    </div>
    <div class="card">
      <div class="card-title-row"><div><h3 class="card-title">关联工单（${linked.length}）</h3><div class="card-sub">一个功能点可以对应多个开发、修复、测试或部署工单</div></div></div>
      <div class="table-wrap" style="border:none">
        <table>
          <thead><tr><th>工单号</th><th>标题</th><th>类型</th><th>开发状态</th><th>Owner 验收</th></tr></thead>
          <tbody>
            ${linked.map((wo) => `<tr>
              <td><a class="mono" href="#/work-orders/${wo.id}">${esc(wo.work_order_no)}</a></td>
              <td>${esc(wo.title)}</td><td>${esc(wo.type)}</td><td>${woStatusBadge(wo.status)}</td><td>${ownerBadge(wo.owner_acceptance_status)}</td>
            </tr>`).join("") || `<tr><td colspan="5"><div class="empty-state">暂无关联工单</div></td></tr>`}
          </tbody>
        </table>
      </div>
    </div>`;
  const editBtn = $("#edit-fp-btn");
  if (editBtn) {
    editBtn.onclick = () => {
      const { root, close } = openModal("编辑功能点", functionFormHtml(fp), true);
      $("#cancel-fp", root).onclick = close;
      bindFunctionForm(root, fp);
    };
  }
}

/* ============ Work orders ============ */
function fnCheckboxHtml(functions, checkedIds = [], search = "") {
  const q = search.trim().toLowerCase();
  const filtered = functions.filter((f) => !q || `${f.function_code} ${f.name}`.toLowerCase().includes(q));
  if (!filtered.length) return `<div class="empty-state" style="grid-column:1/-1">没有匹配的功能点</div>`;
  return filtered.map((f) => `<label class="check-item">
    <input type="checkbox" name="function_ids" value="${f.id}" ${checkedIds.map(Number).includes(f.id) ? "checked" : ""} />
    <span><span class="fp-code">${esc(f.function_code)}</span>${esc(f.name)} <span class="cell-sub">· ${esc(f.module_name || "")}</span></span>
  </label>`).join("");
}

async function renderWorkOrders(page, params) {
  const projectId = params.get("project_id") || "";
  const status = params.get("status") || "";
  const owner = params.get("owner_acceptance_status") || "";
  const type = params.get("type") || "";
  const keyword = params.get("keyword") || "";
  if (!state.projects.length) await refreshProjects();
  const qs = new URLSearchParams();
  if (projectId) qs.set("project_id", projectId);
  if (status) qs.set("status", status);
  if (owner) qs.set("owner_acceptance_status", owner);
  if (type) qs.set("type", type);
  if (keyword) qs.set("keyword", keyword);
  qs.set("limit", "500");
  const data = await api(`/api/work-orders?${qs.toString()}`);
  const labels = state.meta.owner_acceptance_labels;

  page.innerHTML = `
    <div class="page-head">
      <div><h1>开发工单</h1><p>工单是完成功能点的具体开发任务；开发状态与 Owner 验收状态分开记录。</p></div>
      ${canContribute() ? `<a class="btn primary" href="#/work-orders/new${projectId ? `?project_id=${projectId}` : ""}">＋ 新建工单</a>` : ""}
    </div>
    <div class="card">
      <form id="wo-filter" class="filter-row">
        <label class="filter-item"><span>项目</span><select name="project_id">${projectSelectHtml(projectId, true)}</select></label>
        <label class="filter-item"><span>开发状态</span><select name="status"><option value="">全部状态</option>${optionsHtml(state.meta.work_order_statuses, status)}</select></label>
        <label class="filter-item"><span>Owner 验收</span><select name="owner_acceptance_status"><option value="">全部</option>${optionsHtml(state.meta.owner_acceptance_statuses, owner, labels)}</select></label>
        <label class="filter-item"><span>类型</span><select name="type"><option value="">全部类型</option>${optionsHtml(state.meta.work_order_types, type)}</select></label>
        <label class="filter-item" style="flex:1;min-width:180px"><span>关键词</span><input name="keyword" value="${esc(keyword)}" placeholder="工单号 / 标题 / Agent / SHA" /></label>
        <button class="btn primary" type="submit">筛选</button>
        <button class="btn ghost" type="button" id="wo-reset">重置</button>
      </form>
    </div>
    <div class="card">
      <div class="card-title-row"><div><h3 class="card-title">工单列表</h3><div class="card-sub">共 ${data.total} 个，当前显示 ${data.items.length} 个</div></div></div>
      <div class="table-wrap" style="border:none">
        <table>
          <thead><tr><th>工单</th><th>项目 / 模块</th><th>类型</th><th>开发状态</th><th>Owner 验收</th><th>负责人 / 执行 Agent</th><th>提交 SHA</th><th>更新时间</th><th>操作</th></tr></thead>
          <tbody>
            ${data.items.map((wo) => `<tr>
              <td><a class="mono" href="#/work-orders/${wo.id}">${esc(wo.work_order_no)}</a><div class="cell-main">${esc(wo.title)}</div><div class="cell-sub">${(wo.functions || []).map((f) => esc(f.function_code)).join(", ") || "未关联功能点"}</div></td>
              <td>${esc(wo.project_name || "—")}<div class="cell-sub">${esc(wo.module_name || "不限模块")}</div></td>
              <td>${badge(wo.type, "gray")}</td>
              <td>${woStatusBadge(wo.status)}</td>
              <td>${ownerBadge(wo.owner_acceptance_status)}</td>
              <td>${esc(wo.owner_name || "—")}<div class="cell-sub">${esc(wo.executor_agent || "—")}</div></td>
              <td>${wo.commit_sha ? `<span class="mono">${esc(wo.commit_sha.slice(0, 12))}</span>` : "—"}</td>
              <td>${fmtDateTime(wo.updated_at)}</td>
              <td><a class="btn ghost small" href="#/work-orders/${wo.id}">查看</a></td>
            </tr>`).join("") || `<tr><td colspan="9"><div class="empty-state"><strong>暂无工单</strong>${canContribute() ? "点击「新建工单」登记开发任务。" : "当前账号为只读权限。"}</div></td></tr>`}
          </tbody>
        </table>
      </div>
    </div>`;

  const form = $("#wo-filter");
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const p = new URLSearchParams();
    Object.entries(Object.fromEntries(new FormData(form).entries())).forEach(([k, v]) => { if (v) p.set(k, v); });
    location.hash = `#/work-orders${p.toString() ? "?" + p.toString() : ""}`;
  });
  $("#wo-reset").onclick = () => { location.hash = "#/work-orders"; };
}

async function renderWorkOrderForm(page, params) {
  if (!state.projects.length) await refreshProjects();
  if (!state.users.length) await refreshUsers();
  const presetProject = params.get("project_id") || String((state.projects[0] && state.projects[0].id) || "");
  const presetFunction = params.get("function_id") || "";
  const checkedIds = presetFunction ? [Number(presetFunction)] : [];

  page.innerHTML = `
    <div class="breadcrumb"><a href="#/work-orders">开发工单</a> / 新建工单</div>
    <div class="page-head"><div><h1>新建工单</h1><p>将具体开发任务关联到一个或多个功能点，记录执行 Agent、交付分支与测试结果。</p></div></div>
    <div class="card">
      <form id="wo-form" class="form-grid">
        <label class="field full"><span>工单标题 *</span><input name="title" placeholder="例如：WO-MORRISHK-ADMIN-02-STAGE2C-UI-ENABLE" required /></label>
        <label class="field"><span>所属项目 *</span><select name="project_id" id="wo-project" required>${projectSelectHtml(presetProject)}</select></label>
        <label class="field"><span>所属模块</span><select name="module_id" id="wo-module"><option value="">不限定模块</option></select></label>
        <label class="field"><span>工单类型 *</span><select name="type">${optionsHtml(state.meta.work_order_types, "开发")}</select></label>
        <label class="field"><span>优先级</span><select name="priority">${optionsHtml(state.meta.priorities, "P2")}</select></label>
        <label class="field"><span>开发状态</span><select name="status">${optionsHtml(state.meta.work_order_statuses, "待处理")}</select></label>
        <label class="field"><span>执行 Agent</span><input name="executor_agent" placeholder="例如 MainAgent / ReviewAgent / Gemini" /></label>
        <label class="field"><span>工单负责人</span><select name="owner_id">${userSelectHtml("", "未指定")}</select></label>
        <label class="field"><span>计划开始</span><input type="date" name="plan_start_date" /></label>
        <label class="field"><span>计划完成</span><input type="date" name="plan_end_date" /></label>
        <label class="field"><span>实施分支</span><input name="implementation_branch" placeholder="可选，例如 feature/xxx" /></label>
        <label class="field"><span>提交 SHA</span><input name="commit_sha" placeholder="可选，交付时填写" /></label>
        <div class="field full"><span>任务描述</span><textarea name="description" placeholder="任务范围、验收要求、边界说明"></textarea></div>
        <div class="field full">
          <span>关联功能点（可多选，可不选；按项目自动过滤）</span>
          <input id="fp-search" placeholder="搜索功能点编号或名称..." style="margin-bottom:8px;border:1px solid #d5dbe8;border-radius:8px;padding:8px 10px" />
          <div id="fp-checks" class="checks"><div class="empty-state" style="grid-column:1/-1">加载中...</div></div>
        </div>
        <div class="full modal-actions" style="justify-content:flex-start"><a class="btn ghost" href="#/work-orders">取消</a><button class="btn primary" type="submit">创建工单</button></div>
      </form>
    </div>`;

  const projectSel = $("#wo-project");
  const moduleSel = $("#wo-module");
  const fpChecks = $("#fp-checks");
  const fpSearch = $("#fp-search");
  let projectFunctions = [];

  async function loadProjectContext(pid, keepChecked = []) {
    moduleSel.innerHTML = `<option value="">不限定模块</option>`;
    fpChecks.innerHTML = `<div class="empty-state" style="grid-column:1/-1">加载中...</div>`;
    try {
      const [mods, fps] = await Promise.all([getProjectModules(pid, true), getProjectFunctions(pid)]);
      moduleSel.innerHTML += mods.map((m) => `<option value="${m.id}">${esc(m.name)}</option>`).join("");
      projectFunctions = fps;
      fpChecks.innerHTML = fnCheckboxHtml(projectFunctions, keepChecked, fpSearch.value);
    } catch (err) {
      fpChecks.innerHTML = `<div class="empty-state" style="grid-column:1/-1">功能点加载失败：${esc(err.message)}</div>`;
    }
  }
  await loadProjectContext(projectSel.value, checkedIds);
  projectSel.addEventListener("change", () => loadProjectContext(projectSel.value, []));
  fpSearch.addEventListener("input", () => {
    const checked = $$('input[name="function_ids"]:checked', fpChecks).map((el) => Number(el.value));
    fpChecks.innerHTML = fnCheckboxHtml(projectFunctions, checked, fpSearch.value);
  });

  $("#wo-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.target;
    const fd = new FormData(form);
    const raw = Object.fromEntries(fd.entries());
    const functionIds = $$('input[name="function_ids"]:checked', fpChecks).map((el) => Number(el.value));
    const body = {
      project_id: Number(raw.project_id),
      module_id: raw.module_id ? Number(raw.module_id) : null,
      title: raw.title.trim(),
      description: raw.description || null,
      type: raw.type,
      priority: raw.priority,
      executor_agent: raw.executor_agent || null,
      owner_id: raw.owner_id ? Number(raw.owner_id) : null,
      status: raw.status,
      plan_start_date: raw.plan_start_date || null,
      plan_end_date: raw.plan_end_date || null,
      implementation_branch: raw.implementation_branch || null,
      commit_sha: raw.commit_sha || null,
      function_ids: functionIds,
    };
    try {
      const created = await api("/api/work-orders", { method: "POST", body });
      toast("工单创建成功", "success");
      go(`#/work-orders/${created.id}`);
    } catch (err) { toast(err.message, "error"); }
  });
}

function woGeneralEditHtml(wo, modules, functions) {
  const checked = (wo.functions || []).map((f) => f.id);
  return `<form id="wo-edit-form" class="form-grid">
    <label class="field full"><span>工单标题 *</span><input name="title" value="${esc(wo.title)}" required /></label>
    <label class="field"><span>所属模块</span><select name="module_id"><option value="">不限定模块</option>${modules.map((m) => `<option value="${m.id}" ${sameId(m.id, wo.module_id) ? "selected" : ""}>${esc(m.name)}</option>`).join("")}</select></label>
    <label class="field"><span>工单类型</span><select name="type">${optionsHtml(state.meta.work_order_types, wo.type)}</select></label>
    <label class="field"><span>优先级</span><select name="priority">${optionsHtml(state.meta.priorities, wo.priority)}</select></label>
    <label class="field"><span>工单负责人</span><select name="owner_id">${userSelectHtml(wo.owner_id, "未指定")}</select></label>
    <label class="field"><span>执行 Agent</span><input name="executor_agent" value="${esc(wo.executor_agent || "")}" /></label>
    <label class="field"><span>计划开始</span><input type="date" name="plan_start_date" value="${esc(wo.plan_start_date || "")}" /></label>
    <label class="field"><span>计划完成</span><input type="date" name="plan_end_date" value="${esc(wo.plan_end_date || "")}" /></label>
    <label class="field"><span>实际完成</span><input type="date" name="actual_end_date" value="${esc(wo.actual_end_date || "")}" /></label>
    <label class="field"><span>实施分支</span><input name="implementation_branch" value="${esc(wo.implementation_branch || "")}" /></label>
    <label class="field"><span>提交 SHA</span><input name="commit_sha" value="${esc(wo.commit_sha || "")}" /></label>
    <label class="field"><span>Reviewer 结果</span><input name="reviewer_result" value="${esc(wo.reviewer_result || "")}" /></label>
    <div class="field full"><span>任务描述</span><textarea name="description">${esc(wo.description || "")}</textarea></div>
    <div class="field full"><span>测试结果</span><textarea name="test_result">${esc(wo.test_result || "")}</textarea></div>
    <div class="field full"><span>关联功能点</span><div class="checks" id="wo-edit-fp-checks">${fnCheckboxHtml(functions, checked)}</div></div>
    <div class="full modal-actions"><button type="button" class="btn ghost" id="cancel-wo-edit">取消</button><button class="btn primary" type="submit">保存修改</button></div>
  </form>`;
}

async function renderWorkOrderDetail(page, workOrderId) {
  const wo = await api(`/api/work-orders/${workOrderId}`);
  if (!state.users.length) await refreshUsers();
  const modules = await getProjectModules(wo.project_id, true);
  const functions = await getProjectFunctions(wo.project_id);
  const logs = wo.logs || [];
  const attachments = wo.attachments || [];
  const labels = state.meta.owner_acceptance_labels;

  page.innerHTML = `
    <div class="breadcrumb"><a href="#/work-orders">开发工单</a> / <span class="mono">${esc(wo.work_order_no)}</span></div>
    <div class="page-head">
      <div>
        <h1>${esc(wo.title)}</h1>
        <p><span class="mono">${esc(wo.work_order_no)}</span> · ${esc(wo.project_name || "")} ${wo.module_name ? "/ " + esc(wo.module_name) : ""} · 创建人 ${esc(wo.creator_name || "—")} · ${fmtDateTime(wo.created_at)}</p>
        <div class="chips" style="margin-top:8px">${woStatusBadge(wo.status)}${ownerBadge(wo.owner_acceptance_status)}${badge(wo.type, "gray")}${priorityBadge(wo.priority)}</div>
      </div>
      <div class="actions">
        ${canContribute() ? `<button class="btn ghost" id="edit-wo-btn">编辑工单</button>` : ""}
        ${canContribute() ? `<button class="btn primary" id="change-status-btn">变更开发状态</button>` : ""}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="card-title-row"><h3 class="card-title">基本信息</h3></div>
        <div class="detail-grid">
          <div class="detail-item"><span class="detail-label">所属项目</span><span class="detail-value"><a href="#/projects/${wo.project_id}">${esc(wo.project_name || "—")}</a></span></div>
          <div class="detail-item"><span class="detail-label">所属模块</span><span class="detail-value">${esc(wo.module_name || "不限定模块")}</span></div>
          <div class="detail-item"><span class="detail-label">工单类型 / 优先级</span><span class="detail-value">${esc(wo.type)} / ${esc(wo.priority)}</span></div>
          <div class="detail-item"><span class="detail-label">工单负责人</span><span class="detail-value">${esc(wo.owner_name || "—")}</span></div>
          <div class="detail-item"><span class="detail-label">执行 Agent</span><span class="detail-value">${esc(wo.executor_agent || "—")}</span></div>
          <div class="detail-item"><span class="detail-label">计划日期</span><span class="detail-value">${fmtDate(wo.plan_start_date)} ~ ${fmtDate(wo.plan_end_date)}</span></div>
          <div class="detail-item"><span class="detail-label">实际完成日期</span><span class="detail-value">${fmtDate(wo.actual_end_date)}</span></div>
          <div class="detail-item"><span class="detail-label">最近更新</span><span class="detail-value">${fmtDateTime(wo.updated_at)}</span></div>
          <div class="detail-item full"><span class="detail-label">任务描述</span><span class="detail-value">${nl2br(wo.description)}</span></div>
          <div class="detail-item full"><span class="detail-label">关联功能点（${(wo.functions || []).length}）</span>
            <div class="chips">${(wo.functions || []).map((f) => `<a class="badge blue" href="#/functions/${f.id}" style="text-decoration:none">${esc(f.function_code)} ${esc(f.name)}</a>`).join("") || `<span class="cell-sub">未关联功能点</span>`}</div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-title-row"><h3 class="card-title">交付与审核信息</h3>${canContribute() ? `<button class="btn ghost small" id="edit-delivery-btn">编辑交付信息</button>` : ""}</div>
        <div class="detail-grid">
          <div class="detail-item"><span class="detail-label">实施分支</span><span class="detail-value mono">${esc(wo.implementation_branch || "—")}</span></div>
          <div class="detail-item"><span class="detail-label">提交 SHA</span><span class="detail-value mono">${esc(wo.commit_sha || "—")}</span></div>
          <div class="detail-item full"><span class="detail-label">测试结果</span><span class="detail-value">${nl2br(wo.test_result)}</span></div>
          <div class="detail-item full"><span class="detail-label">Reviewer 结果</span><span class="detail-value">${esc(wo.reviewer_result || "—")}</span></div>
        </div>
        <div class="section-note" style="margin-top:14px">交付信息用于记录固定提交、测试日志、复核结论与交付包位置；可在附件区上传交付包、测试报告。</div>
      </div>
    </div>

    <div class="card owner-box">
      <div class="card-title-row">
        <div><h3 class="card-title">Owner 验收（独立状态）</h3><div class="card-sub">Owner 验收状态与 Agent 开发状态分开记录，互不覆盖</div></div>
        ${canContribute() ? `<button class="btn ghost small" id="owner-accept-btn">更新 Owner 验收</button>` : ""}
      </div>
      <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:10px">
        <span class="badge owner-badge-big ${OWNER_CLASS[wo.owner_acceptance_status] || "gray"}">${esc(labels[wo.owner_acceptance_status] || wo.owner_acceptance_status)}</span>
        <span class="cell-sub">验收时间：${fmtDateTime(wo.owner_accepted_at)}</span>
      </div>
      <div class="detail-value">${nl2br(wo.owner_acceptance_note)}</div>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="card-title-row"><div><h3 class="card-title">处理记录（${logs.length}）</h3><div class="card-sub">工单创建、状态变更、验收、交付与评论记录</div></div></div>
        ${canContribute() ? `<form id="log-form" style="display:flex;gap:8px;margin-bottom:14px">
          <input name="note" placeholder="添加处理记录 / 备注..." style="flex:1;border:1px solid #d5dbe8;border-radius:8px;padding:9px 10px" required />
          <button class="btn primary" type="submit">添加记录</button>
        </form>` : ""}
        <div class="log-list">
          ${logs.map((l) => `<div class="log-item">
            <div class="log-time">${fmtDateTime(l.created_at)}</div>
            <div><div class="log-meta">${esc(l.operator_name || "system")} · ${esc(l.action)}${l.from_status || l.to_status ? ` · ${esc(l.from_status || "-")} → ${esc(l.to_status || "-")}` : ""}</div><div class="log-note">${esc(l.note || "")}</div></div>
          </div>`).join("") || `<div class="empty-state">暂无处理记录</div>`}
        </div>
      </div>

      <div class="card">
        <div class="card-title-row"><div><h3 class="card-title">附件与交付包（${attachments.length}）</h3><div class="card-sub">支持上传测试日志、交付包、报告，记录文件 SHA-256</div></div></div>
        <div style="margin-bottom:14px">
          ${attachments.map((a) => `<div class="attachment-item">
            <div><div class="attachment-name">${esc(a.filename)} <span class="badge gray">${esc(a.category || "附件")}</span></div>
              <div class="attachment-meta">${a.size_bytes} 字节 · ${esc(a.uploader_name || "")} · ${fmtDateTime(a.created_at)}${a.description ? " · " + esc(a.description) : ""}<br/>SHA-256: <span class="mono">${esc(a.sha256 || "—")}</span></div></div>
            <a class="btn ghost small" href="${esc(a.download_url)}">下载</a>
          </div>`).join("") || `<div class="empty-state">暂无附件</div>`}
        </div>
        ${canContribute() ? `<form id="upload-form" style="display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--line);padding-top:12px">
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <label class="filter-item" style="flex:1;min-width:180px"><span>选择文件</span><input type="file" name="file" required /></label>
            <label class="filter-item"><span>分类</span><select name="category"><option>交付包</option><option>测试报告</option><option>测试日志</option><option>截图</option><option>设计文档</option><option>交付附件</option></select></label>
          </div>
          <input name="description" placeholder="附件说明（可选）" style="border:1px solid #d5dbe8;border-radius:8px;padding:8px 10px" />
          <div><button class="btn primary" type="submit">上传附件</button></div>
        </form>` : ""}
      </div>
    </div>`;

  if (canContribute()) {
    $("#change-status-btn").onclick = () => {
      const { root, close } = openModal("变更开发状态", `<form id="status-form" class="form-grid">
        <label class="field full"><span>当前开发状态</span><input value="${esc(wo.status)}" disabled /></label>
        <label class="field full"><span>变更为 *</span><select name="status">${optionsHtml(state.meta.work_order_statuses, wo.status)}</select></label>
        <div class="full section-note">这里只修改 Agent 开发状态，不修改 Owner 验收状态；状态变更会自动写入工单处理记录。</div>
        <div class="full modal-actions"><button type="button" class="btn ghost" id="cancel-status">取消</button><button class="btn primary" type="submit">确认变更</button></div>
      </form>`);
      $("#cancel-status", root).onclick = close;
      $("#status-form", root).addEventListener("submit", async (e) => {
        e.preventDefault();
        const status = new FormData(e.target).get("status");
        try {
          await api(`/api/work-orders/${wo.id}`, { method: "PATCH", body: { status } });
          close(); toast("开发状态已更新", "success"); renderRoute();
        } catch (err) { toast(err.message, "error"); }
      });
    };

    $("#owner-accept-btn").onclick = () => {
      const { root, close } = openModal("更新 Owner 验收", `<form id="owner-form" class="form-grid">
        <label class="field full"><span>Owner 验收状态 *</span><select name="owner_acceptance_status">${optionsHtml(state.meta.owner_acceptance_statuses, wo.owner_acceptance_status, labels)}</select></label>
        <label class="field full"><span>验收备注 / 披露事项</span><textarea name="owner_acceptance_note">${esc(wo.owner_acceptance_note || "")}</textarea></label>
        <div class="full section-note">Owner 验收状态独立于开发状态保存；验收通过时间由服务端记录。</div>
        <div class="full modal-actions"><button type="button" class="btn ghost" id="cancel-owner">取消</button><button class="btn primary" type="submit">保存验收结论</button></div>
      </form>`);
      $("#cancel-owner", root).onclick = close;
      $("#owner-form", root).addEventListener("submit", async (e) => {
        e.preventDefault();
        const raw = Object.fromEntries(new FormData(e.target).entries());
        try {
          await api(`/api/work-orders/${wo.id}`, { method: "PATCH", body: { owner_acceptance_status: raw.owner_acceptance_status, owner_acceptance_note: raw.owner_acceptance_note || null } });
          close(); toast("Owner 验收状态已更新", "success"); renderRoute();
        } catch (err) { toast(err.message, "error"); }
      });
    };

    $("#edit-wo-btn").onclick = () => {
      const { root, close } = openModal("编辑工单", woGeneralEditHtml(wo, modules, functions), true);
      $("#cancel-wo-edit", root).onclick = close;
      $("#wo-edit-form", root).addEventListener("submit", async (e) => {
        e.preventDefault();
        const raw = Object.fromEntries(new FormData(e.target).entries());
        const body = {
          title: raw.title.trim(),
          module_id: raw.module_id ? Number(raw.module_id) : null,
          type: raw.type, priority: raw.priority,
          owner_id: raw.owner_id ? Number(raw.owner_id) : null,
          executor_agent: raw.executor_agent || null,
          plan_start_date: raw.plan_start_date || null,
          plan_end_date: raw.plan_end_date || null,
          actual_end_date: raw.actual_end_date || null,
          implementation_branch: raw.implementation_branch || null,
          commit_sha: raw.commit_sha || null,
          reviewer_result: raw.reviewer_result || null,
          description: raw.description || null,
          test_result: raw.test_result || null,
          function_ids: $$('input[name="function_ids"]:checked', root).map((el) => Number(el.value)),
        };
        try {
          await api(`/api/work-orders/${wo.id}`, { method: "PATCH", body });
          close(); toast("工单已更新", "success"); renderRoute();
        } catch (err) { toast(err.message, "error"); }
      });
    };

    $("#edit-delivery-btn").onclick = () => {
      const { root, close } = openModal("编辑交付信息", `<form id="delivery-form" class="form-grid">
        <label class="field"><span>实施分支</span><input name="implementation_branch" value="${esc(wo.implementation_branch || "")}" /></label>
        <label class="field"><span>提交 SHA</span><input name="commit_sha" value="${esc(wo.commit_sha || "")}" /></label>
        <label class="field"><span>实际完成日期</span><input type="date" name="actual_end_date" value="${esc(wo.actual_end_date || "")}" /></label>
        <label class="field"><span>Reviewer 结果</span><input name="reviewer_result" value="${esc(wo.reviewer_result || "")}" placeholder="例如 PASS / PASS_WITH_DISCLOSURE / FAIL" /></label>
        <label class="field full"><span>测试结果</span><textarea name="test_result" placeholder="测试摘要、日志路径、回归结果">${esc(wo.test_result || "")}</textarea></label>
        <div class="full modal-actions"><button type="button" class="btn ghost" id="cancel-delivery">取消</button><button class="btn primary" type="submit">保存交付信息</button></div>
      </form>`);
      $("#cancel-delivery", root).onclick = close;
      $("#delivery-form", root).addEventListener("submit", async (e) => {
        e.preventDefault();
        const raw = Object.fromEntries(new FormData(e.target).entries());
        const body = {
          implementation_branch: raw.implementation_branch || null,
          commit_sha: raw.commit_sha || null,
          actual_end_date: raw.actual_end_date || null,
          reviewer_result: raw.reviewer_result || null,
          test_result: raw.test_result || null,
        };
        try {
          await api(`/api/work-orders/${wo.id}`, { method: "PATCH", body });
          close(); toast("交付信息已更新", "success"); renderRoute();
        } catch (err) { toast(err.message, "error"); }
      });
    };

    $("#log-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const note = new FormData(e.target).get("note").trim();
      if (!note) return;
      try {
        await api(`/api/work-orders/${wo.id}/logs`, { method: "POST", body: { note } });
        toast("处理记录已添加", "success"); renderRoute();
      } catch (err) { toast(err.message, "error"); }
    });

    $("#upload-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      if (!fd.get("file") || !fd.get("file").name) return toast("请选择文件", "error");
      try {
        await api(`/api/work-orders/${wo.id}/attachments`, { method: "POST", body: fd });
        toast("附件已上传", "success"); renderRoute();
      } catch (err) { toast(err.message, "error"); }
    });
  }
}

/* ============ Users ============ */
async function renderUsers(page) {
  await refreshUsers();
  const roleCodes = Object.keys(state.meta.role_definitions);
  const roles = state.users;
  const roleEditHtml = (u) => `<form id="user-form" class="form-grid">
    <label class="field"><span>用户名</span><input name="username" value="${esc(u.username || "")}" ${u.id ? "disabled" : ""} required /></label>
    <label class="field"><span>显示名称 *</span><input name="display_name" value="${esc(u.display_name || "")}" required /></label>
    <label class="field"><span>邮箱</span><input name="email" value="${esc(u.email || "")}" /></label>
    <label class="field"><span>手机</span><input name="phone" value="${esc(u.phone || "")}" /></label>
    <label class="field"><span>${u.id ? "重置密码（留空不修改）" : "初始密码 *"}</span><input name="password" type="password" ${u.id ? "" : "required"} placeholder="${u.id ? "留空保持不变" : "不少于 6 位"}" /></label>
    <label class="field"><span>账号状态</span><select name="status"><option value="1" ${u.status !== 0 ? "selected" : ""}>启用</option><option value="0" ${u.status === 0 ? "selected" : ""}>停用</option></select></label>
    <div class="field full"><span>角色（可多选）</span>
      <div style="display:flex;gap:14px;flex-wrap:wrap;padding:8px 0">
        ${roleCodes.map((code) => `<label style="display:flex;gap:6px;align-items:center"><input type="checkbox" name="role_codes" value="${code}" ${(u.roles || []).includes(code) ? "checked" : ""}/> ${esc(ROLE_LABELS[code] || code)}（${esc(code)}）</label>`).join("")}
      </div>
    </div>
    <div class="full modal-actions"><button type="button" class="btn ghost" id="cancel-user">取消</button><button class="btn primary" type="submit">保存用户</button></div>
  </form>`;

  page.innerHTML = `
    <div class="page-head">
      <div><h1>用户与角色</h1><p>角色权限：管理员 / 项目经理 / 开发执行 / 只读成员；界面按钮与后端权限双重控制。</p></div>
      ${isAdmin() ? `<button class="btn primary" id="new-user-btn">＋ 新建用户</button>` : ""}
    </div>
    <div class="card">
      <div class="card-title-row"><div><h3 class="card-title">用户列表</h3><div class="card-sub">共 ${roles.length} 个用户</div></div></div>
      <div class="table-wrap" style="border:none">
        <table>
          <thead><tr><th>用户名</th><th>显示名称</th><th>角色</th><th>邮箱 / 手机</th><th>状态</th><th>最近登录</th><th>操作</th></tr></thead>
          <tbody>
            ${roles.map((u) => `<tr>
              <td class="mono">${esc(u.username)}</td>
              <td class="cell-main">${esc(u.display_name)}</td>
              <td><div class="chips">${(u.roles || []).map((r) => badge(ROLE_LABELS[r] || r, r === "admin" ? "purple" : r === "manager" ? "blue" : r === "developer" ? "green" : "gray")).join("")}</div></td>
              <td>${esc(u.email || "—")}<div class="cell-sub">${esc(u.phone || "")}</div></td>
              <td>${u.status === 1 ? badge("启用", "green") : badge("停用", "red")}</td>
              <td>${fmtDateTime(u.last_login_at)}</td>
              <td>${isAdmin() ? `<button class="btn ghost small edit-user-btn" data-id="${u.id}">编辑</button>` : "—"}</td>
            </tr>`).join("")}
          </tbody>
        </table>
      </div>
    </div>
    <div class="card">
      <div class="card-title-row"><div><h3 class="card-title">角色权限说明</h3><div class="card-sub">后端接口权限以角色为准，只读成员无法通过直接调用接口写入</div></div></div>
      <div class="table-wrap" style="border:none">
        <table>
          <thead><tr><th>角色</th><th>说明</th><th>权限点</th></tr></thead>
          <tbody>
            ${roleCodes.map((code) => `<tr><td>${badge(ROLE_LABELS[code] || code, "blue")}<div class="cell-sub mono">${esc(code)}</div></td><td>${esc(state.meta.role_definitions[code] || "")}</td><td class="mono">${esc((state.meta.role_permissions[code] || []).join(", "))}</td></tr>`).join("")}
          </tbody>
        </table>
      </div>
    </div>`;

  const newBtn = $("#new-user-btn");
  if (newBtn) {
    newBtn.onclick = () => {
      const { root, close } = openModal("新建用户", roleEditHtml({ status: 1, roles: ["viewer"] }));
      $("#cancel-user", root).onclick = close;
      $("#user-form", root).addEventListener("submit", async (e) => {
        e.preventDefault();
        const raw = Object.fromEntries(new FormData(e.target).entries());
        const roleCodesChecked = $$('input[name="role_codes"]:checked', root).map((el) => el.value);
        const body = {
          username: raw.username.trim(), password: raw.password,
          display_name: raw.display_name.trim(), email: raw.email || null, phone: raw.phone || null,
          role_codes: roleCodesChecked,
        };
        try {
          await api("/api/users", { method: "POST", body });
          close(); toast("用户已创建", "success"); renderRoute();
        } catch (err) { toast(err.message, "error"); }
      });
    };
  }
  $$(".edit-user-btn").forEach((btn) => {
    btn.onclick = () => {
      const u = roles.find((x) => x.id === Number(btn.dataset.id));
      const { root, close } = openModal("编辑用户", roleEditHtml(u));
      $("#cancel-user", root).onclick = close;
      $("#user-form", root).addEventListener("submit", async (e) => {
        e.preventDefault();
        const raw = Object.fromEntries(new FormData(e.target).entries());
        const roleCodesChecked = $$('input[name="role_codes"]:checked', root).map((el) => el.value);
        if (!roleCodesChecked.length) return toast("至少选择一个角色", "error");
        const body = {
          display_name: raw.display_name.trim(), email: raw.email || null, phone: raw.phone || null,
          status: Number(raw.status), role_codes: roleCodesChecked,
        };
        if (raw.password) body.password = raw.password;
        try {
          await api(`/api/users/${u.id}`, { method: "PATCH", body });
          close(); toast("用户已更新", "success"); renderRoute();
        } catch (err) { toast(err.message, "error"); }
      });
    };
  });
}

/* ============ Boot ============ */
window.addEventListener("hashchange", () => { if (state.user) renderRoute(); });
document.addEventListener("DOMContentLoaded", () => {
  bindLogin();
  bootstrap();
});