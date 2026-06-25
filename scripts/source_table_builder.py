#!/usr/bin/env python3
"""Build a Markdown source table for cybersecurity solution materials."""
# Copyright: zhengcandan

from __future__ import annotations

import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path
import sys


@dataclass
class SourceItem:
    publisher: str = ""
    title: str = ""
    url: str = ""
    point: str = ""
    chapter: str = ""
    published_date: str = ""


URL_PATTERN = re.compile(r"https?://[^\s|,，]+")


def configure_console() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass


def read_text(path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("unknown", b"", 0, 1, f"无法识别文件编码：{path}")


def clean(value: str | None) -> str:
    return (value or "").strip()


def escape_md(value: str) -> str:
    return clean(value).replace("|", "\\|").replace("\n", " ")


def infer_publisher_from_url(url: str) -> str:
    mapping = [
        ("cac.gov.cn", "国家互联网信息办公室"),
        ("miit.gov.cn", "工业和信息化部"),
        ("mps.gov.cn", "公安部"),
        ("gov.cn", "中国政府网"),
        ("npc.gov.cn", "全国人大网"),
        ("tc260.org.cn", "全国信息安全标准化技术委员会"),
        ("std.samr.gov.cn", "全国标准信息公共服务平台"),
        ("cert.org.cn", "国家互联网应急中心 CNCERT"),
        ("cnvd.org.cn", "国家信息安全漏洞共享平台 CNVD"),
        ("cnnvd.org.cn", "国家信息安全漏洞库 CNNVD"),
        ("nist.gov", "NIST"),
        ("cisa.gov", "CISA"),
        ("attack.mitre.org", "MITRE ATT&CK"),
        ("atlas.mitre.org", "MITRE ATLAS"),
        ("owasp.org", "OWASP"),
        ("enisa.europa.eu", "ENISA"),
        ("first.org", "FIRST"),
    ]
    lower_url = url.lower()
    for domain, publisher in mapping:
        if domain in lower_url:
            return publisher
    return ""


def split_structured_line(line: str) -> SourceItem | None:
    if "|" not in line:
        return None
    parts = [clean(part) for part in line.split("|")]
    if len(parts) < 3:
        return None

    # 推荐格式：发布机构 | 标题 | URL | 可用观点 | 用于章节 | 日期
    item = SourceItem()
    item.publisher = parts[0]
    item.title = parts[1] if len(parts) > 1 else ""
    item.url = parts[2] if len(parts) > 2 else ""
    item.point = parts[3] if len(parts) > 3 else ""
    item.chapter = parts[4] if len(parts) > 4 else ""
    item.published_date = parts[5] if len(parts) > 5 else ""
    return item


def parse_key_value_block(lines: list[str]) -> SourceItem | None:
    item = SourceItem()
    seen = False
    aliases = {
        "发布机构": "publisher",
        "机构": "publisher",
        "来源机构": "publisher",
        "publisher": "publisher",
        "标题": "title",
        "资料标题": "title",
        "来源": "title",
        "title": "title",
        "url": "url",
        "链接": "url",
        "网址": "url",
        "可用观点": "point",
        "观点": "point",
        "用途": "point",
        "point": "point",
        "用于章节": "chapter",
        "章节": "chapter",
        "chapter": "chapter",
        "日期": "published_date",
        "发布日期": "published_date",
        "访问日期": "published_date",
        "date": "published_date",
    }
    for line in lines:
        if ":" in line:
            key, value = line.split(":", 1)
        elif "：" in line:
            key, value = line.split("：", 1)
        else:
            continue
        field = aliases.get(clean(key).lower()) or aliases.get(clean(key))
        if not field:
            continue
        setattr(item, field, clean(value))
        seen = True
    return item if seen else None


def parse_freeform_line(line: str) -> SourceItem | None:
    url_match = URL_PATTERN.search(line)
    if not url_match:
        return None
    url = url_match.group(0)
    before = clean(line[: url_match.start()].strip(" -:：,，"))
    after = clean(line[url_match.end() :].strip(" -:：,，"))
    return SourceItem(
        publisher=infer_publisher_from_url(url),
        title=before,
        url=url,
        point=after,
    )


def parse_input(text: str) -> list[SourceItem]:
    items: list[SourceItem] = []
    block: list[str] = []

    def flush_block() -> None:
        nonlocal block
        if not block:
            return
        parsed = parse_key_value_block(block)
        if parsed:
            items.append(parsed)
        else:
            for raw in block:
                line = clean(raw)
                if not line or line.startswith("#"):
                    continue
                structured = split_structured_line(line)
                freeform = parse_freeform_line(line)
                if structured:
                    items.append(structured)
                elif freeform:
                    items.append(freeform)
        block = []

    for raw_line in text.splitlines():
        line = clean(raw_line)
        if not line:
            flush_block()
            continue
        if line.startswith("|") and line.endswith("|"):
            continue
        block.append(line)
    flush_block()

    normalized: list[SourceItem] = []
    seen_urls: set[str] = set()
    for item in items:
        if not item.url:
            match = URL_PATTERN.search(" ".join([item.publisher, item.title, item.point]))
            if match:
                item.url = match.group(0)
        if not item.publisher and item.url:
            item.publisher = infer_publisher_from_url(item.url)
        if item.url in seen_urls:
            continue
        if item.url:
            seen_urls.add(item.url)
        normalized.append(item)
    return normalized


def load_csv(path: Path) -> list[SourceItem]:
    text = read_text(path)
    rows = csv.DictReader(text.splitlines())
    items: list[SourceItem] = []
    for row in rows:
        item = SourceItem(
            publisher=clean(row.get("发布机构") or row.get("publisher")),
            title=clean(row.get("标题") or row.get("title")),
            url=clean(row.get("URL") or row.get("url")),
            point=clean(row.get("可用观点") or row.get("point")),
            chapter=clean(row.get("用于章节") or row.get("chapter")),
            published_date=clean(row.get("日期") or row.get("date")),
        )
        if item.url or item.title:
            if not item.publisher and item.url:
                item.publisher = infer_publisher_from_url(item.url)
            items.append(item)
    return items


def apply_defaults(items: list[SourceItem], default_chapter: str, default_date: str) -> list[SourceItem]:
    for item in items:
        if not item.chapter:
            item.chapter = default_chapter
        if not item.published_date:
            item.published_date = default_date
    return items


def build_table(items: list[SourceItem]) -> str:
    lines = [
        "| 来源 | 发布机构 | 日期 | URL | 可用观点 | 用于章节 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for item in items:
        source_title = item.title or item.publisher or item.url
        lines.append(
            "| "
            + " | ".join(
                [
                    escape_md(source_title),
                    escape_md(item.publisher),
                    escape_md(item.published_date),
                    escape_md(item.url),
                    escape_md(item.point),
                    escape_md(item.chapter),
                ]
            )
            + " |"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="将权威网络安全素材整理为 Markdown 来源表。"
    )
    parser.add_argument("input", help="素材输入文件，支持 txt/md/csv。")
    parser.add_argument("-o", "--output", help="输出 Markdown 文件路径。默认输出到终端。")
    parser.add_argument("--chapter", default="", help="缺省的“用于章节”字段。")
    parser.add_argument(
        "--date",
        default="访问日期：YYYY-MM-DD",
        help="缺省日期字段，默认使用占位符；正式引用前请改为实际发布日期或访问日期。",
    )
    return parser.parse_args()


def main() -> int:
    configure_console()
    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()
    if not input_path.exists():
        print(f"文件不存在：{input_path}", file=sys.stderr)
        return 2

    if input_path.suffix.lower() == ".csv":
        items = load_csv(input_path)
    else:
        items = parse_input(read_text(input_path))

    items = apply_defaults(items, args.chapter, args.date)
    if not items:
        print("未解析到素材。请检查输入格式。", file=sys.stderr)
        return 1

    table = build_table(items)
    if args.output:
        output_path = Path(args.output).expanduser().resolve()
        output_path.write_text(table, encoding="utf-8")
        print(f"素材表已生成：{output_path}")
    else:
        print(table, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
