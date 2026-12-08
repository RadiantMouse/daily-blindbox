"""将 esbuild 打包产物与 CSS 内联为自包含 ui/dist/app.html。

用法：先运行 esbuild 生成 dist/app.bundle.js，再运行本脚本。
"""

from __future__ import annotations

from pathlib import Path

UI_DIR = Path(__file__).resolve().parent
DIST_DIR = UI_DIR / "dist"


def main() -> None:
    css = (UI_DIR / "src" / "app.css").read_text(encoding="utf-8")
    js_path = DIST_DIR / "app.bundle.js"
    if not js_path.exists():
        raise FileNotFoundError(f"缺少打包产物 {js_path}，请先运行 esbuild")
    js = js_path.read_text(encoding="utf-8").replace("</script", "<\\/script")

    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>每日盲盒</title>
  <style>
{css}
  </style>
</head>
<body>
  <div id="root"></div>
  <script>
{js}
  </script>
</body>
</html>
"""
    out = DIST_DIR / "app.html"
    out.write_text(html, encoding="utf-8")
    print(f"[OK] Built {out} ({out.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
