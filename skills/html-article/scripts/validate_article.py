#!/usr/bin/env python3
"""Validate a generated HTML article package."""

import argparse
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
START_MARKER = "<!-- TOC:START -->"
END_MARKER = "<!-- TOC:END -->"


class ArticleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.class_stack: list[set[str]] = []
        self.nesting_errors: list[tuple[int, str]] = []
        self.html_langs: list[str] = []
        self.meta_viewports: list[str] = []
        self.meta_descriptions: list[str] = []
        self.stylesheets: list[str] = []
        self.script_tags: list[dict] = []
        self.style_lines: list[int] = []
        self.inline_style_lines: list[int] = []
        self.inline_script_lines: list[int] = []
        self.class_counts: Counter[str] = Counter()
        self.body_classes: set[str] = set()
        self.ids: list[tuple[int, str]] = []
        self.links: list[tuple[int, str]] = []
        self.toc_links: list[tuple[int, str]] = []
        self.images: list[dict] = []
        self.videos: list[dict] = []
        self.h1s: list[tuple[int, str]] = []
        self.h2s: list[tuple[int, str, str]] = []
        self.title_parts: list[str] = []
        self.capture: dict | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        line, _ = self.getpos()
        attr_map = {name: (value or "").strip() for name, value in attrs}
        classes = set(attr_map.get("class", "").split())
        in_article_toc = any("article-toc" in entry for entry in self.class_stack)
        for class_name in classes:
            self.class_counts[class_name] += 1

        if tag == "html":
            self.html_langs.append(attr_map.get("lang", ""))
        if tag == "body":
            self.body_classes.update(classes)
        if tag == "meta":
            name = attr_map.get("name", "").lower()
            if name == "viewport":
                self.meta_viewports.append(attr_map.get("content", ""))
            if name == "description":
                self.meta_descriptions.append(attr_map.get("content", ""))
        if tag == "link" and "stylesheet" in attr_map.get("rel", "").lower().split():
            self.stylesheets.append(attr_map.get("href", ""))
        if tag == "style":
            self.style_lines.append(line)
        if "style" in attr_map:
            self.inline_style_lines.append(line)
        if tag == "script":
            src = attr_map.get("src", "")
            self.script_tags.append({"line": line, "src": src, "attrs": attr_map})
            if not src:
                self.inline_script_lines.append(line)
        if tag == "img":
            self.images.append(
                {
                    "line": line,
                    "src": attr_map.get("src", ""),
                    "alt": attr_map.get("alt", ""),
                }
            )
        if tag == "video":
            self.videos.append({"line": line, "src": attr_map.get("src", "")})
        if tag == "a":
            href = attr_map.get("href", "")
            if href:
                self.links.append((line, href))
                if in_article_toc or "article-toc" in classes:
                    self.toc_links.append((line, href))

        element_id = attr_map.get("id", "")
        if element_id:
            self.ids.append((line, element_id))
        if tag == "title":
            self.capture = {"tag": "title", "line": line, "parts": []}
        elif tag == "h1":
            self.capture = {"tag": "h1", "line": line, "parts": []}
        elif tag == "h2":
            self.capture = {
                "tag": "h2",
                "line": line,
                "id": element_id,
                "parts": [],
            }

        if tag not in VOID_TAGS:
            self.stack.append(tag)
            self.class_stack.append(classes)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if self.capture is not None:
            self.capture["parts"].append(data)

    def handle_endtag(self, tag: str) -> None:
        if self.capture is not None and self.capture["tag"] == tag:
            text = " ".join("".join(self.capture["parts"]).split())
            if tag == "title":
                self.title_parts.append(text)
            elif tag == "h1":
                self.h1s.append((self.capture["line"], text))
            elif tag == "h2":
                self.h2s.append((self.capture["line"], self.capture["id"], text))
            self.capture = None

        if tag in VOID_TAGS:
            return
        if not self.stack:
            self.nesting_errors.append((self.getpos()[0], f"多余的结束标签 </{tag}>"))
            return
        if self.stack[-1] == tag:
            self.stack.pop()
            self.class_stack.pop()
            return
        if tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                unclosed = self.stack.pop()
                self.class_stack.pop()
                self.nesting_errors.append(
                    (self.getpos()[0], f"<{unclosed}> 未闭合就遇到了 </{tag}>")
                )
            if self.stack:
                self.stack.pop()
                self.class_stack.pop()
        else:
            self.nesting_errors.append((self.getpos()[0], f"找不到匹配的开始标签 <{tag}>"))


def local_target(path: Path, url: str) -> Path | None:
    parsed = urlsplit(url)
    if parsed.scheme in {"http", "https", "mailto", "tel", "data"}:
        return None
    if parsed.path.startswith("/"):
        return Path(parsed.path)
    return (path.parent / unquote(parsed.path)).resolve()


def validate(
    path: Path,
    asset_prefix: str = "assets",
    media_prefix: str = "assets",
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    asset_prefix = asset_prefix.rstrip("/") or "."
    media_prefix = media_prefix.rstrip("/") or "."
    expected_stylesheet = f"{asset_prefix}/style.css"
    expected_scripts = [
        f"{asset_prefix}/vendor/qrcode.js",
        f"{asset_prefix}/share.js",
    ]
    image_prefix = f"{media_prefix}/images/"
    video_prefix = f"{media_prefix}/videos/"
    source = path.read_text(encoding="utf-8")
    parser = ArticleParser()
    parser.feed(source)
    parser.close()

    rel = path.name
    if not source.lstrip().lower().startswith("<!doctype html>"):
        errors.append(f"{rel}: 缺少 <!doctype html>")
    if parser.html_langs != ["zh-CN"]:
        errors.append(f"{rel}: <html> 必须使用 lang=\"zh-CN\"")
    if parser.style_lines:
        errors.append(f"{rel}: 禁止 <style> 标签（第 {parser.style_lines[0]} 行）")
    if parser.inline_style_lines:
        errors.append(f"{rel}: 禁止行内 style 属性（第 {parser.inline_style_lines[0]} 行）")
    if parser.inline_script_lines:
        errors.append(f"{rel}: 禁止内联脚本（第 {parser.inline_script_lines[0]} 行）")
    for line, message in parser.nesting_errors:
        errors.append(f"{rel}:{line}: {message}")
    if len(parser.meta_viewports) != 1 or not parser.meta_viewports[0]:
        errors.append(f"{rel}: 必须有一个非空的 viewport meta")
    if len(parser.meta_descriptions) != 1 or not parser.meta_descriptions[0]:
        errors.append(f"{rel}: 必须有一个非空的 meta description")

    title = parser.title_parts[0] if parser.title_parts else ""
    if not title:
        errors.append(f"{rel}: <title> 不能为空")
    if len(parser.h1s) != 1 or not parser.h1s[0][1]:
        errors.append(f"{rel}: 必须有且只有一个非空的 <h1>")
    elif title and title.rsplit("｜", 1)[0] != parser.h1s[0][1]:
        errors.append(f"{rel}: <h1> 应与 <title> 中“｜”之前的标题一致")

    if len(parser.stylesheets) != 1:
        errors.append(f"{rel}: 必须只引用一个公共样式表")
    else:
        parsed = urlsplit(parser.stylesheets[0])
        if parsed.path != expected_stylesheet or not parsed.query:
            errors.append(f"{rel}: 样式表必须为 {expected_stylesheet}?v=...")
        elif not (path.parent / parsed.path).is_file():
            errors.append(f"{rel}: 样式表不存在：{parser.stylesheets[0]}")

    actual_scripts = [item["src"] for item in parser.script_tags]
    if actual_scripts != expected_scripts:
        errors.append(f"{rel}: 必须依次加载 {', '.join(expected_scripts)}")
    for script in parser.script_tags:
        if script["src"] and not (path.parent / script["src"]).is_file():
            errors.append(f"{rel}:{script['line']}: 脚本不存在：{script['src']}")
        if script["src"] and "defer" not in script["attrs"]:
            warnings.append(f"{rel}:{script['line']}: 公共脚本建议使用 defer")

    for class_name in ("post", "post-share", "post-layout", "article-toc"):
        count = parser.class_counts[class_name]
        if class_name in {"post", "post-share"} and count != 1:
            errors.append(f"{rel}: 必须有且只有一个 .{class_name}（当前 {count} 个）")
        if class_name in {"post-layout", "article-toc"} and count > 1:
            errors.append(f"{rel}: .{class_name} 最多只能有一个（当前 {count} 个）")
    if parser.class_counts["post-share"] == 1:
        if parser.class_counts.get("post-share-button", 0) < 1:
            errors.append(f"{rel}: 分享区缺少按钮")
        if "data-share-copy" not in source or "data-share-qr" not in source:
            errors.append(f"{rel}: 分享区缺少复制链接或二维码挂载点")

    id_counts = Counter(element_id for _, element_id in parser.ids)
    for element_id, count in id_counts.items():
        if count > 1:
            errors.append(f"{rel}: id=\"{element_id}\" 重复出现 {count} 次")
    ids = set(id_counts)

    toc_hrefs = [href for _, href in parser.toc_links if href.startswith("#") and href != "#"]
    if parser.class_counts["article-toc"] == 1:
        if "has-toc" not in parser.body_classes:
            errors.append(f"{rel}: 含目录页面必须在 <body> 添加 has-toc")
        if parser.class_counts["post-layout"] != 1:
            errors.append(f"{rel}: 目录必须放在唯一的 .post-layout 中")
        if not toc_hrefs:
            errors.append(f"{rel}: 文章目录不能为空")
        for _, href in parser.links:
            if href.startswith("#") and href != "#" and unquote(href[1:]) not in ids:
                errors.append(f"{rel}: 页面锚点不存在：{href}")
        if not parser.h2s:
            errors.append(f"{rel}: 有目录的文章至少需要一个 <h2>")
        for line, heading_id, _ in parser.h2s:
            if not heading_id:
                errors.append(f"{rel}:{line}: <h2> 缺少 id，无法生成目录")
        if START_MARKER in source and END_MARKER in source:
            expected_links = [f"#{heading_id}" for _, heading_id, _ in parser.h2s if heading_id]
            if toc_hrefs != expected_links:
                errors.append(f"{rel}: 目录与 h2 章节不一致；请运行 sync_toc.py")
    else:
        warnings.append(f"{rel}: 当前没有文章目录；长文建议保留左侧目录")

    for line, link in parser.links:
        parsed = urlsplit(link)
        if parsed.scheme in {"http", "https", "mailto", "tel"}:
            continue
        if link.startswith("#"):
            continue
        target = local_target(path, link)
        if target is not None and not target.exists():
            errors.append(f"{rel}:{line}: 本地链接不存在：{link}")

    for image in parser.images:
        src = image["src"]
        if not src:
            errors.append(f"{rel}:{image['line']}: 图片缺少 src")
            continue
        parsed = urlsplit(src)
        if parsed.scheme in {"http", "https"}:
            errors.append(f"{rel}:{image['line']}: 文章图片必须保存到本地 assets/images/：{src}")
        elif not src.startswith(image_prefix):
            errors.append(f"{rel}:{image['line']}: 本地图片必须位于 {image_prefix}{src}")
        elif not (path.parent / unquote(parsed.path)).is_file():
            errors.append(f"{rel}:{image['line']}: 图片不存在：{src}")
        if not image["alt"].strip():
            errors.append(f"{rel}:{image['line']}: 图片必须填写有意义的 alt")

    for video in parser.videos:
        src = video["src"]
        if not src:
            continue
        parsed = urlsplit(src)
        if parsed.scheme in {"http", "https"}:
            errors.append(f"{rel}:{video['line']}: 本地视频必须放在 assets/videos/")
        elif not src.startswith(video_prefix):
            errors.append(f"{rel}:{video['line']}: 本地视频必须位于 {video_prefix}{src}")
        elif not (path.parent / unquote(parsed.path)).is_file():
            errors.append(f"{rel}:{video['line']}: 视频不存在：{src}")

    if parser.stack:
        errors.append(f"{rel}: 以下标签未闭合：{', '.join(parser.stack)}")
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="校验 HTML 文章结构和公共资源")
    parser.add_argument("path", help="文章的 HTML 文件")
    parser.add_argument("--asset-prefix", default="assets", help="公共样式与脚本目录")
    parser.add_argument("--media-prefix", default="assets", help="文章图片与视频目录")
    args = parser.parse_args()
    path = Path(args.path).expanduser().resolve()
    if not path.is_file():
        print(f"错误：文件不存在：{path}", file=sys.stderr)
        return 1

    errors, warnings = validate(
        path,
        asset_prefix=args.asset_prefix,
        media_prefix=args.media_prefix,
    )
    for warning in warnings:
        print(f"提醒：{warning}")
    if errors:
        print(f"检查失败，共有 {len(errors)} 个问题：", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"检查通过：{path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
