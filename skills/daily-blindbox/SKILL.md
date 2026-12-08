---
name: daily-blindbox
description: 使用「每日盲盒巡逻 (Daily Blindbox)」MCP App 插件：打开交互式盲盒面板、按用户兴趣联网刷 B站 / GitHub / 学习与设计社区并发布新一期盲盒、配置本地 Obsidian / Markdown 笔记库路径，或为用户搭建每天定时自动开盲盒的后台任务。当用户说「打开每日盲盒」「帮我开一盒盲盒」「刷一点对我有帮助的内容」「配置盲盒笔记路径」或要求搭建每日信息盲盒定时巡逻时使用。
---

# Daily Blindbox（每日盲盒巡逻）

本插件提供一个原生 Antigravity MCP App 面板（服务名：`daily-blindbox_blindbox`），支持把 AI 联网精选的内容发布为可互动卡片清单；用户在面板中勾选、写备注后，点击「📥 一键存入 Obsidian」即可由本地服务直接写入指定 Markdown 笔记库，无需手动复制粘贴。

## 可用工具（`ServerName: "daily-blindbox_blindbox"`）

1. **`blindbox_open`**：打开「每日盲盒」交互面板（可传 `issue_id` 打开指定期数，不传默认最新一期）。
2. **`blindbox_publish`**：发布新一期盲盒精选并自动在面板展示（不会自动写进用户笔记库，等待用户在面板里勾选入库）。
3. **`blindbox_configure`**：查看或修改一键入库的本地笔记库路径（`vault_path`）与允许归档的子文件夹列表（`folders`）。

## 开一盒盲盒的标准流程

1. **确定主题**：使用用户指定的主题，或从用户兴趣方向池中随机抽取 1 个主主题（可附带 1 个跨界彩蛋）。
2. **真实搜刷（严禁编造链接或项目）**：使用内置 `search_web` 并行检索 B站（`bilibili.com`）、GitHub 与优质社区，挑出 **4–5 条**高干货内容（剔除标题党与水视频）。
   - GitHub 项目使用核实过的规范仓库 URL（`https://github.com/owner/repo`）。
   - B站内容若无稳定直接 BV 链接，使用精确的 B站搜索页 URL（`https://search.bilibili.com/all?keyword=...`，关键词 URL 编码），避免写入会过期的搜索引擎跳转链接。
3. **发布到交互面板**：调用 `blindbox_publish`，每条填写：
   - `platform`（如 `B站` / `GitHub` / `AI 工具` / `设计灵感`）
   - `tag`（简短领域标签）
   - `duration`（预估观看/阅读耗时）
   - `title`、`summary`、`for_user`（对用户的具体帮助）、`for_ai`（对 AI 协作的启发）、`url`（以及可选 `extra_link_label` / `extra_link_url`）
4. **严禁擅自写入笔记库**：只发布到面板，让用户自己勾选并点击「📥 一键存入 Obsidian」。
5. **简洁导读**：回复中用 3 分钟速览的方式列出本期主题与每条一句话亮点，提醒用户直接在面板中勾选入库即可。

## 为用户配置每日定时巡逻

当用户想每天自动开盲盒时，先阅读内置 `automation` skill，再参考插件根目录下的 `sidecar.example.json` 创建定时任务，并在 `agent_permissions.access_grants` 中仅授予：

- `mcp(daily-blindbox_blindbox/blindbox_publish)`
- `mcp(daily-blindbox_blindbox/blindbox_open)`
