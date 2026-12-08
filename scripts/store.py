"""每日盲盒巡逻（Daily Blindbox）本地持久化存储与 Obsidian / Markdown 直写模块。

零第三方依赖，跨平台支持 Windows / macOS / Linux。
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

DEFAULT_FOLDERS = [
    "每日盲盒收件箱",
    "AI与效率工具",
    "学习与方法论",
    "设计与灵感",
]


def default_vault_dir() -> Path:
    env_dir = os.environ.get("BLINDBOX_VAULT_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser()
    return Path.home() / "Documents" / "DailyBlindbox"


def make_seed_issue() -> dict[str, Any]:
    today = datetime.now().strftime("%Y-%m-%d")
    now_iso = datetime.now().astimezone().isoformat(timespec="seconds")
    return {
        "id": f"{today}-welcome",
        "date": today,
        "theme": "欢迎开箱 · 每日盲盒工作台使用示例",
        "subtitle": "勾选想留下的卡片，点击底部「一键存入 Obsidian」即可直接写入本地 Markdown（可在右上角「笔记库设置」中修改保存路径）。",
        "created_at": now_iso,
        "items": [
            {
                "id": "item-1",
                "platform": "AI 工具",
                "tag": "知识库学习",
                "duration": "上手 5 分钟",
                "title": "Google NotebookLM：把教材 PDF 与网课逐字稿丢进去，问答全带原文出处",
                "summary": "基于你上传资料的专属 AI 学习室，支持生成学习指南、思维导图、闪卡测验与双人音频播客，大幅减少幻觉。",
                "for_user": "适合期末复习、论文精读和跨领域自学，把零散资料变成可提问、可自测的知识库。",
                "for_ai": "你可以先让 AI 帮你把网页或视频字幕整理成干净 Markdown，再丢进 NotebookLM 深入精读。",
                "url": "https://notebooklm.google.com/",
                "extra_link_label": "",
                "extra_link_url": "",
                "note": "",
                "skipped": False,
                "saved": False,
                "saved_folder": "",
                "saved_path": "",
            },
            {
                "id": "item-2",
                "platform": "GitHub",
                "tag": "间隔重复",
                "duration": "装插件 5 分钟",
                "title": "obsidian-spaced-repetition：在 Obsidian 笔记里直接写闪卡，按遗忘曲线自动复习",
                "summary": "无需切到外部软件，在 Markdown 里用简单语法标注问答或挖空，每天打开 Obsidian 就能刷复习卡片。",
                "for_user": "存进 Obsidian 的盲盒干货不再吃灰，重要概念顺手做成卡片就能真正记住。",
                "for_ai": "以后可以让 AI 在整理盲盒笔记时顺手附带 2-3 个自测问题，入库即复习。",
                "url": "https://github.com/st3v3nmw/obsidian-spaced-repetition",
                "extra_link_label": "",
                "extra_link_url": "",
                "note": "",
                "skipped": False,
                "saved": False,
                "saved_folder": "",
                "saved_path": "",
            },
            {
                "id": "item-3",
                "platform": "GitHub",
                "tag": "MCP Apps",
                "duration": "逛 3 分钟",
                "title": "modelcontextprotocol/ext-apps：本插件背后的 MCP Apps 交互协议规范",
                "summary": "让 MCP 工具自带交互式前端界面，前端可直接回调本地 MCP Server 执行文件写入、状态持久化等操作。",
                "for_user": "如果你想给自己的工作流定制类似「每日盲盒」的专属小面板，这是最直接的官方参考。",
                "for_ai": "AI 可以基于这套协议帮你把任何重复的日常流程做成可视化交互工具。",
                "url": "https://github.com/modelcontextprotocol/ext-apps",
                "extra_link_label": "",
                "extra_link_url": "",
                "note": "",
                "skipped": False,
                "saved": False,
                "saved_folder": "",
                "saved_path": "",
            },
        ],
    }


class BlindboxStore:
    def __init__(self, data_dir: Path, vault_dir: Path | None = None) -> None:
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.data_dir / "issues.json"
        self.config_path = self.data_dir / "config.json"
        self._cli_vault_dir = vault_dir
        self._ensure_initialized()

    def _ensure_initialized(self) -> None:
        if not self.config_path.exists():
            init_vault = self._cli_vault_dir or default_vault_dir()
            self._write_json(
                self.config_path,
                {
                    "vaultPath": str(init_vault),
                    "folders": list(DEFAULT_FOLDERS),
                },
            )
        if not self.db_path.exists():
            self._write_json(self.db_path, {"issues": [make_seed_issue()]})

    def _read_json(self, path: Path) -> dict[str, Any]:
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                return raw
        except Exception:
            pass
        return {}

    def _write_json(self, path: Path, data: dict[str, Any]) -> None:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)

    def get_config(self) -> dict[str, Any]:
        raw = self._read_json(self.config_path)
        raw_vault = str(raw.get("vaultPath") or "").strip()
        vault = (
            Path(raw_vault).expanduser()
            if raw_vault
            else (self._cli_vault_dir or default_vault_dir())
        )
        raw_folders = raw.get("folders")
        folders = (
            [self._clean_folder_name(f) for f in raw_folders if self._clean_folder_name(f)]
            if isinstance(raw_folders, list)
            else []
        )
        if not folders:
            folders = list(DEFAULT_FOLDERS)
        return {
            "vaultPath": str(vault),
            "folders": folders,
        }

    def update_config(
        self,
        *,
        vault_path: str | None = None,
        folders: list[str] | None = None,
    ) -> dict[str, Any]:
        cfg = self.get_config()
        if vault_path is not None:
            cleaned_vault = vault_path.strip()
            if not cleaned_vault:
                raise ValueError("笔记库路径不能为空")
            cfg["vaultPath"] = str(Path(cleaned_vault).expanduser())
        if folders is not None:
            cleaned_folders: list[str] = []
            for f in folders:
                name = self._clean_folder_name(str(f))
                if name and name not in cleaned_folders:
                    cleaned_folders.append(name)
            if not cleaned_folders:
                raise ValueError("至少需要保留 1 个有效的归档文件夹名称")
            cfg["folders"] = cleaned_folders[:20]
        self._write_json(self.config_path, cfg)
        return cfg

    def _read_db(self) -> dict[str, Any]:
        raw = self._read_json(self.db_path)
        if isinstance(raw.get("issues"), list):
            return raw
        return {"issues": [make_seed_issue()]}

    def snapshot(self, active_issue_id: str | None = None) -> dict[str, Any]:
        db = self._read_db()
        cfg = self.get_config()
        issues: list[dict[str, Any]] = db.get("issues", [])
        active_id = active_issue_id
        if not active_id or not any(i.get("id") == active_id for i in issues):
            active_id = issues[0]["id"] if issues else ""
        return {
            "issues": issues,
            "activeIssueId": active_id,
            "vaultPath": cfg["vaultPath"],
            "folders": cfg["folders"],
        }

    def publish_issue(
        self,
        *,
        date: str,
        theme: str,
        items: list[dict[str, Any]],
        subtitle: str = "",
    ) -> dict[str, Any]:
        db = self._read_db()
        issues: list[dict[str, Any]] = db.get("issues", [])
        now_iso = datetime.now().astimezone().isoformat(timespec="seconds")
        clean_date = (date or datetime.now().strftime("%Y-%m-%d")).strip()
        issue_id = f"{clean_date}-{datetime.now().strftime('%H%M%S')}"

        normalized_items: list[dict[str, Any]] = []
        for idx, raw in enumerate(items, start=1):
            for_user = str(raw.get("for_user") or raw.get("forUser") or "")
            for_ai = str(raw.get("for_ai") or raw.get("forAi") or "")
            normalized_items.append(
                {
                    "id": str(raw.get("id") or f"item-{idx}"),
                    "platform": str(raw.get("platform") or "精选"),
                    "tag": str(raw.get("tag") or "灵感"),
                    "duration": str(raw.get("duration") or "约 2 分钟"),
                    "title": str(raw.get("title") or f"条目 {idx}"),
                    "summary": str(raw.get("summary") or ""),
                    "for_user": for_user,
                    "for_ai": for_ai,
                    "url": str(raw.get("url") or ""),
                    "extra_link_label": str(
                        raw.get("extra_link_label") or raw.get("extraLinkLabel") or ""
                    ),
                    "extra_link_url": str(
                        raw.get("extra_link_url") or raw.get("extraLinkUrl") or ""
                    ),
                    "note": "",
                    "skipped": False,
                    "saved": False,
                    "saved_folder": "",
                    "saved_path": "",
                }
            )

        issue = {
            "id": issue_id,
            "date": clean_date,
            "theme": theme.strip() or "今日随机盲盒",
            "subtitle": subtitle.strip()
            or "已帮你筛掉水内容与标题党，勾选想留下的条目后点底部按钮直接写入本地笔记库。",
            "created_at": now_iso,
            "items": normalized_items,
        }

        issues.insert(0, issue)
        db["issues"] = issues[:60]
        self._write_json(self.db_path, db)
        return issue

    def update_item_state(
        self,
        *,
        issue_id: str,
        item_id: str,
        skipped: bool | None = None,
        note: str | None = None,
    ) -> dict[str, Any] | None:
        db = self._read_db()
        for issue in db.get("issues", []):
            if issue.get("id") != issue_id:
                continue
            for item in issue.get("items", []):
                if item.get("id") != item_id:
                    continue
                if skipped is not None:
                    item["skipped"] = bool(skipped)
                if note is not None:
                    item["note"] = str(note)
                self._write_json(self.db_path, db)
                return item
        return None

    def _sanitize_filename(self, text: str) -> str:
        cleaned = re.sub(r'[\\/:*?"<>|\s]+', "-", text.strip())
        cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-")
        return cleaned[:48] or "今日盲盒"

    def _clean_folder_name(self, folder: str) -> str:
        name = (folder or "").strip().replace("\\", "/").strip("/")
        if not name or ".." in name or "/" in name or re.search(r'[:*?"<>|]', name):
            return ""
        return name

    def save_items_to_obsidian(
        self,
        *,
        issue_id: str,
        item_ids: list[str],
        folder: str = "",
        notes: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        db = self._read_db()
        cfg = self.get_config()
        allowed_folders: list[str] = cfg["folders"]
        vault_dir = Path(cfg["vaultPath"]).expanduser()

        target_issue = next(
            (i for i in db.get("issues", []) if i.get("id") == issue_id), None
        )
        if not target_issue:
            raise ValueError(f"未找到盲盒期号: {issue_id}")

        selected_set = set(item_ids or [])
        if not selected_set:
            raise ValueError("请先至少勾选 1 条内容再存入笔记库")

        notes_map = notes or {}
        picked_items: list[dict[str, Any]] = []
        for item in target_issue.get("items", []):
            iid = item.get("id", "")
            if iid in notes_map:
                item["note"] = str(notes_map[iid])
            if iid in selected_set:
                picked_items.append(item)

        if not picked_items:
            raise ValueError("所选条目在当前盲盒中不存在")

        cleaned_folder = self._clean_folder_name(folder)
        safe_folder = cleaned_folder if cleaned_folder in allowed_folders else allowed_folders[0]
        out_dir = vault_dir / safe_folder
        out_dir.mkdir(parents=True, exist_ok=True)

        date_str = str(target_issue.get("date") or datetime.now().strftime("%Y-%m-%d"))
        theme_str = str(target_issue.get("theme") or "今日盲盒")
        filename = f"{date_str}-{self._sanitize_filename(theme_str)}.md"
        file_path = out_dir / filename

        # 同一期盲盒分次勾选存入同一目录时自动合并，避免覆盖丢失
        already_saved_ids = {
            item["id"]
            for item in target_issue.get("items", [])
            if item.get("saved") and item.get("saved_path") == file_path.as_posix()
        }
        merged_items = [
            item
            for item in target_issue.get("items", [])
            if item["id"] in selected_set or item["id"] in already_saved_ids
        ]

        tags = ["每日盲盒", safe_folder]
        for item in merged_items:
            tag = re.sub(r"\s+", "-", str(item.get("tag") or "").strip())
            if tag and tag not in tags:
                tags.append(tag)

        md_lines = [
            "---",
            f"date: {date_str}",
            f"theme: {theme_str}",
            "source: 每日盲盒巡逻",
            "tags:",
            *[f"  - {t}" for t in tags],
            "---",
            "",
            f"# {date_str} 每日盲盒精选：{theme_str}",
            "",
            f"> 从「每日盲盒」工作台一键精选入库（共 {len(merged_items)} 条）",
            "",
        ]

        for idx, item in enumerate(merged_items, start=1):
            md_lines.append(
                f"## {idx}. 【{item['platform']} · {item['tag']}】{item['title']}"
            )
            md_lines.append("")
            if item.get("url"):
                md_lines.append(f"- **来源链接**：{item['url']}")
            if item.get("extra_link_url"):
                label = item.get("extra_link_label") or "补充链接"
                md_lines.append(f"- **{label}**：{item['extra_link_url']}")
            if item.get("summary"):
                md_lines.append(f"- **核心看点**：{item['summary']}")
            for_user = item.get("for_user")
            for_ai = item.get("for_ai")
            if for_user:
                md_lines.append(f"- **对你的帮助**：{for_user}")
            if for_ai:
                md_lines.append(f"- **对 AI 协作的启发**：{for_ai}")
            note_text = str(item.get("note") or "").strip()
            if note_text:
                md_lines.append(f"- **个人备注**：{note_text}")
            md_lines.append("")

        file_path.write_text("\n".join(md_lines), encoding="utf-8")

        saved_posix = file_path.as_posix()
        for item in target_issue.get("items", []):
            if item["id"] in selected_set:
                item["saved"] = True
                item["skipped"] = False
                item["saved_folder"] = safe_folder
                item["saved_path"] = saved_posix

        self._write_json(self.db_path, db)
        return {
            "ok": True,
            "savedCount": len(picked_items),
            "totalInFile": len(merged_items),
            "folder": safe_folder,
            "filePath": saved_posix,
            "fileName": filename,
        }
