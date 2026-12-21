#!/usr/bin/env python3
"""Sync site.json items list from completed content/ideas/*.md (in category order)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEMS_DIR = ROOT / "items"
CONTENT_IDEAS = ROOT / "content" / "ideas"
SITE_JSON = ROOT / "site.json"

CAT_ORDER = {
    "01-render-visual": 1,
    "02-combat-weapon": 2,
    "03-unit-order": 3,
    "04-terrain-vision": 4,
    "05-ui-input": 5,
    "06-engine-meta": 6,
}


def main() -> int:
    site = json.loads(SITE_JSON.read_text(encoding="utf-8"))
    # Map slug -> category from items/<slug>/source.json
    slug_cat: dict[str, str] = {}
    for d in sorted(ITEMS_DIR.iterdir()):
        sp = d / "source.json"
        if d.is_dir() and sp.is_file():
            meta = json.loads(sp.read_text(encoding="utf-8"))
            slug_cat[d.name] = meta["category"]

    # Collect all completed ideas (both ko and en present)
    done = []
    for p in sorted(CONTENT_IDEAS.glob("*.md")):
        if p.name.endswith(".en.md"):
            continue
        slug = p.stem
        if not (CONTENT_IDEAS / f"{slug}.en.md").is_file():
            continue
        cat = slug_cat.get(slug)
        if not cat:
            continue
        done.append((CAT_ORDER.get(cat, 99), slug, cat))

    done.sort()
    site["items"] = [{"slug": slug, "category": cat} for _, slug, cat in done]
    SITE_JSON.write_text(json.dumps(site, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"site.json synced: {len(site['items'])} full ko+en items")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
