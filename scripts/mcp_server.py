"""纯 Python 零依赖 MCP App Server（每日盲盒巡逻工作台）：
在 Antigravity 对话、右侧辅助面板与左侧侧栏直接呈现可互动盲盒清单，
勾选条目后一键直接写入本地 Obsidian / Markdown 笔记库，无需手动复制粘贴。
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_DIR = SCRIPT_DIR.parent
APP_HTML_PATH = PLUGIN_DIR / "ui" / "dist" / "app.html"
APP_URI = "ui://daily-blindbox/app.html"

sys.path.insert(0, str(SCRIPT_DIR))
from store import BlindboxStore  # noqa: E402

SERVER_INFO = {
    "name": "daily-blindbox",
    "version": "1.1.0",
}

PANE_META = {
    "ui": {"resourceUri": APP_URI},
    "com.google.antigravity/ui": {
        "entrypoints": [
            {"type": "aux_pane", "title": "每日盲盒"},
            {"type": "global", "title": "每日盲盒"},
        ]
    },
}

APP_ONLY_META = {
    "ui": {"visibility": ["app"]},
}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "blindbox_open",
        "title": "每日盲盒",
        "description": "打开「每日盲盒」可互动可视化工作台，浏览今日与历史盲盒精选，勾选后直接一键存入本地 Obsidian / Markdown 笔记库。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "issue_id": {
                    "type": "string",
                    "description": "可选：指定打开某一期的盲盒 ID，不传则打开最新一期。",
                }
            },
        },
        "_meta": PANE_META,
    },
    {
        "name": "blindbox_publish",
        "title": "发布今日盲盒清单",
        "description": "发布新一期每日盲盒精选内容，自动持久化到历史记录并在「每日盲盒」交互面板中呈现，供用户勾选后一键写入本地 Obsidian / Markdown（绝不擅自写入用户笔记库）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "日期，格式 YYYY-MM-DD。",
                },
                "theme": {
                    "type": "string",
                    "description": "今日盲盒主题名称。",
                },
                "subtitle": {
                    "type": "string",
                    "description": "可选：今日盲盒一句话导语。",
                },
                "items": {
                    "type": "array",
                    "description": "精选条目列表（建议 4-5 条）。",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "platform": {"type": "string", "description": "来源平台，如 B站 / GitHub / AI 工具 / 设计灵感"},
                            "tag": {"type": "string", "description": "简短领域标签"},
                            "duration": {"type": "string", "description": "预估耗时，如 看 8 分钟 / 读 2 分钟"},
                            "title": {"type": "string", "description": "条目标题"},
                            "summary": {"type": "string", "description": "一句话核心看点"},
                            "for_user": {"type": "string", "description": "对用户的具体帮助"},
                            "for_ai": {"type": "string", "description": "对 AI 协作或工作流升级的启发"},
                            "url": {"type": "string", "description": "真实可访问的来源 URL"},
                            "extra_link_label": {"type": "string", "description": "可选：补充链接文字"},
                            "extra_link_url": {"type": "string", "description": "可选：补充链接 URL"},
                        },
                        "required": ["platform", "tag", "title", "summary", "for_user", "for_ai", "url"],
                    },
                },
            },
            "required": ["date", "theme", "items"],
        },
        "_meta": PANE_META,
    },
    {
        "name": "blindbox_configure",
        "title": "配置盲盒笔记库路径",
        "description": "配置或查看「每日盲盒」一键入库的本地 Obsidian / Markdown 笔记库根目录及归档子文件夹列表。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "vault_path": {
                    "type": "string",
                    "description": "本地 Obsidian 仓库或 Markdown 笔记目录绝对路径，例如 D:/MyVault 或 ~/Documents/Obsidian。",
                },
                "folders": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "可选：允许一键归档的子文件夹列表（仅限单级文件夹名）。",
                },
            },
        },
    },
    # ---- 仅 MCP App 前端内部调用的工具（不对模型暴露） ----
    {
        "name": "blindbox_app_state",
        "description": "获取每日盲盒工作台完整状态与历史期数。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "issue_id": {"type": "string"},
            },
        },
        "_meta": APP_ONLY_META,
    },
    {
        "name": "blindbox_app_save_to_obsidian",
        "description": "将用户在面板里勾选的条目直接写入本地 Obsidian / Markdown 笔记库。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "issue_id": {"type": "string"},
                "item_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "folder": {"type": "string"},
                "notes": {
                    "type": "object",
                    "additionalProperties": {"type": "string"},
                },
            },
            "required": ["issue_id", "item_ids"],
        },
        "_meta": APP_ONLY_META,
    },
    {
        "name": "blindbox_app_update_item",
        "description": "更新单条盲盒的跳过状态或个人备注并立即持久化。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "issue_id": {"type": "string"},
                "item_id": {"type": "string"},
                "skipped": {"type": "boolean"},
                "note": {"type": "string"},
            },
            "required": ["issue_id", "item_id"],
        },
        "_meta": APP_ONLY_META,
    },
    {
        "name": "blindbox_app_save_config",
        "description": "在面板设置里保存本地 Obsidian 笔记库路径与归档子目录。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "vault_path": {"type": "string"},
                "folders": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
        },
        "_meta": APP_ONLY_META,
    },
]

RESOURCES: list[dict[str, Any]] = [
    {
        "uri": APP_URI,
        "name": "每日盲盒工作台",
        "description": "可互动的每日盲盒可视化清单，支持勾选后一键直接写入本地 Obsidian / Markdown。",
        "mimeType": "text/html;profile=mcp-app",
    }
]


def _read_app_html() -> str:
    env_path = os.environ.get("BLINDBOX_APP_HTML", "").strip()
    html_path = Path(env_path) if env_path else APP_HTML_PATH
    if html_path.exists():
        return html_path.read_text(encoding="utf-8")
    return "<!doctype html><html><body><p>每日盲盒面板尚未构建，请运行 ui/build.py。</p></body></html>"


def _handle_tool_call(store: BlindboxStore, name: str, args: dict[str, Any]) -> dict[str, Any]:
    try:
        if name == "blindbox_open":
            snap = store.snapshot(args.get("issue_id"))
            active = next(
                (i for i in snap["issues"] if i["id"] == snap["activeIssueId"]), None
            )
            summary = (
                f"已打开「每日盲盒」工作台，当前显示 {active['date']} · {active['theme']}（共 {len(active['items'])} 条）。当前笔记库路径：{snap['vaultPath']}。"
                if active
                else "已打开「每日盲盒」工作台，目前暂无历史盲盒。"
            )
            return {
                "content": [{"type": "text", "text": summary}],
                "structuredContent": snap,
            }

        if name == "blindbox_publish":
            items = args.get("items") or []
            if not isinstance(items, list) or not items:
                return {
                    "content": [{"type": "text", "text": "items 不能为空，至少需要提供 1 条精选内容。"}],
                    "isError": True,
                }
            issue = store.publish_issue(
                date=str(args.get("date") or ""),
                theme=str(args.get("theme") or "今日随机盲盒"),
                subtitle=str(args.get("subtitle") or ""),
                items=items,
            )
            snap = store.snapshot(issue["id"])
            lines = [
                f"已发布今日盲盒：{issue['date']} · {issue['theme']}（共 {len(issue['items'])} 条，尚未写入笔记库）。",
                f"可在「每日盲盒」交互面板中勾选条目并点击「一键存入 Obsidian」直写 {snap['vaultPath']}：",
            ]
            for idx, item in enumerate(issue["items"], start=1):
                lines.append(f"{idx}. 【{item['platform']} · {item['tag']}】{item['title']}")
            return {
                "content": [{"type": "text", "text": "\n".join(lines)}],
                "structuredContent": snap,
            }

        if name == "blindbox_configure":
            if "vault_path" in args or "folders" in args:
                cfg = store.update_config(
                    vault_path=args.get("vault_path"),
                    folders=args.get("folders"),
                )
                msg = f"已更新每日盲盒配置：笔记库路径={cfg['vaultPath']}，归档目录={', '.join(cfg['folders'])}"
            else:
                cfg = store.get_config()
                msg = f"当前每日盲盒配置：笔记库路径={cfg['vaultPath']}，归档目录={', '.join(cfg['folders'])}"
            return {
                "content": [{"type": "text", "text": msg}],
                "structuredContent": store.snapshot(),
            }

        if name == "blindbox_app_state":
            snap = store.snapshot(args.get("issue_id"))
            return {
                "content": [{"type": "text", "text": "ok"}],
                "structuredContent": snap,
            }

        if name == "blindbox_app_save_config":
            cfg = store.update_config(
                vault_path=args.get("vault_path"),
                folders=args.get("folders"),
            )
            return {
                "content": [{"type": "text", "text": f"已保存笔记库设置：{cfg['vaultPath']}"}],
                "structuredContent": {"config": cfg, "snapshot": store.snapshot()},
            }

        if name == "blindbox_app_save_to_obsidian":
            result = store.save_items_to_obsidian(
                issue_id=str(args.get("issue_id") or ""),
                item_ids=list(args.get("item_ids") or []),
                folder=str(args.get("folder") or ""),
                notes=dict(args.get("notes") or {}),
            )
            snap = store.snapshot(str(args.get("issue_id") or ""))
            return {
                "content": [
                    {
                        "type": "text",
                        "text": f"已直接写入笔记库：{result['filePath']}（本次入库 {result['savedCount']} 条）",
                    }
                ],
                "structuredContent": {
                    "saveResult": result,
                    "snapshot": snap,
                },
            }

        if name == "blindbox_app_update_item":
            updated = store.update_item_state(
                issue_id=str(args.get("issue_id") or ""),
                item_id=str(args.get("item_id") or ""),
                skipped=args.get("skipped"),
                note=args.get("note"),
            )
            if not updated:
                return {
                    "content": [{"type": "text", "text": "未找到对应的盲盒条目"}],
                    "isError": True,
                }
            snap = store.snapshot(str(args.get("issue_id") or ""))
            return {
                "content": [{"type": "text", "text": "已更新条目状态"}],
                "structuredContent": {"item": updated, "snapshot": snap},
            }

        return {
            "content": [{"type": "text", "text": f"未知工具: {name}"}],
            "isError": True,
        }
    except Exception as exc:
        return {
            "content": [{"type": "text", "text": f"执行失败: {exc}"}],
            "isError": True,
        }


def _send(msg: dict[str, Any]) -> None:
    data = (json.dumps(msg, ensure_ascii=False) + "\n").encode("utf-8")
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


def main() -> None:
    parser = argparse.ArgumentParser(description="Daily Blindbox MCP App Server")
    parser.add_argument("--data-dir", default="", help="Persistent data directory")
    parser.add_argument("--vault-dir", default="", help="Initial Obsidian / Markdown vault directory")
    parsed, _ = parser.parse_known_args()

    raw_data_dir = (parsed.data_dir or "").strip()
    if not raw_data_dir or "${PLUGIN_DATA}" in raw_data_dir:
        data_dir = PLUGIN_DIR / "data"
    else:
        data_dir = Path(raw_data_dir)

    raw_vault = (parsed.vault_dir or "").strip()
    vault_dir = Path(raw_vault).expanduser() if raw_vault else None
    store = BlindboxStore(data_dir=data_dir, vault_dir=vault_dir)

    for raw_line in sys.stdin.buffer:
        line = raw_line.decode("utf-8", errors="replace").strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue

        method = req.get("method")
        req_id = req.get("id")
        params = req.get("params") or {}

        if req_id is None:
            continue

        if method == "initialize":
            protocol = params.get("protocolVersion", "2024-11-05")
            _send(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": protocol,
                        "capabilities": {
                            "tools": {},
                            "resources": {},
                        },
                        "serverInfo": SERVER_INFO,
                    },
                }
            )
        elif method == "ping":
            _send({"jsonrpc": "2.0", "id": req_id, "result": {}})
        elif method == "tools/list":
            _send({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            tool_name = str(params.get("name") or "")
            tool_args = params.get("arguments") or {}
            res = _handle_tool_call(store, tool_name, tool_args)
            _send({"jsonrpc": "2.0", "id": req_id, "result": res})
        elif method == "resources/list":
            _send({"jsonrpc": "2.0", "id": req_id, "result": {"resources": RESOURCES}})
        elif method == "resources/read":
            uri = str(params.get("uri") or "")
            if uri == APP_URI:
                html_text = _read_app_html()
                _send(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "contents": [
                                {
                                    "uri": APP_URI,
                                    "mimeType": "text/html;profile=mcp-app",
                                    "text": html_text,
                                    "_meta": {"ui": {"prefersBorder": False}},
                                }
                            ]
                        },
                    }
                )
            else:
                _send(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32002, "message": f"Resource not found: {uri}"},
                    }
                )
        else:
            _send(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"},
                }
            )


if __name__ == "__main__":
    main()
