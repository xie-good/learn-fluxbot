#!/usr/bin/env python3
"""
将 learn-fluxbot 项目的所有 Markdown 文档转换为 HTML 格式。

使用方法:
    pip install markdown
    python scripts/generate_html.py

输出目录: output/html/
"""

import html
import os
import re
from urllib.parse import urlsplit, urlunsplit
import shutil
from pathlib import Path

try:
    import markdown
    from markdown.extensions.toc import slugify_unicode
except ImportError:
    print("请先安装 markdown: pip install markdown")
    exit(1)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"
OUTPUT_DIR = PROJECT_ROOT / "output" / "html"
COMICS_DIR = PROJECT_ROOT / "comics"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - Learn Fluxbot 面试学习指南</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC',
                         'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
            line-height: 1.8;
            color: #333;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px 40px;
            background: #fafafa;
        }}
        h1 {{ color: #1a1a2e; border-bottom: 3px solid #0066cc; padding-bottom: 10px; margin: 30px 0 20px; }}
        h2 {{ color: #16213e; border-bottom: 1px solid #ddd; padding-bottom: 8px; margin: 25px 0 15px; }}
        h3 {{ color: #0f3460; margin: 20px 0 10px; }}
        h4 {{ color: #533483; margin: 15px 0 8px; }}
        code {{
            background: #f0f0f0; padding: 2px 6px; border-radius: 3px;
            font-family: 'JetBrains Mono', 'Fira Code', monospace; font-size: 0.9em;
        }}
        pre {{
            background: #1e1e1e; color: #d4d4d4; padding: 16px; border-radius: 8px;
            overflow-x: auto; margin: 15px 0; line-height: 1.5;
        }}
        pre code {{ background: transparent; color: inherit; padding: 0; }}
        table {{
            border-collapse: collapse; width: 100%; margin: 15px 0;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        th {{ background: #0066cc; color: white; padding: 10px 15px; text-align: left; }}
        td {{ padding: 10px 15px; border-bottom: 1px solid #eee; }}
        tr:nth-child(even) {{ background: #f8f9fa; }}
        tr:hover {{ background: #e8f4fd; }}
        blockquote {{
            border-left: 4px solid #0066cc; padding: 10px 20px; margin: 15px 0;
            background: #f0f7ff; border-radius: 0 4px 4px 0;
        }}
        img {{ max-width: 100%; height: auto; border-radius: 8px; margin: 15px 0; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        a {{ color: #0066cc; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        .nav {{
            background: #1a1a2e; color: white; padding: 15px 20px;
            border-radius: 8px; margin-bottom: 30px;
        }}
        .nav a {{ color: #7ec8e3; margin: 0 10px; }}
        em {{ color: #666; }}
        hr {{ border: none; border-top: 1px solid #ddd; margin: 20px 0; }}
        ul, ol {{ padding-left: 25px; }}
        li {{ margin: 5px 0; }}
        p {{ margin: 10px 0; }}
        body {{ overflow-wrap: anywhere; }}
        @media (max-width: 640px) {{
            body {{ padding: 12px; }}
            table {{ display: block; overflow-x: auto; }}
            th, td {{ padding: 6px; min-width: 100px; }}
        }}
    </style>
</head>
<body>
    <div class="nav">
        <a href="{home}">学习目录</a> |
        <a href="https://github.com/xie-good/learn-fluxbot">GitHub</a>
    </div>
    {content}
    <hr>
    <p style="text-align: center; color: #999; margin-top: 30px;">
        Learn Fluxbot 面试学习指南 | MIT License |
        <a href="https://github.com/xie-good/learn-fluxbot">GitHub</a>
    </p>
</body>
</html>"""

def html_path(path: Path) -> Path:
    return path.with_name("index.html") if path.name == "README.md" else path.with_suffix(".html")


def rewrite_link(match: re.Match) -> str:
    """保持 Markdown 的相对目录结构，外部链接和页内定位不变。"""
    url = urlsplit(match.group(1))
    if url.scheme or url.netloc or not url.path:
        return match.group(0)
    path = Path(url.path)
    if path.suffix == ".md":
        path = html_path(path)
    elif url.path.endswith("/"):
        path /= "index.html"
    else:
        return match.group(0)
    return 'href="' + urlunsplit(url._replace(path=path.as_posix())) + '"'


def convert_md_to_html(md_path: Path):
    relative = md_path.relative_to(PROJECT_ROOT)
    output_path = OUTPUT_DIR / html_path(relative)
    md_content = md_path.read_text(encoding="utf-8-sig")
    title = next((line[2:] for line in md_content.splitlines() if line.startswith("# ")), md_path.stem)
    html_content = markdown.markdown(
        md_content,
        extensions=["tables", "fenced_code", "toc", "attr_list"],
        extension_configs={"toc": {"slugify": slugify_unicode}},
    )
    home = Path(os.path.relpath(OUTPUT_DIR / "index.html", output_path.parent)).as_posix()
    full_html = HTML_TEMPLATE.format(
        home=home, title=html.escape(title),
        content=re.sub(r'href="([^"]+)"', rewrite_link, html_content),
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(full_html, encoding="utf-8")
    print(f"  Generated: {output_path.relative_to(PROJECT_ROOT)}")


def main():
    print("Learn Fluxbot - HTML Generator")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    convert_md_to_html(PROJECT_ROOT / "README.md")
    for directory in (DOCS_DIR, PROJECT_ROOT / "projects"):
        for page in sorted(directory.rglob("*.md")):
            convert_md_to_html(page)

    assets = [PROJECT_ROOT / "LICENSE", *COMICS_DIR.glob("*.png")]
    for pattern in ("*.py", "requirements.txt"):
        assets.extend((PROJECT_ROOT / "projects").rglob(pattern))
    for source in assets:
        target = OUTPUT_DIR / source.relative_to(PROJECT_ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    print(f"Open {OUTPUT_DIR / 'index.html'} to start reading.")


if __name__ == "__main__":
    main()
