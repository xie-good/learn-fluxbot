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
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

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

STYLE = """
:root { color-scheme: light; --ink:#182827; --quiet:#465b57; --paper:#fff; --bg:#f4f8f5; --line:#d3e0d8; --accent:#135b46; --wash:#e7f3eb; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--ink); font:16px/1.75 system-ui,"PingFang SC","Microsoft YaHei",sans-serif; overflow-wrap:anywhere; }
a { color:var(--accent); text-underline-offset:.18em; }
a:focus-visible, summary:focus-visible { outline:3px solid #39795d; outline-offset:4px; }
.skip { position:absolute; left:1rem; top:-6rem; background:var(--paper); padding:.7rem; z-index:5; }
.skip:focus { top:.4rem; }
.top { background:var(--paper); border-bottom:1px solid var(--line); }
.top nav, .wrap, footer { width:100%; padding-inline:clamp(1rem,2.25vw,3rem); }
.top nav { min-height:4rem; display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:.5rem 1rem; }
.brand { font-weight:800; text-decoration:none; letter-spacing:.015em; }
.navlinks, .actions { display:flex; align-items:center; flex-wrap:wrap; gap:.65rem 1.1rem; }
.wrap { padding-block:clamp(1.2rem,4vw,3rem); }
.hero { padding:clamp(1.4rem,4vw,3.5rem); border:1px solid #bed8c9; border-radius:1.4rem; background:linear-gradient(135deg,#eef7ef,#dcefe1); }
.eyebrow { color:var(--accent); font-size:.84rem; font-weight:800; letter-spacing:.075em; }
.hero h1 { font-size:clamp(2rem,5vw,4.2rem); line-height:1.13; margin:.35rem 0 .8rem; letter-spacing:-.035em; }
.hero p { max-width:45rem; color:var(--quiet); }
.stats { font-size:.94rem; font-weight:650; }
.actions { margin-top:1.1rem; }
.button { display:inline-block; border-radius:.65rem; border:1px solid var(--accent); background:var(--accent); color:white; text-decoration:none; padding:.5rem 1rem; font-weight:700; }
.button.alt { background:var(--paper); color:var(--accent); }
.button:hover { text-decoration:underline; }
.section-title { margin:2rem 0 .85rem; }
.phases { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.85rem; }
.phase, .prose, .course-nav { background:var(--paper); border:1px solid var(--line); border-radius:1rem; }
.phase { padding:1rem; min-width:0; }
.phase h3 { margin:.35rem 0; font-size:1.12rem; }
.phase p { font-size:.86rem; color:var(--quiet); }
.phase ol, .course-nav ol { list-style:none; padding:0; margin:.65rem 0 0; }
.chapter-link { display:grid; grid-template-columns:2em minmax(0,1fr); gap:.3em; align-items:start; padding:.36rem .4rem; border-radius:.4rem; text-decoration:none; font-size:.93rem; line-height:1.5; }
.chapter-link:hover, .chapter-link[aria-current="page"] { background:var(--wash); }
.chapter-link[aria-current="page"] { font-weight:800; }
.chapter-num { color:var(--quiet); font-variant-numeric:tabular-nums; }
.reader { display:grid; grid-template-columns:clamp(13rem,17vw,18rem) minmax(0,1fr); gap:clamp(1rem,2.4vw,2.25rem); align-items:start; }
.reader > div { min-width:0; }
.course-nav { padding:.85rem; min-width:0; }
.desktop-nav { position:sticky; top:1rem; max-height:calc(100vh - 2rem); overflow:auto; }
.mobile-nav { display:none; }
.course-nav h3 { color:var(--quiet); font-size:.85rem; margin:1rem .4rem .1rem; }
summary { cursor:pointer; font-weight:750; color:var(--accent); }
.prose { min-width:0; padding:clamp(1rem,4vw,2.6rem); }
.prose h1,.prose h2,.prose h3 { line-height:1.28; text-wrap:pretty; }
.prose h1 { margin:.45rem 0 1rem; font-size:clamp(1.65rem,3.3vw,2.65rem); }
.prose h2 { margin:2rem 0 .7rem; padding-bottom:.4rem; border-bottom:1px solid var(--line); }
.prose h3 { margin:1.55rem 0 .6rem; }
.prose h4 { margin:1.3rem 0 .45rem; }

.prose ul, .prose ol { padding-left:1.6rem; }
.prose li { margin:.25rem 0; }
.breadcrumb { color:var(--quiet); font-size:.9rem; margin:0 0 .7rem; }
.on-page { border:1px solid var(--line); border-radius:.65rem; padding:.6rem .8rem; margin:1rem 0; background:var(--bg); }
.on-page ul { margin:.45rem 0 .2rem; }
.prose pre { overflow-x:auto; padding:1rem; border-radius:.55rem; color:#eaf5ee; background:#202c29; line-height:1.55; overflow-wrap:normal; }
.prose code { padding:.12rem .28rem; border-radius:.25rem; background:#edf3ef; }
.prose pre code { background:none; color:inherit; padding:0; }
.table-scroll { max-width:100%; overflow-x:auto; margin:1rem 0; border:1px solid var(--line); border-radius:.55rem; }
.table-scroll:focus-visible { outline:3px solid #39795d; }
table { border-collapse:collapse; width:100%; }
td,th { text-align:left; vertical-align:top; padding:.55rem .75rem; border-bottom:1px solid var(--line); }
th { background:var(--wash); }
blockquote { border-inline-start:.25rem solid #58856c; margin:1rem 0; padding:.5rem 1rem; background:var(--bg); }
.prose img { max-width:100%; height:auto; border-radius:.55rem; }
.diagram { margin:1.25rem 0; border:1px solid var(--line); border-radius:.65rem; padding:1rem; background:var(--paper); }
.diagram img { display:block; margin:0 auto; }
.diagram figcaption { margin:.5rem 0; color:var(--quiet); font-size:.9rem; }
.diagram figcaption a { margin-inline-start:.7rem; }
.diagram-source { font-size:.88rem; }
.prose hr { border:0; border-top:1px solid var(--line); margin:1.5rem 0; }
.turn { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.7rem; margin-top:1rem; }
.turn a { display:block; padding:.7rem .8rem; border:1px solid var(--line); border-radius:.65rem; background:var(--paper); }
.home-doc { margin:2rem 0 0; }
footer { color:var(--quiet); border-top:1px solid var(--line); padding-block:1.2rem 2rem; font-size:.88rem; }
@media (max-width:66rem) { .phases { grid-template-columns:repeat(2,minmax(0,1fr)); } }
@media (max-width:50rem) { .reader { display:block; } .desktop-nav { display:none; } .mobile-nav { display:block; margin-bottom:.75rem; } }
@media (max-width:34rem) { .phases { grid-template-columns:1fr; } td,th { min-width:6rem; } .turn { grid-template-columns:1fr; } }
"""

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

SITE_NAME = "Fluxbot 学习教程"
GITHUB_URL = "https://github.com/xie-good/learn-fluxbot"
PHASES = (
    ("基础概念", "从一次对话理解 Agent、架构和 MCP。", 1, 5),
    ("动手实践", "亲手跑一遍记忆、工具和定时任务。", 6, 10),
    ("项目实战", "练习人工审批与主动简报的关键流程。", 11, 12),
    ("面试冲刺", "把实现原理讲清楚，用实战证明能力。", 13, 17),
)

@dataclass(frozen=True)
class Chapter:
    number: int
    title: str
    source: Path

def chapters() -> list[Chapter]:
    result = []
    for source in sorted(DOCS_DIR.glob("*/README.md")):
        if not re.match(r"\d{2}-", source.parent.name):
            continue
        first = source.read_text(encoding="utf-8-sig").splitlines()[0]
        title = re.sub(r"^(?:\d+\s*-\s*|第\s*[\d一二三四五六七八九十]+\s*章[：:\s]*)", "", first.removeprefix("# "))
        result.append(Chapter(int(source.parent.name[:2]), title, source))
    return result

def href_to(source: Path, output_path: Path) -> str:
    target = OUTPUT_DIR / html_path(source.relative_to(PROJECT_ROOT))
    return html.escape(Path(os.path.relpath(target, output_path.parent)).as_posix(), quote=True)

def chapter_list(rows: list[Chapter], output_path: Path, current: Chapter | None = None) -> str:
    links = []
    for row in rows:
        href = href_to(row.source, output_path)
        state = ' aria-current="page"' if row == current else ""
        links.append(
            f'<li><a class="chapter-link" href="{href}"{state}>'
            f'<span class="chapter-num">{row.number:02}</span><span>{html.escape(row.title)}</span></a></li>'
        )
    return "<ol>" + "".join(links) + "</ol>"

def format_content(md_content: str) -> tuple[str, list[dict]]:
    parser = markdown.Markdown(
        extensions=["tables", "fenced_code", "toc", "attr_list"],
        extension_configs={"toc": {"slugify": slugify_unicode}},
    )
    content = re.sub(r'href="([^"]+)"', rewrite_link, parser.convert(md_content))
    # Scroll tables independently so an example cannot widen the whole page.
    content = re.sub(
        r"(<table\b[^>]*>.*?</table>)",
        r'<div class="table-scroll" role="region" aria-label="可横向滚动的表格" tabindex="0">\1</div>',
        content, flags=re.DOTALL,
    )
    return content, parser.toc_tokens

MERMAID_BLOCK = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.DOTALL)

def render_diagrams(content: str, output_path: Path, title: str) -> str:
    """构建站点时输出独立 SVG；没有安装渲染器的本地构建仍可读源码。"""
    cli = os.environ.get("LEARN_MERMAID_CLI")
    count = 0

    def replace(match: re.Match) -> str:
        nonlocal count
        count += 1
        label = html.escape(f"图 {count}：{title}", quote=True)
        source = (
            '<details class="diagram-source"><summary>查看 Mermaid 源码</summary>'
            f"{match[0]}</details>"
        )
        if not cli:
            return (
                '<figure class="diagram"><figcaption>'
                f"{label}（本次本地构建未渲染）</figcaption>{source}</figure>"
            )
        asset = output_path.with_name(f"{output_path.stem}-mermaid-{count}.svg")
        asset.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="learn-mermaid-") as scratch:
            path = Path(scratch)
            diagram = path / "diagram.mmd"
            diagram.write_text(html.unescape(match[1]), encoding="utf-8")
            config = path / "mermaid.json"
            config.write_text(
                '{"securityLevel":"strict","htmlLabels":false,'
                '"theme":"neutral","themeVariables":{"fontFamily":"Noto Sans CJK SC, sans-serif"}}',
                encoding="utf-8",
            )
            command = [cli, "-i", str(diagram), "-o", str(asset), "-c", str(config), "-b", "white"]
            try:
                subprocess.run(command, check=True, timeout=120)
            except (OSError, subprocess.SubprocessError) as exc:
                raise RuntimeError(f"无法生成 {output_path.name} 的第 {count} 张 Mermaid 图") from exc
        if not asset.is_file() or "<svg" not in asset.read_text(encoding="utf-8")[:1024]:
            raise RuntimeError(f"无效的 Mermaid 输出：{asset.name}")
        url = html.escape(asset.name, quote=True)
        return (
            f'<figure class="diagram"><img src="{url}" alt="{label}" loading="lazy">'
            f'<figcaption>{label}<a href="{url}">打开大图</a></figcaption>{source}</figure>'
        )

    return MERMAID_BLOCK.sub(replace, content)

def heading_list(tokens: list[dict]) -> list[dict]:
    items = []
    for token in tokens:
        if token["level"] in (2, 3):
            items.append(token)
        items.extend(heading_list(token.get("children", [])))
    return items

def lesson_intro(content: str, tokens: list[dict]) -> str:
    headings = heading_list(tokens)
    if not headings:
        return content
    links = "".join(
        f'<li><a href="#{html.escape(heading["id"], quote=True)}">'
        f'{html.escape(re.sub(r"<[^>]+>", "", html.unescape(heading["name"])))}</a></li>'
        for heading in headings[:16]
    )
    toc = f'<details class="on-page"><summary>本页提纲</summary><ul>{links}</ul></details>'
    return re.sub(r"(</h1>)", lambda match: match[0] + toc, content, count=1) if "</h1>" in content else toc + content

def home_content(content: str, rows: list[Chapter], output_path: Path) -> str:
    first = href_to(rows[0].source, output_path)
    cards = []
    for index, (label, desc, start, stop) in enumerate(PHASES, start=1):
        entries = [c for c in rows if start <= c.number <= stop]
        cards.append(
            f'<section class="phase"><span class="eyebrow">阶段 {index:02}</span><h3>{label}</h3>'
            f'<p>{desc}</p>{chapter_list(entries, output_path)}</section>'
        )
    # Keep README anchors and linked content. The landing page adds a separate,
    # compact navigation section instead of moving or re-numbering the lessons.
    content = re.sub(r"<h1(\b[^>]*)>.*?</h1>", r'<h2\1>关于本教程</h2>', content, count=1, flags=re.DOTALL)
    return (
        '<section class="hero"><span class="eyebrow">面向零基础的 AI Agent 学习路线</span>'
        f'<h1>{SITE_NAME}</h1>'
        '<p>从一条主动简报出发，顺着实际代码理解 Agent 如何查找信息、记住偏好、出稿和交接。</p>'
        f'<p class="stats">{len(PHASES)} 个学习阶段 · {len(rows)} 章 · 4 个离线实战</p>'
        f'<div class="actions"><a class="button" href="{first}">从第 1 章开始</a>'
        '<a class="button alt" href="#learning-path">查看课程目录</a></div></section>'
        '<h2 class="section-title" id="learning-path">学习路线</h2>'
        f'<div class="phases">{"".join(cards)}</div>'
        f'<article class="prose home-doc">{content}</article>'
    )

def reader_content(content: str, tokens: list[dict], rows: list[Chapter], output_path: Path,
                   current: Chapter | None, home: str) -> str:
    nav_groups = []
    for label, _, start, stop in PHASES:
        nav_groups.append(f"<h3>{label}</h3>" + chapter_list(
            [c for c in rows if start <= c.number <= stop], output_path, current,
        ))
    nav = f'<nav aria-label="课程目录">{"".join(nav_groups)}</nav>'
    trail = f'<p class="breadcrumb"><a href="{home}">学习首页</a> / '
    trail += f"第 {current.number:02} 章</p>" if current else "配套实战</p>"
    turns = []
    if current:
        index = rows.index(current)
        for position, label in ((index - 1, "上一章"), (index + 1, "下一章")):
            if 0 <= position < len(rows):
                item = rows[position]
                turns.append(f'<a href="{href_to(item.source, output_path)}">{label} · '
                             f'{item.number:02} {html.escape(item.title)}</a>')
    footer = f'<nav class="turn" aria-label="章节前后导航">{"".join(turns)}</nav>' if turns else ""
    return (
        '<div class="reader">'
        f'<aside class="course-nav desktop-nav"><strong>课程目录</strong>{nav}</aside>'
        f'<details class="course-nav mobile-nav"><summary>查看课程目录</summary>{nav}</details>'
        f'<div>{trail}<article class="prose">{lesson_intro(content, tokens)}</article>{footer}</div></div>'
    )

def convert_md_to_html(md_path: Path, rows: list[Chapter]):
    relative = md_path.relative_to(PROJECT_ROOT)
    output_path = OUTPUT_DIR / html_path(relative)
    md_content = md_path.read_text(encoding="utf-8-sig")
    title = next((line[2:] for line in md_content.splitlines() if line.startswith("# ")), md_path.stem)
    content, tokens = format_content(md_content)
    content = render_diagrams(content, output_path, title)
    home = href_to(PROJECT_ROOT / "README.md", output_path)
    is_home = relative == Path("README.md")
    current = next((c for c in rows if c.source == md_path), None)
    body = home_content(content, rows, output_path) if is_home else reader_content(
        content, tokens, rows, output_path, current, home,
    )
    destination = f"{home}#learning-path"
    label = SITE_NAME if is_home else f"{title} · {SITE_NAME}"
    full_html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Fluxbot 中文学习教程：架构走读、离线实战与面试练习。">
<title>{html.escape(label)}</title>
<style>{STYLE}</style>
</head>
<body>
<a class="skip" href="#main-content">跳到正文</a>
<header class="top"><nav aria-label="站点导航">
<a class="brand" href="{home}">{SITE_NAME}</a>
<div class="navlinks"><a href="{destination}">课程目录</a><a href="{GITHUB_URL}">GitHub 仓库</a></div>
</nav></header>
<main id="main-content" class="wrap">{body}</main>
<footer><a href="{home}">{SITE_NAME}</a> · <a href="{GITHUB_URL}">查看仓库</a></footer>
</body>
</html>"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(full_html, encoding="utf-8")
    print(f"  Generated: {output_path.relative_to(OUTPUT_DIR)}")

def main():
    print("生成 Fluxbot 学习站")
    rows = chapters()
    if not rows:
        raise ValueError("未找到课程章节")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    convert_md_to_html(PROJECT_ROOT / "README.md", rows)
    for directory in (DOCS_DIR, PROJECT_ROOT / "projects"):
        for page in sorted(directory.rglob("*.md")):
            convert_md_to_html(page, rows)

    assets = [PROJECT_ROOT / "LICENSE", *COMICS_DIR.glob("*.png")]
    for pattern in ("*.py", "requirements.txt"):
        assets.extend((PROJECT_ROOT / "projects").rglob(pattern))
    for source in assets:
        target = OUTPUT_DIR / source.relative_to(PROJECT_ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    print(f"打开 {OUTPUT_DIR / 'index.html'} 开始学习。")

if __name__ == "__main__":
    main()
