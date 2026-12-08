# 📦 Daily Blindbox（每日盲盒巡逻）

一个为 **Google Antigravity** 打造的原生 **MCP App** 插件：让 AI 每天（或随时）替你去 B站、GitHub 与各类社区「开盲盒」刷真正有营养的内容，把筛选后的干货直接渲染成**可互动可视化卡片清单**——你勾中哪条、写句备注，点一下 **「📥 一键存入 Obsidian」** 就能直接落盘成规范的 Markdown 笔记，**彻底告别复制粘贴**。

---

## ✨ 为什么做这个插件？

- **AI 替你过滤噪音**：不再漫无目的地刷推荐流，每天随机开一个主题盲盒，3 分钟看 4–5 条真干货。
- **不擅自污染笔记库**：自动巡逻只把内容放进盲盒面板，**只有你勾选确认的条目才会写入 Obsidian**。
- **真正的一键直写**：基于 Antigravity 原生 MCP Apps 协议，前端按钮直接回调本机 Python 服务写入本地 Markdown，无需复制指令再粘回聊天框。
- **零依赖开箱即用**：后端纯 Python 标准库（Python 3.10+），前端已预打包为单文件 HTML，**不需要 `pip install` 也不需要 `npm install`**。
- **历史可回溯 + 合并防覆盖**：顶部下拉框随时翻看过去 60 期的盲盒；同一期分多次勾选存入同一目录会自动合并到同一篇笔记，不会互相覆盖。
- **自带笔记库设置与路径保护**：面板右上角点「⚙️ 笔记库设置」就能随时改 Obsidian 仓库路径与归档子目录，所有写入严格限制在你配置的合法子文件夹内（自动拦截 `../` 越界路径）。

---

## 🚀 最推荐用法：发一段提示词给 Antigravity 一键安装

把下面这段提示词直接复制发给你的 Antigravity，它会自动克隆安装、问清你的兴趣和 Obsidian 路径、配好定时巡逻，并立刻为你开第一盒盲盒：

```text
请帮我安装并配置开源的「每日盲盒巡逻 (daily-blindbox)」Antigravity 插件：
仓库地址：https://github.com/RadiantMouse/daily-blindbox

请按以下步骤一步步帮我完成：
1. 把这个仓库克隆安装到我的 Antigravity 插件目录（~/.gemini/config/plugins/daily-blindbox），如果本地已有同名目录先提醒我再处理。插件已经预打包好前端且仅依赖 Python 3.10+，不需要安装 npm 依赖。
2. 安装完成后，先简短问我 3 个问题帮我私人定制：
   - 我平时想让 AI 每天随机刷哪几个方向的内容？（比如 AI 工具、高效学习、编程开源、设计灵感、影视剪辑等，也可以完全随机）
   - 我本地的 Obsidian 仓库或 Markdown 笔记目录路径是什么？（没有 Obsidian 也可以用默认目录）
   - 我想每天几点自动跑一次盲盒巡逻？（或者只手动开盒）
3. 拿到我的回答后：
   - 调用 daily-blindbox 插件的 blindbox_configure 工具帮我把笔记库路径和归档子目录配置好；
   - 如果我需要每天定时跑，按照内置 automation 规范帮我创建「每日盲盒巡逻」定时任务（定时任务仅联网搜索并调用 blindbox_publish 发布到面板，绝不自动往我的笔记库写文件，只在我点面板里的「一键存入 Obsidian」时才写入）；
   - 最后马上替我试刷并发布今天的第一盒专属盲盒，打开「每日盲盒」面板让我直接体验勾选一键入库！
```

更多现成提示词（临时加开指定主题盲盒、自定义定时巡逻模板）见 [PROMPT.md](./PROMPT.md)。

---

## 🛠️ 手动安装（2 步完成）

### 前置条件
- 已安装 **Antigravity**
- 本机有 **Python 3.10+**（命令行可执行 `python`）

### 第 1 步：克隆到 Antigravity 插件目录

**Windows (PowerShell)：**
```powershell
git clone https://github.com/RadiantMouse/daily-blindbox.git "$HOME\.gemini\config\plugins\daily-blindbox"
```

> 如果国内网络遇到 `schannel` TLS 报错，可改用：`git -c http.sslBackend=openssl clone https://github.com/RadiantMouse/daily-blindbox.git "$HOME\.gemini\config\plugins\daily-blindbox"`

**macOS / Linux：**
```bash
git clone https://github.com/RadiantMouse/daily-blindbox.git ~/.gemini/config/plugins/daily-blindbox
```

Antigravity 会自动发现 `~/.gemini/config/plugins/` 下的插件，无需额外注册。

### 第 2 步：打开面板 & 配置你的笔记库路径

1. 在 Antigravity 左侧栏、右侧辅助面板「+」菜单中点开 **「每日盲盒」**，或直接对 AI 说「打开每日盲盒面板」。
2. 点击面板右上角 **「⚙️ 笔记库设置」**，填入你的 Obsidian 仓库路径（如 `D:/MyVault` 或 `~/Documents/Obsidian`）和想要的子目录名称，点「保存设置」。
3. （可选）如果要每天定时自动刷，将 [sidecar.example.json](./sidecar.example.json) 复制到 `~/.gemini/config/sidecars/daily-blindbox-radar/sidecar.json`，修改里面的时区、时间和主题池，再在 Antigravity 的 **Automations** 面板中手动开启即可。

---

## 📁 仓库结构

```text
daily-blindbox/
├── plugin.json                # Antigravity 插件元数据
├── mcp_config.json            # MCP Server 启动配置（纯 Python stdio）
├── assets/logo.svg            # 插件图标
├── scripts/
│   ├── mcp_server.py          # 零依赖 MCP App Server（JSON-RPC + ui:// 资源）
│   └── store.py               # 历史盲盒存储 + Obsidian Markdown 直写引擎
├── skills/daily-blindbox/
│   └── SKILL.md               # 插件自带 Skill，教会 AI 怎么刷盲盒与发布
├── ui/
│   ├── src/app.ts             # 面板交互源码（@modelcontextprotocol/ext-apps）
│   ├── src/app.css            # 主题自适应样式（兼容亮/暗主题与窄屏）
│   ├── build.py               # 单文件 HTML 内联脚本
│   ├── package.json           # 二次开发依赖声明
│   └── dist/app.html          # 预打包好的单文件前端（开箱即用）
├── sidecar.example.json       # 每日定时巡逻配置模板
├── PROMPT.md                  # 一键安装 / 手动加盒 / 定时巡逻提示词合集
└── LICENSE                    # MIT License
```

---

## 🔧 二次开发（修改面板界面）

仅在你想改 `ui/src/app.ts` 或 `ui/src/app.css` 时才需要 Node.js：

```bash
cd ui
npm install
npm run build
```

构建完成后会重新生成自包含的 `ui/dist/app.html`，重新打开「每日盲盒」面板即可看到最新界面。

---

## 📄 License

[MIT](./LICENSE)
