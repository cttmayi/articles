#!/usr/bin/env python3
"""Check that posts follow the site's structure and linking rules."""

from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import sys


ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "posts"
INDEX = ROOT / "index.html"
STYLESHEET = ROOT / "assets" / "style.css"
POST_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*\.html$")
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[dict] = []
        self.html_langs: list[str] = []
        self.meta_descriptions: list[str] = []
        self.stylesheets: list[str] = []
        self.style_tag_lines: list[int] = []
        self.inline_style_lines: list[int] = []
        self.urls: list[tuple[int, str, str]] = []
        self.image_srcs: list[tuple[int, str, str]] = []
        self.video_srcs: list[tuple[int, str, str]] = []
        self.times: list[tuple[int, str]] = []
        self.class_counts: Counter[str] = Counter()
        self.card_hrefs: list[tuple[int, str]] = []
        self.back_link_hrefs: list[tuple[int, str]] = []
        self.title_parts: list[str] = []
        self.h1_parts: list[str] = []
        self.title = ""
        self.h1s: list[tuple[int, str]] = []
        self.nesting_errors: list[tuple[int, str]] = []

    def _has_ancestor_class(self, class_name: str) -> bool:
        return any(class_name in entry["classes"] for entry in self.stack)

    def _has_ancestor_tag(self, tag_name: str) -> bool:
        return any(entry["tag"] == tag_name for entry in self.stack)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        line, _ = self.getpos()
        attr_map = {name: (value or "") for name, value in attrs}
        classes = set(attr_map.get("class", "").split())
        entry = {
            "tag": tag,
            "classes": classes,
            "title_capture": tag == "title",
            "h1_capture": tag == "h1",
        }

        for class_name in classes:
            self.class_counts[class_name] += 1

        if tag == "html":
            self.html_langs.append(attr_map.get("lang", ""))
        if tag == "meta" and attr_map.get("name", "").lower() == "description":
            self.meta_descriptions.append(attr_map.get("content", "").strip())
        if tag == "link" and "stylesheet" in attr_map.get("rel", "").lower().split():
            self.stylesheets.append(attr_map.get("href", ""))
        if tag == "style":
            self.style_tag_lines.append(line)
        if "style" in attr_map:
            self.inline_style_lines.append(line)

        for attr_name in ("href", "src"):
            value = attr_map.get(attr_name, "").strip()
            if value:
                self.urls.append((line, attr_name, value))
                if tag == "img" and attr_name == "src":
                    self.image_srcs.append((line, attr_name, value))
                if tag == "video" and attr_name == "src":
                    self.video_srcs.append((line, attr_name, value))

        if tag == "a":
            href = attr_map.get("href", "").strip()
            in_card = self._has_ancestor_class("post-card") or "post-card" in classes
            if href and in_card and self._has_ancestor_tag("h2"):
                self.card_hrefs.append((line, href))
            if href and (self._has_ancestor_class("back-link") or "back-link" in classes):
                self.back_link_hrefs.append((line, href))

        if tag == "time":
            self.times.append((line, attr_map.get("datetime", "").strip()))

        if tag not in VOID_TAGS:
            self.stack.append(entry)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID_TAGS:
            return
        if not self.stack or self.stack[-1]["tag"] != tag:
            line, _ = self.getpos()
            self.nesting_errors.append((line, f"结束标签 </{tag}> 没有正确配对"))
            return
        entry = self.stack.pop()
        if entry["title_capture"]:
            self.title = "".join(self.title_parts).strip()
            self.title_parts.clear()
        if entry["h1_capture"]:
            line, _ = self.getpos()
            self.h1s.append((line, "".join(self.h1_parts).strip()))
            self.h1_parts.clear()

    def handle_data(self, data: str) -> None:
        if any(entry["title_capture"] for entry in self.stack):
            self.title_parts.append(data)
        if any(entry["h1_capture"] for entry in self.stack):
            self.h1_parts.append(data)


def parse_page(path: Path) -> tuple[str, PageParser]:
    text = path.read_text(encoding="utf-8")
    parser = PageParser()
    parser.feed(text)
    parser.close()
    if parser.stack:
        first_line, _ = parser.getpos()
        unclosed = ", ".join(entry["tag"] for entry in parser.stack)
        parser.nesting_errors.append((first_line, f"存在未闭合标签：{unclosed}"))
    return text, parser


def check_local_url(base_file: Path, url: str) -> str | None:
    lowered = url.lower()
    if lowered.startswith(("http://", "https://", "mailto:", "tel:", "data:", "//", "#")):
        return None
    path = unquote(urlsplit(url).path)
    if not path:
        return None
    candidate = (base_file.parent / path).resolve()
    try:
        candidate.relative_to(ROOT)
    except ValueError:
        return f"链接路径超出站点目录：{url}"
    if not candidate.exists():
        return f"目标不存在：{url}"
    return None


def validate_common(path: Path, text: str, parser: PageParser, errors: list[str]) -> None:
    rel = path.relative_to(ROOT)
    if not text.lstrip().lower().startswith("<!doctype html>"):
        errors.append(f"{rel}: 缺少 <!doctype html>")
    if parser.html_langs != ["zh-CN"]:
        errors.append(f"{rel}: <html> 必须使用 lang=\"zh-CN\"")
    if parser.style_tag_lines:
        errors.append(f"{rel}: 禁止使用 <style> 标签（第 {parser.style_tag_lines[0]} 行）")
    if parser.inline_style_lines:
        errors.append(f"{rel}: 禁止行内 style 属性（第 {parser.inline_style_lines[0]} 行）")
    for line, message in parser.nesting_errors:
        errors.append(f"{rel}:{line}: {message}")
    for line, attr, url in parser.urls:
        problem = check_local_url(path, url)
        if problem:
            errors.append(f"{rel}:{line}: {attr} {problem}")


def validate_post(path: Path, errors: list[str]) -> None:
    rel = path.relative_to(ROOT)
    if not POST_NAME.fullmatch(path.name):
        errors.append(f"{rel}: 文件名必须是小写英文、数字和连字符，并以 .html 结尾")

    text, parser = parse_page(path)
    validate_common(path, text, parser, errors)

    descriptions = [value for value in parser.meta_descriptions if value]
    if len(descriptions) != 1:
        errors.append(f"{rel}: 必须有一个非空的 meta description")
    if not parser.title or not parser.title.endswith("｜我的文章"):
        errors.append(f"{rel}: <title> 必须为“文章标题｜我的文章”")
    if parser.stylesheets != ["../assets/style.css"]:
        errors.append(f"{rel}: 必须只引用公共样式 ../assets/style.css")
    if parser.class_counts["post"] != 1:
        errors.append(f"{rel}: 必须有一个 <article class=\"post\">")
    if parser.class_counts["post-header"] != 1:
        errors.append(f"{rel}: 必须有一个 <header class=\"post-header\">")
    if len(parser.h1s) != 1 or not parser.h1s[0][1]:
        errors.append(f"{rel}: 必须有一个非空的 <h1>")
    elif parser.title and parser.h1s[0][1] != parser.title.removesuffix("｜我的文章"):
        errors.append(f"{rel}: <h1> 与 <title> 中的文章标题不一致")
    if not parser.back_link_hrefs or "../index.html" not in [href for _, href in parser.back_link_hrefs]:
        errors.append(f"{rel}: 必须包含返回 ../index.html 的 .back-link 链接")
    if len(parser.times) != 1 or not ISO_DATE.fullmatch(parser.times[0][1]):
        errors.append(f"{rel}: 必须有且只有一个 YYYY-MM-DD 格式的 <time datetime>")
    for line, _, src in parser.image_srcs:
        if src.startswith("../assets/images/") and not (path.parent / src).resolve().is_file():
            errors.append(f"{rel}:{line}: 图片不存在：{src}")
        elif not src.startswith(("../assets/images/", "http://", "https://")):
            errors.append(f"{rel}:{line}: 文章本地图片必须放在 ../assets/images/")
    for line, _, src in parser.video_srcs:
        if src.startswith("../assets/videos/") and not (path.parent / src).resolve().is_file():
            errors.append(f"{rel}:{line}: 视频不存在：{src}")
        elif not src.startswith(("../assets/videos/", "http://", "https://")):
            errors.append(f"{rel}:{line}: 文章本地视频必须放在 ../assets/videos/")


def validate_index(errors: list[str]) -> None:
    if not INDEX.is_file():
        errors.append("index.html: 文件不存在")
        return
    text, parser = parse_page(INDEX)
    validate_common(INDEX, text, parser, errors)
    if parser.html_langs != ["zh-CN"]:
        errors.append("index.html: 页面语言必须为 zh-CN")
    descriptions = [value for value in parser.meta_descriptions if value]
    if len(descriptions) != 1:
        errors.append("index.html: 必须有一个非空的 meta description")
    if parser.stylesheets != ["assets/style.css"]:
        errors.append("index.html: 必须只引用公共样式 assets/style.css")
    if parser.class_counts["post-card"] != len(parser.times):
        errors.append("index.html: 每张文章卡片必须包含一个日期")
    if parser.class_counts["post-card"] != parser.class_counts["post-summary"]:
        errors.append("index.html: 每张文章卡片必须包含一个摘要")

    links: dict[str, int] = defaultdict(int)
    for line, href in parser.card_hrefs:
        links[href] += 1
        if not href.startswith("posts/") or not href.endswith(".html"):
            errors.append(f"index.html:{line}: 文章卡片链接格式应为 posts/name.html")
    for href, count in links.items():
        if count > 1:
            errors.append(f"index.html: 文章被重复添加：{href}")

    post_files = sorted(f"posts/{path.name}" for path in POSTS_DIR.glob("*.html"))
    for post_file in post_files:
        if links.get(post_file, 0) == 0:
            errors.append(f"index.html: 缺少文章卡片：{post_file}")
    for href in links:
        if href not in post_files:
            errors.append(f"index.html: 卡片指向不存在的文章：{href}")


def main() -> int:
    if not STYLESHEET.is_file():
        print("检查失败：缺少公共样式文件 assets/style.css", file=sys.stderr)
        return 1
    post_files = sorted(POSTS_DIR.glob("*.html"))
    if not post_files:
        print("检查失败：posts/ 目录中没有文章", file=sys.stderr)
        return 1

    errors: list[str] = []
    for post in post_files:
        validate_post(post, errors)
    validate_index(errors)

    if errors:
        print(f"检查失败，共有 {len(errors)} 个问题：", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"检查通过：{len(post_files)} 篇文章均符合站点规范。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
