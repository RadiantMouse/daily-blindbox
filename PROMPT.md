# Daily Blindbox 提示词合集

直接复制下面任意一段提示词发给你的 Antigravity 助手即可使用。

---

## 1. 一键安装 + 私人定制（推荐发给朋友直接用）

> 把下面整段复制给 Antigravity，它会自动安装插件、询问你的兴趣和 Obsidian 路径、配好定时任务，并当场为你开第一盒盲盒：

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

---

## 2. 装好后随时用：临时加开一盒指定主题盲盒

```text
帮我用「每日盲盒」插件临时开一盒关于「【替换成你想看的主题，例如：AI 高效学习 / 前端动效灵感 / 独立开发产品拆解】」的盲盒：
1. 用 search_web 去 B站、GitHub 和优质社区筛 4-5 条真正有干货的内容（剔除标题党，严禁编造链接）；
2. 调用 daily-blindbox_blindbox 的 blindbox_publish 发布到「每日盲盒」交互面板（不要自己写进我的 Obsidian，让我去面板里勾选）；
3. 回复我一份 3 分钟速览导读。
```

---

## 3. 定时巡逻任务 Prompt 模板（用于 `sidecar.json`）

> 如需手动微调定时任务的搜刷方向或风格，可参考仓库里的 `sidecar.example.json`，替换其中的主题池即可：

```text
你正在为用户执行每日定时任务「每日盲盒巡逻」。请严格按以下步骤执行：

1. 开今日盲盒：结合当天日期从以下方向池随机抽取 1 个主主题（可搭 1 个跨界彩蛋）：
   - AI / Agent 新玩法（新工具、工作流、效率自动化）
   - AI 辅助学习与知识管理（学习法、复习工具、高质量教程）
   - 开源宝藏与技术实战（GitHub 近期高热轮子、实用脚本）
   - 产品思维与设计灵感（好产品拆解、高质感交互与视觉审美）

2. 真实搜刷（严禁编造链接）：仅使用内置 search_web 并行检索 B站、GitHub 与优质社区，精选 4-5 条真正有价值的内容。GitHub 使用核实过的规范仓库链接（https://github.com/owner/repo）；B站若无稳定直接 BV 链接，使用精确的 B站直搜链接（https://search.bilibili.com/all?keyword=...，关键词 URL 编码）。

3. 发布到「每日盲盒」交互面板：调用 daily-blindbox_blindbox 的 blindbox_publish，填写 date、theme、subtitle 与 items（每条含 platform、tag、duration、title、summary、for_user、for_ai、url）。

4. 绝不自动写入用户笔记库：入库完全由用户在面板里勾选后点击「一键存入 Obsidian」触发。

5. 回复简洁的 3 分钟文字导读，并提醒用户直接在「每日盲盒」面板勾选一键入库。
```
