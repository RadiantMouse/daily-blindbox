import { App, applyDocumentTheme, applyHostStyleVariables } from "@modelcontextprotocol/ext-apps";

interface Item {
  id: string;
  platform: string;
  tag: string;
  duration: string;
  title: string;
  summary: string;
  for_user?: string;
  for_ai?: string;
  url: string;
  extra_link_label?: string;
  extra_link_url?: string;
  note?: string;
  skipped?: boolean;
  saved?: boolean;
  saved_folder?: string;
  saved_path?: string;
}

interface Issue {
  id: string;
  date: string;
  theme: string;
  subtitle?: string;
  items: Item[];
}

interface Snapshot {
  issues: Issue[];
  activeIssueId: string;
  vaultPath: string;
  folders: string[];
}

let app: App | null = null;
let connected = false;
let canOpenLink = false;

let snapshot: Snapshot = {
  issues: [],
  activeIssueId: "",
  vaultPath: "~/Documents/DailyBlindbox",
  folders: ["每日盲盒收件箱"],
};
let activeIssueId = "";
let filter = "全部";
let folder = "每日盲盒收件箱";
let saving = false;
let showSettings = false;
let savingConfig = false;
let draftVaultPath = "";
let draftFoldersText = "";
const selected = new Set<string>();
const expanded = new Set<string>();
const noteDrafts: Record<string, string> = {};
let lastSavedPath = "";

const root = document.getElementById("root") as HTMLElement;

function esc(s: unknown): string {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function currentIssue(): Issue | undefined {
  return snapshot.issues.find((i) => i.id === activeIssueId) || snapshot.issues[0];
}

function showToast(msg: string, ok = true): void {
  let el = document.getElementById("toast");
  if (!el) {
    el = document.createElement("div");
    el.id = "toast";
    document.body.appendChild(el);
  }
  el.textContent = msg;
  el.className = ok ? "toast show" : "toast show err";
  window.clearTimeout((el as any)._t);
  (el as any)._t = window.setTimeout(() => el && (el.className = "toast"), 3400);
}

function applySnapshot(sc: Snapshot | undefined): void {
  if (!sc || !Array.isArray(sc.issues)) return;
  const issueChanged = sc.activeIssueId && sc.activeIssueId !== snapshot.activeIssueId;
  snapshot = sc;
  if (!activeIssueId || issueChanged || !sc.issues.some((i) => i.id === activeIssueId)) {
    activeIssueId = sc.activeIssueId || sc.issues[0]?.id || "";
    selected.clear();
  }
  if (sc.folders?.length && !sc.folders.includes(folder)) folder = sc.folders[0];
  if (!showSettings) {
    draftVaultPath = sc.vaultPath || "";
    draftFoldersText = (sc.folders || []).join(", ");
  }
  render();
}

async function callServer(name: string, args: Record<string, unknown> = {}): Promise<any> {
  if (!app || !connected) {
    showToast("当前为离线预览模式，无法写入", false);
    return null;
  }
  const res: any = await app.callServerTool({ name, arguments: args });
  if (res?.isError) {
    const msg = res?.content?.[0]?.text || "操作失败";
    throw new Error(msg);
  }
  const sc = res?.structuredContent;
  if (sc?.snapshot) applySnapshot(sc.snapshot);
  else if (sc?.issues) applySnapshot(sc);
  return sc;
}

function visibleItems(issue: Issue): Item[] {
  return issue.items.filter((it) => {
    if (filter === "全部") return true;
    if (filter === "已勾选") return selected.has(it.id);
    if (filter === "未入库") return !it.saved;
    return it.platform === filter;
  });
}

function renderCard(it: Item, idx: number, issueId: string): string {
  const isSel = selected.has(it.id);
  const isOpen = expanded.has(it.id) && !it.skipped;
  const note = noteDrafts[`${issueId}:${it.id}`] ?? it.note ?? "";
  const forUser = it.for_user || "";
  const forAi = it.for_ai || "";
  const cls = ["card", isSel ? "sel" : "", it.skipped ? "skip" : "", it.saved ? "saved" : ""].join(" ");
  return `
  <article class="${cls}">
    <label class="chk" title="勾选后可一键存入 Obsidian">
      <input type="checkbox" data-act="select" data-id="${esc(it.id)}" ${isSel ? "checked" : ""} ${it.skipped ? "disabled" : ""}/>
    </label>
    <div class="body">
      <div class="meta">
        <span class="pill strong">${esc(it.platform)}</span>
        <span class="pill">${esc(it.tag)}</span>
        <span class="muted">· ${esc(it.duration)}</span>
        ${it.saved ? `<span class="badge ok" title="${esc(it.saved_path)}">✓ 已入库 · ${esc(it.saved_folder)}</span>` : ""}
        ${it.skipped ? `<span class="badge warn">已跳过</span>` : ""}
        <button class="link-btn right" data-act="skip" data-id="${esc(it.id)}">${it.skipped ? "恢复" : "先跳过"}</button>
      </div>
      <h3>${idx + 1}. ${esc(it.title)}</h3>
      ${it.skipped ? "" : `<p class="summary">${esc(it.summary)}</p>`}
      ${
        isOpen
          ? `<div class="duo">
              <div class="box"><b>对你的帮助</b><p>${esc(forUser)}</p></div>
              <div class="box"><b>对 AI 协作的启发</b><p>${esc(forAi)}</p></div>
            </div>
            <input class="note" data-act="note" data-id="${esc(it.id)}" value="${esc(note)}" placeholder="写一句你的想法（入库时一并写进笔记，自动保存）"/>`
          : ""
      }
      <div class="actions">
        <button class="link" data-act="open" data-url="${esc(it.url)}">打开原页面 ↗</button>
        ${it.extra_link_url ? `<button class="link sub" data-act="open" data-url="${esc(it.extra_link_url)}">${esc(it.extra_link_label || "补充链接")}</button>` : ""}
        ${it.skipped ? "" : `<button class="link-btn right" data-act="expand" data-id="${esc(it.id)}">${isOpen ? "收起拆解 ▲" : "展开双视角拆解 ▼"}</button>`}
      </div>
    </div>
  </article>`;
}

function renderSettingsDrawer(): string {
  if (!showSettings) return "";
  return `
  <section class="settings">
    <div class="settings-head">
      <b>⚙️ 本地笔记库设置</b>
      <button class="link-btn" data-act="toggle-settings">收起</button>
    </div>
    <label class="field">
      <span>Obsidian / Markdown 根目录（绝对路径）</span>
      <input type="text" data-act="cfg-vault" value="${esc(draftVaultPath)}" placeholder="例如 D:/Obsidian/MyVault 或 ~/Documents/Obsidian" />
    </label>
    <label class="field">
      <span>归档子文件夹（逗号分隔）</span>
      <input type="text" data-act="cfg-folders" value="${esc(draftFoldersText)}" placeholder="每日盲盒收件箱, AI与效率工具, 学习与方法论" />
    </label>
    <div class="settings-actions">
      <span class="muted">写入范围严格限制在你设置的根目录子文件夹内。</span>
      <button class="primary-btn small" data-act="save-config" ${savingConfig ? "disabled" : ""}>
        ${savingConfig ? "保存中…" : "保存设置"}
      </button>
    </div>
  </section>`;
}

function render(): void {
  const issue = currentIssue();
  if (!issue) {
    root.innerHTML = `<div class="wrap">${renderSettingsDrawer()}<div class="empty">📦 还没有盲盒，让 AI 帮你开第一盒吧～</div></div>`;
    return;
  }
  const items = visibleItems(issue);
  const savedCount = issue.items.filter((i) => i.saved).length;
  const platforms = Array.from(new Set(issue.items.map((i) => i.platform)));
  const filters = ["全部", ...platforms, "未入库", "已勾选"];
  const countOf = (f: string) =>
    f === "全部" ? issue.items.length
    : f === "已勾选" ? selected.size
    : f === "未入库" ? issue.items.filter((i) => !i.saved).length
    : issue.items.filter((i) => i.platform === f).length;

  root.innerHTML = `
  <div class="wrap">
    <header class="hero">
      <div class="row">
        <span class="pill primary">📦 每日盲盒</span>
        <select class="issue-sel" data-act="issue" title="切换历史盲盒">
          ${snapshot.issues
            .map((i) => `<option value="${esc(i.id)}" ${i.id === issue.id ? "selected" : ""}>${esc(i.date)} · ${esc(i.theme)}</option>`)
            .join("")}
        </select>
        <button class="ghost right" data-act="toggle-settings" title="设置 Obsidian / Markdown 保存路径">⚙️ 笔记库设置</button>
      </div>
      <h1>${esc(issue.theme)}</h1>
      <p class="muted">${esc(issue.subtitle || "")}</p>
      <div class="stats">
        <div><span>本期精选</span><b>${issue.items.length}</b></div>
        <div><span>已勾选</span><b class="accent">${selected.size}</b></div>
        <div><span>已入库</span><b class="okc">${savedCount}</b></div>
      </div>
    </header>

    ${renderSettingsDrawer()}

    <div class="toolbar">
      <div class="chips">
        ${filters
          .map((f) => `<button class="chip ${f === filter ? "on" : ""}" data-act="filter" data-f="${esc(f)}">${esc(f)} <i>${countOf(f)}</i></button>`)
          .join("")}
      </div>
      <div class="quick">
        <button class="ghost" data-act="all">全选未入库</button>
        <button class="ghost" data-act="clear">清空</button>
      </div>
    </div>

    <main class="list">
      ${items.length ? items.map((it) => renderCard(it, issue.items.indexOf(it), issue.id)).join("") : `<div class="empty">当前筛选下没有条目～</div>`}
    </main>
    ${lastSavedPath ? `<div class="saved-tip">✅ 最近一次已写入：<code>${esc(lastSavedPath)}</code></div>` : ""}
  </div>

  <footer class="dock">
    <div class="dock-in">
      <span>已勾选 <b class="accent">${selected.size}</b> 条</span>
      <label class="muted">存到
        <select data-act="folder" title="目标路径：${esc(snapshot.vaultPath)}">
          ${snapshot.folders.map((f) => `<option ${f === folder ? "selected" : ""}>${esc(f)}</option>`).join("")}
        </select>
      </label>
      <button class="primary-btn" data-act="save" ${selected.size === 0 || saving ? "disabled" : ""}>
        ${saving ? "写入中…" : "📥 一键存入 Obsidian"}
      </button>
    </div>
  </footer>`;
}

async function saveSelected(): Promise<void> {
  const issue = currentIssue();
  if (!issue || selected.size === 0 || saving) return;
  saving = true;
  render();
  const notes: Record<string, string> = {};
  for (const it of issue.items) {
    const d = noteDrafts[`${issue.id}:${it.id}`];
    if (d !== undefined) notes[it.id] = d;
  }
  try {
    const sc = await callServer("blindbox_app_save_to_obsidian", {
      issue_id: issue.id,
      item_ids: Array.from(selected),
      folder,
      notes,
    });
    const r = sc?.saveResult;
    if (r?.ok) {
      lastSavedPath = r.filePath;
      selected.clear();
      showToast(`已存入笔记库 ✓ ${r.fileName}`);
    }
  } catch (e: any) {
    showToast(e?.message || "写入失败，请检查笔记库路径", false);
  } finally {
    saving = false;
    render();
  }
}

async function saveConfig(): Promise<void> {
  if (savingConfig) return;
  savingConfig = true;
  render();
  const folders = draftFoldersText
    .split(/[,，\n]/)
    .map((s) => s.trim())
    .filter(Boolean);
  try {
    await callServer("blindbox_app_save_config", {
      vault_path: draftVaultPath.trim(),
      folders: folders.length ? folders : undefined,
    });
    showSettings = false;
    showToast("笔记库设置已保存 ✓");
  } catch (e: any) {
    showToast(e?.message || "保存设置失败", false);
  } finally {
    savingConfig = false;
    render();
  }
}

document.addEventListener("click", async (ev) => {
  const t = (ev.target as HTMLElement)?.closest("[data-act]") as HTMLElement | null;
  if (!t) return;
  const act = t.dataset.act;

  if (act === "toggle-settings") {
    showSettings = !showSettings;
    if (showSettings) {
      draftVaultPath = snapshot.vaultPath || "";
      draftFoldersText = (snapshot.folders || []).join(", ");
    }
    render();
    return;
  }
  if (act === "save-config") { await saveConfig(); return; }

  const issue = currentIssue();
  if (!issue) return;

  if (act === "filter") { filter = t.dataset.f || "全部"; render(); return; }
  if (act === "expand") {
    const id = t.dataset.id!;
    expanded.has(id) ? expanded.delete(id) : expanded.add(id);
    render(); return;
  }
  if (act === "all") {
    issue.items.forEach((i) => { if (!i.saved && !i.skipped) selected.add(i.id); });
    render(); return;
  }
  if (act === "clear") { selected.clear(); render(); return; }
  if (act === "save") { await saveSelected(); return; }
  if (act === "skip") {
    const id = t.dataset.id!;
    const it = issue.items.find((i) => i.id === id);
    if (!it) return;
    selected.delete(id);
    it.skipped = !it.skipped;
    render();
    try { await callServer("blindbox_app_update_item", { issue_id: issue.id, item_id: id, skipped: it.skipped }); }
    catch { /* 离线时仅本地生效 */ }
    return;
  }
  if (act === "open") {
    const url = t.dataset.url || "";
    if (!url) return;
    if (app && connected && canOpenLink) {
      try { await app.openLink({ url }); return; } catch { /* fallthrough */ }
    }
    window.open(url, "_blank", "noopener");
  }
});

document.addEventListener("change", (ev) => {
  const t = ev.target as HTMLInputElement | HTMLSelectElement;
  const act = t?.dataset?.act;
  if (act === "select") {
    const id = t.dataset.id!;
    (t as HTMLInputElement).checked ? selected.add(id) : selected.delete(id);
    render();
  } else if (act === "folder") {
    folder = t.value;
  } else if (act === "issue") {
    activeIssueId = t.value;
    selected.clear();
    filter = "全部";
    render();
  } else if (act === "note") {
    const issue = currentIssue();
    if (!issue) return;
    void callServer("blindbox_app_update_item", { issue_id: issue.id, item_id: t.dataset.id!, note: t.value }).catch(() => {});
  }
});

document.addEventListener("input", (ev) => {
  const t = ev.target as HTMLInputElement;
  const act = t?.dataset?.act;
  if (act === "note") {
    const issue = currentIssue();
    if (issue) noteDrafts[`${issue.id}:${t.dataset.id}`] = t.value;
  } else if (act === "cfg-vault") {
    draftVaultPath = t.value;
  } else if (act === "cfg-folders") {
    draftFoldersText = t.value;
  }
});

async function boot(): Promise<void> {
  render();
  if (window.parent === window) return;
  try {
    app = new App({ name: "DailyBlindbox", version: "1.1.0" }, {});
    app.ontoolresult = (result: any) => applySnapshot(result?.structuredContent as Snapshot);
    app.onhostcontextchanged = (ctx: any) => {
      if (ctx?.theme) applyDocumentTheme(ctx.theme);
      if (ctx?.styles?.variables) applyHostStyleVariables(ctx.styles.variables);
    };
    await app.connect();
    connected = true;
    const caps = (app.getHostCapabilities() || {}) as Record<string, unknown>;
    canOpenLink = Boolean(caps.openLinks);
    const ctx = app.getHostContext() as any;
    if (ctx?.theme) applyDocumentTheme(ctx.theme);
    if (ctx?.styles?.variables) applyHostStyleVariables(ctx.styles.variables);
    if (!snapshot.issues.length) await callServer("blindbox_app_state");
  } catch {
    render();
  }
}

void boot();
