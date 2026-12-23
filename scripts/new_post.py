#!/usr/bin/env python3
"""Create a uniform post and add its card to the top of index.html."""

import argparse
import html
import re
import sys
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "post.html"
INDEX = ROOT / "index.html"
POSTS = ROOT / "posts"
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

BODY = """        <p>在这里写导语。用两三句话说明这篇文章要讲什么。</p>

        <h2>第一部分</h2>

        <p>在这里写正文。</p>"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="新建一篇符合站点规范的文章")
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

    post_path = POSTS / f"{slug}.html"
    if post_path.exists():
        print(f"错误：{post_path.relative_to(ROOT)} 已经存在。", file=sys.stderr)
        return 1

    escaped_title = html.escape(title, quote=True)
    escaped_description = html.escape(description, quote=True)
    date_iso = published.isoformat()
    date_display = f"{published.year} 年 {published.month} 月 {published.day} 日"

    post_html = (
        TEMPLATE.read_text(encoding="utf-8")
        .replace("{{TITLE}}", escaped_title)
        .replace("{{DESCRIPTION}}", escaped_description)
        .replace("{{DATE_ISO}}", date_iso)
        .replace("{{DATE_DISPLAY}}", date_display)
        .replace("{{BODY}}", BODY)
    )

    index_html = INDEX.read_text(encoding="utf-8")
    marker = "    <main>\n"
    if marker not in index_html:
        print("错误：index.html 中找不到 <main> 标记。", file=sys.stderr)
        return 1

    card = f"""
      <article class="post-card">
        <p class="post-date"><time datetime="{date_iso}">{date_display}</time></p>
        <h2><a href="posts/{slug}.html">{escaped_title}</a></h2>
        <p class="post-summary">{escaped_description}</p>
        <a class="read-more" href="posts/{slug}.html">阅读全文 →</a>
      </article>

"""

    post_path.write_text(post_html, encoding="utf-8", newline="\n")
    INDEX.write_text(index_html.replace(marker, marker + card, 1), encoding="utf-8", newline="\n")

    print(f"已创建：{post_path.relative_to(ROOT)}")
    print("已把文章卡片添加到 index.html 顶部。")
    print("写完正文后运行：python3 scripts/check_posts.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
