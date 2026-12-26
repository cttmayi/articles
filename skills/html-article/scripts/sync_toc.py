#!/usr/bin/env python3
"""Regenerate the article table of contents from h2[id] headings."""

import argparse
import html
import re
import sys
from html.parser import HTMLParser
from pathlib import Path


START_MARKER = "<!-- TOC:START -->"
END_MARKER = "<!-- TOC:END -->"
MARKER_PATTERN = re.compile(
    re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER), re.DOTALL
)


class HeadingParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.headings: list[dict] = []
        self.current: dict | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "h2" or self.current is not None:
            return
        attr_map = {name: (value or "").strip() for name, value in attrs}
        line, _ = self.getpos()
        self.current = {"line": line, "id": attr_map.get("id", ""), "parts": []}

    def handle_data(self, data: str) -> None:
        if self.current is not None:
            self.current["parts"].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag != "h2" or self.current is None:
            return
        self.current["text"] = " ".join("".join(self.current["parts"]).split())
        self.headings.append(self.current)
        self.current = None


def build_toc(headings: list[dict]) -> list[str]:
    rows = []
    for heading in headings:
        text = html.escape(heading["text"], quote=False)
        anchor = html.escape(heading["id"], quote=True)
        rows.append(f'            <li><a href="#{anchor}">{text}</a></li>')
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="根据文章中的 h2[id] 更新左侧目录")
    parser.add_argument("path", help="文章的 HTML 文件")
    parser.add_argument("--check", action="store_true", help="只检查目录是否同步，不修改文件")
    args = parser.parse_args()

    path = Path(args.path).expanduser().resolve()
    if not path.is_file():
        print(f"错误：文件不存在：{path}", file=sys.stderr)
        return 1

    source = path.read_text(encoding="utf-8")
    if START_MARKER not in source or END_MARKER not in source:
        print(f"错误：找不到 {START_MARKER} / {END_MARKER} 目录标记。", file=sys.stderr)
        return 1

    heading_parser = HeadingParser()
    heading_parser.feed(source)
    if not heading_parser.headings:
        print("错误：文章中没有 <h2> 章节标题。", file=sys.stderr)
        return 1

    errors: list[str] = []
    seen_ids: set[str] = set()
    for heading in heading_parser.headings:
        if not heading["id"]:
            errors.append(f"第 {heading['line']} 行的 <h2> 缺少 id：{heading['text']}")
        elif heading["id"] in seen_ids:
            errors.append(f"第 {heading['line']} 行的 <h2> id 重复：{heading['id']}")
        else:
            seen_ids.add(heading["id"])
        if not heading["text"]:
            errors.append(f"第 {heading['line']} 行的 <h2> 没有文字")

    if errors:
        print("无法生成目录：", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    rows = build_toc(heading_parser.headings)
    replacement = START_MARKER + "\n" + "\n".join(rows) + "\n" + END_MARKER
    updated = MARKER_PATTERN.sub(replacement, source, count=1)

    if args.check:
        if updated != source:
            print("目录未同步：请运行 sync_toc.py 更新。", file=sys.stderr)
            return 1
        print(f"目录已同步：{len(rows)} 个章节。")
        return 0

    if updated == source:
        print(f"目录没有变化：{len(rows)} 个章节。")
        return 0
    path.write_text(updated, encoding="utf-8", newline="\n")
    print(f"已更新目录：{path}（{len(rows)} 个章节）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
