#!/usr/bin/env python3
"""Create a site post from the reusable HTML article skill template."""

import argparse
import html
import re
import sys
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SKILL_ROOT = ROOT / "skills" / "html-article"
TEMPLATE = SKILL_ROOT / "templates" / "article.html"
INDEX = ROOT / "index.html"
POSTS = ROOT / "posts"
STYLE_VERSION = "20261226-01"
GITHUB_URL = "https://github.com/cttmayi/articles"
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

BODY = """          <p>在这里写导语。用两三句话说明这篇文章要讲什么。</p>

          <h2 id="section-one">第一部分</h2>

          <p>在这里写第一节正文。</p>

          <h2 id="section-two">第二部分</h2>

          <p>在这里写第二节正文。站点图片放在 ../assets/images/，视频放在 ../assets/videos/，并使用 Skill 规范中的 figure 写法。</p>"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="使用 Skill 模板新建站点文章")
    parser.add_argument("title", help="文章标题")
    parser.add_argument("slug", help="英文网址名，例如 why-html")
    parser.add_argument(
        "--description",
        default="写一句话摘要，说明这篇文章讲什么。",
        help="首页和文章头部显示的摘要",
    )
    parser.add_argument(
        "--date",
        default=date.today().isoformat(),
        help="发布日期，格式为 YYYY-MM-DD，默认今天",
    )
    return parser.parse_args()


def escape(value: str) -> str:
    return html.escape(value.strip(), quote=True)


def main() -> int:
    args = parse_args()
    title = args.title.strip()
    description = args.description.strip()
    slug = args.slug.strip()

    if not title:
        print("错误：文章标题不能为空。", file=sys.stderr)
        return 1
    if not SLUG_PATTERN.fullmatch(slug):
        print("错误：网址名只能包含小写英文字母、数字和连字符。", file=sys.stderr)
        return 1
    try:
        published = date.fromisoformat(args.date)
    except ValueError:
        print("错误：日期必须使用 YYYY-MM-DD 格式。", file=sys.stderr)
        return 1
    if not TEMPLATE.is_file():
        print(f"错误：找不到 Skill 模板：{TEMPLATE}", file=sys.stderr)
        return 1

    post_path = POSTS / f"{slug}.html"
    if post_path.exists():
        print(f"错误：{post_path.relative_to(ROOT)} 已经存在。", file=sys.stderr)
        return 1

    date_iso = published.isoformat()
    date_display = f"{published.year} 年 {published.month} 月 {published.day} 日"
    nav_html = "\n".join(
        [
            '        <a href="../index.html" aria-current="true">文章</a>',
            '        <a href="../about.html">关于</a>',
            f'        <a href="{GITHUB_URL}" target="_blank" rel="noopener noreferrer">GitHub<span aria-hidden="true"> ↗</span></a>',
        ]
    )
    replacements = {
        "{{TITLE}}": escape(title),
        "{{DESCRIPTION}}": escape(description),
        "{{SITE_TITLE}}": "我的文章",
        "{{SITE_DESCRIPTION}}": "把想法写下来，慢慢积累。",
        "{{STYLESHEET_HREF}}": f"../skills/html-article/assets/style.css?v={STYLE_VERSION}",
        "{{HOME_HREF}}": "../index.html",
        "{{NAV_HTML}}": nav_html,
        "{{BACK_LINK_HTML}}": '      <p class="back-link"><a href="../index.html">← 返回文章列表</a></p>',
        "{{QRCODE_SCRIPT_SRC}}": "../skills/html-article/assets/vendor/qrcode.js",
        "{{SHARE_SCRIPT_SRC}}": "../skills/html-article/assets/share.js",
        "{{DATE_ISO}}": date_iso,
        "{{DATE_DISPLAY}}": date_display,
        "{{EYEBROW_HTML}}": "",
        "{{FOOTER_NOTE}}": "由 GitHub Pages 发布",
        "{{BODY}}": BODY,
    }
    post_html = TEMPLATE.read_text(encoding="utf-8")
    for marker, value in replacements.items():
        post_html = post_html.replace(marker, value)
    if "{{" in post_html:
        print("错误：Skill 模板仍包含未处理的占位符。", file=sys.stderr)
        return 1

    index_html = INDEX.read_text(encoding="utf-8")
    marker = "    <main>\n"
    if marker not in index_html:
        print("错误：index.html 中找不到 <main> 标记。", file=sys.stderr)
        return 1
    card = f"""
      <article class="post-card">
        <p class="post-date"><time datetime="{date_iso}">{date_display}</time></p>
        <h2><a href="posts/{slug}.html">{escape(title)}</a></h2>
        <p class="post-summary">{escape(description)}</p>
        <a class="read-more" href="posts/{slug}.html">阅读全文 →</a>
      </article>

"""
    post_path.write_text(post_html, encoding="utf-8", newline="\n")
    INDEX.write_text(index_html.replace(marker, marker + card, 1), encoding="utf-8", newline="\n")

    print(f"已创建：{post_path.relative_to(ROOT)}")
    print("已把文章卡片添加到 index.html 顶部。")
    print(f"写完正文后运行：python3 skills/html-article/scripts/sync_toc.py {post_path.relative_to(ROOT)}")
    print("校验：python3 scripts/check_posts.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
