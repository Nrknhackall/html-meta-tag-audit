"""Audit common metadata in a local HTML document."""
from __future__ import annotations
import argparse
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

class MetaParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_head = False
        self.in_title = False
        self.title_parts: list[str] = []
        self.meta: list[dict[str, str | None]] = []
        self.links: list[dict[str, str | None]] = []
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "body":
            self.in_head = False
            self.in_title = False
            return
        if tag == "head": self.in_head = True
        if self.in_head and tag == "title": self.in_title = True
        if self.in_head and tag == "meta":
            self.meta.append({"name": values.get("name"), "property": values.get("property"), "httpEquiv": values.get("http-equiv"), "content": values.get("content")})
        if self.in_head and tag == "link":
            self.links.append({"rel": values.get("rel"), "href": values.get("href")})
    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
    def handle_data(self, data: str) -> None:
        if self.in_head and self.in_title: self.title_parts.append(data)
    def handle_endtag(self, tag: str) -> None:
        if tag == "title": self.in_title = False
        if tag == "head": self.in_head = False

def audit(source: str) -> dict[str, object]:
    parser = MetaParser()
    parser.feed(source)
    parser.close()
    title = " ".join("".join(parser.title_parts).split()) or None
    named: dict[str, list[dict[str, str | None]]] = {}
    for item in parser.meta:
        key = item["name"] or item["property"] or item["httpEquiv"]
        if key: named.setdefault(key.casefold(), []).append(item)
    canonical = [link for link in parser.links if "canonical" in (link["rel"] or "").casefold().split()]
    duplicates = [{"key": key, "count": len(items)} for key, items in named.items() if len(items) > 1]
    if len(canonical) > 1: duplicates.append({"key": "link:canonical", "count": len(canonical)})
    missing = []
    if not title: missing.append("title")
    for key in ("description", "viewport"):
        if not named.get(key): missing.append(f"meta:{key}")
    if not canonical: missing.append("link:canonical")
    return {"title": title, "meta": parser.meta, "links": parser.links, "canonicalLinks": canonical,
            "duplicates": duplicates, "missingRecommended": missing}

def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description="Inspect title and common metadata in a local HTML file.")
    cli.add_argument("input", type=Path)
    args = cli.parse_args(argv)
    try: source = args.input.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr); return 2
    print(json.dumps({"file": str(args.input), **audit(source)}, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__": raise SystemExit(main())
