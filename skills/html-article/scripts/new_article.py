#!/usr/bin/env python3
"""Create a self-contained HTML article package from the bundled template."""

import argparse
import html
import shutil
import sys
from datetime import date
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL_ROOT / "templates" / "article.html"
ASSETS = SKILL_ROOT / "assets"

SAMPLE_BODY = """          <p>在这里写导语。用两三句话说明这篇文章要讲什么，以及读者读完会获得什么。</p>

          <aside class="summary-line">用一两句话概括全文最重要的结论。</aside>

          <h2 id="section-one">第一部分</h2>

          <p>在这里写第一节正文。</p>

          <h2 id="section-two">第二部分</h2>

          <p>在这里写第二节正文。需要图片时使用 figure，图片放入 assets/images/，并填写 alt 和 figcaption。</p>"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="生成一个自包含的 HTML 文章包")
    parser.add_argument("--output", required=True, help="输出目录，例如 ./my-article")
    parser.add_argument("--title", required=True, help="文章标题")
    parser.add_argument(
        "--description",
        default="用一两句话说明文章内容。",
        help="文章摘要，同时用于 meta description 和页面摘要",
    )
    parser.add_argument(
        "--date",
        default=date.today().isoformat(),
        help="发布日期，格式为 YYYY-MM-DD，默认今天",
    )
    parser.add_argument("--site-title", default="我的文章", help="站点名称")
    parser.add_argument(
        "--site-description",
        default="把想法写下来，慢慢积累。",
        help="站点副标题",
    )
    parser.add_argument("--eyebrow", default="", help="可选的文章栏目说明")
    parser.add_argument("--footer-note", default="", help="页脚文字")
    parser.add_argument("--force", action="store_true", help="覆盖已有页面，保留已有图片和视频目录")
    return parser.parse_args()


def escape(value: str) -> str:
    return html.escape(value.strip(), quote=True)


def main() -> int:
    args = parse_args()
    title = args.title.strip()
    description = args.description.strip()
    site_title = args.site_title.strip()
    site_description = args.site_description.strip()
    eyebrow = args.eyebrow.strip()
    footer_note = args.footer_note.strip() or f"{site_title} · 独立 HTML 文章"

    if not title:
        print("错误：文章标题不能为空。", file=sys.stderr)
        return 1
    if not description:
        print("错误：文章摘要不能为空。", file=sys.stderr)
        return 1
    if not site_title:
        print("错误：站点名称不能为空。", file=sys.stderr)
        return 1
    try:
        published = date.fromisoformat(args.date)
    except ValueError:
        print("错误：日期必须使用 YYYY-MM-DD 格式。", file=sys.stderr)
        return 1

    output = Path(args.output).expanduser().resolve()
    index_path = output / "index.html"
    if index_path.exists() and not args.force:
        print(f"错误：{index_path} 已经存在；如需覆盖页面，请添加 --force。", file=sys.stderr)
        return 1
    if output.exists() and not output.is_dir():
        print(f"错误：{output} 不是目录。", file=sys.stderr)
        return 1
    if not TEMPLATE.is_file() or not ASSETS.is_dir():
        print("错误：Skill 模板或公共资源不完整。", file=sys.stderr)
        return 1

    output.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ASSETS, output / "assets", dirs_exist_ok=True)
    (output / "assets" / "images").mkdir(parents=True, exist_ok=True)
    (output / "assets" / "videos").mkdir(parents=True, exist_ok=True)

    date_iso = published.isoformat()
    date_display = f"{published.year} 年 {published.month} 月 {published.day} 日"
    eyebrow_html = (
        f'        <p class="post-eyebrow">{escape(eyebrow)}</p>' if eyebrow else ""
    )

    replacements = {
        "{{TITLE}}": escape(title),
        "{{DESCRIPTION}}": escape(description),
        "{{SITE_TITLE}}": escape(site_title),
        "{{SITE_DESCRIPTION}}": escape(site_description),
        "{{STYLESHEET_HREF}}": "assets/style.css?v=20261226-01",
        "{{HOME_HREF}}": "index.html",
        "{{NAV_HTML}}": '        <a href="index.html" aria-current="page">文章</a>',
        "{{BACK_LINK_HTML}}": '      <p class="back-link"><a href="#article">开始阅读 ↓</a></p>',
        "{{QRCODE_SCRIPT_SRC}}": "assets/vendor/qrcode.js",
        "{{SHARE_SCRIPT_SRC}}": "assets/share.js",
        "{{DATE_ISO}}": date_iso,
        "{{DATE_DISPLAY}}": date_display,
        "{{EYEBROW_HTML}}": eyebrow_html,
        "{{FOOTER_NOTE}}": escape(footer_note),
        "{{BODY}}": SAMPLE_BODY,
    }
    page = TEMPLATE.read_text(encoding="utf-8")
    for marker, value in replacements.items():
        page = page.replace(marker, value)
    index_path.write_text(page, encoding="utf-8", newline="\n")

    print(f"已创建：{index_path}")
    print(f"已复制公共资源：{output / 'assets'}")
    print("下一步：编辑正文和目录，然后运行 scripts/validate_article.py 检查。")
    print(f"本地预览：python3 -m http.server 8000 --directory {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
