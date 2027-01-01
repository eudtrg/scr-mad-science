#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the static gallery, localized article bundles and downloadable files."""

from __future__ import annotations

import base64
import gzip
import html
import json
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEMS = ROOT / "items"
CONTENT = ROOT / "content"
REF = ROOT / "ref-data"
DIST = ROOT / "dist"
FILES = DIST / "files"
DATA = DIST / "data"


def write_if_changed(path: Path, text: str) -> None:
    try:
        if path.read_bytes() == text.encode("utf-8"):
            return
    except FileNotFoundError:
        path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def compact(data) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


@cache
def directory_files(directory: Path) -> dict[str, os.DirEntry]:
    # On Windows a single directory listing already carries sizes and mtimes.
    try:
        with os.scandir(directory) as entries:
            return {e.name: e for e in entries if e.is_file()}
    except FileNotFoundError:
        return {}


def build_posters(slugs: list[str]) -> None:
    pending = []
    for slug in slugs:
        assets = directory_files(ITEMS / slug)
        video = assets.get("video.mp4")
        thumb = assets.get("thumb.webp")
        if video and (not thumb or not thumb.stat().st_size or thumb.stat().st_mtime_ns < video.stat().st_mtime_ns):
            pending.append(Path(video.path))
    if not pending:
        return

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        # Checkout timestamps may put a committed poster just before its video.
        for video in pending:
            thumb = video.with_name("thumb.webp")
            if not thumb.is_file() or not thumb.stat().st_size:
                raise SystemExit(f"ffmpeg required to generate {thumb.relative_to(ROOT)}")
        print(f"ffmpeg unavailable, using {len(pending)} existing posters older than their videos")
        return

    def extract(video: Path) -> None:
        for seek in ("2", "0.5", None):
            cmd = [ffmpeg, "-nostdin", "-v", "error", "-threads", "1"]
            if seek:
                cmd.extend(["-ss", seek])
            result = subprocess.run([
                *cmd, "-i", str(video), "-frames:v", "1", "-vf", "scale=480:-2:flags=lanczos",
                "-c:v", "libwebp", "-q:v", "80", "-threads", "1", "-f", "webp", "pipe:1",
            ], capture_output=True)
            # A seek past the end can succeed without returning a frame.
            if result.returncode == 0 and result.stdout[8:12] == b"WEBP" and len(result.stdout) > 20:
                video.with_name("thumb.webp").write_bytes(result.stdout)
                return
        raise RuntimeError(f"Cannot extract poster for {video.parent.name}: {result.stderr.decode(errors='replace')}")

    print(f"Generating {len(pending)} posters ...", flush=True)
    with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        list(pool.map(extract, pending))
    directory_files.cache_clear()


# ---------------------------------------------------------------- markdown

# Link labels may contain one level of brackets, as in firstPlayerUnit[0..11].
LINK_LABEL = r"\[((?:[^\[\]]|\[[^\[\]]*\])+)\]"


def inline(text: str, link_fn) -> str:
    codes: list[str] = []

    def keep_code(m):
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", keep_code, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", lambda m: link_fn(m.group(2), m.group(1), image=True), text)
    text = re.sub(LINK_LABEL + r"\(([^)\s]+)\)", lambda m: link_fn(m.group(2), m.group(1)), text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{html.escape(codes[int(m.group(1))])}</code>", text)


def md_to_html(src: str, link_fn) -> str:
    src = re.sub(r"<!--.*?-->", "", src, flags=re.S)
    lines = src.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    para: list[str] = []
    i = 0

    def flush():
        if para:
            body = ""
            for j, ln in enumerate(para):
                hard = ln.endswith("  ")
                body += inline(ln.strip(), link_fn)
                if j < len(para) - 1:
                    body += "<br>" if hard else " "
            out.append(f"<p>{body}</p>")
            para.clear()

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("```"):
            flush()
            lang_tag = s[3:].strip()
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            code_esc = html.escape("\n".join(buf))
            if lang_tag:
                out.append(
                    f'<div class="codebox"><div class="codebar"><span>{html.escape(lang_tag)}</span>'
                    f'<button class="cp" type="button">Copy</button></div>'
                    f'<pre class="code"><code>{code_esc}</code></pre></div>'
                )
            else:
                out.append(f'<pre class="diagram"><code>{code_esc}</code></pre>')
        elif not s:
            flush()
        elif s == "---":
            flush()
            out.append("<hr>")
        elif m := re.match(r"(#{1,4}) (.*)", s):
            flush()
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2), link_fn)}</h{n}>")
        elif s.startswith(">"):
            flush()
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote><p>{inline(' '.join(buf), link_fn)}</p></blockquote>")
            continue
        elif s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c, link_fn)}</th>" for c in head) + "</tr></thead><tbody>"
            for r in body:
                t += "<tr>" + "".join(f"<td>{inline(c, link_fn)}</td>" for c in r) + "</tr>"
            out.append(t + "</tbody></table>")
            continue
        elif s.startswith("- ") or re.match(r"\d+\. ", s):
            flush()
            tag, marker = ("ul", r"- ") if s.startswith("- ") else ("ol", r"\d+\. ")
            items = []
            while i < len(lines) and (item := re.match(marker + r"(.+)", lines[i].strip())):
                text = item.group(1)
                children = []
                i += 1
                while i < len(lines) and lines[i].startswith("  ") and (part := lines[i].strip()):
                    if part.startswith("- "):
                        children.append(part[2:])
                    elif children:
                        children[-1] += " " + part
                    else:
                        text += " " + part
                    i += 1
                body = inline(text, link_fn)
                if children:
                    body += "<ul>" + "".join(f"<li>{inline(x, link_fn)}</li>" for x in children) + "</ul>"
                items.append(f"<li>{body}</li>")
            out.append(f"<{tag}>" + "".join(items) + f"</{tag}>")
            continue
        else:
            para.append(ln)
        i += 1
    flush()
    return "\n".join(out)


# ---------------------------------------------------------------- reference data

LANGS = ("ko", "en")
LABELS = {
    "ko": {"behavior": "동작", "caveats": "주의", "uses": "쓰임", "does": "하는 일", "ends": "끝나는 때", "runs": "처리 주기",
           "usedIn": "쓰는 아이디어",
           "runsVal": {"once": "한 번", "frame": "프레임마다", "9frames": "9프레임마다", "none": "처리 없음"}},
    "en": {"behavior": "Behavior", "caveats": "Caveats", "uses": "Uses", "does": "Does", "ends": "Ends", "runs": "Runs",
           "usedIn": "Used in",
           "runsVal": {"once": "once", "frame": "every frame", "9frames": "every 9 frames", "none": "not processed"}},
}


def load_ref(lang: str):
    base = REF if lang == "ko" else REF / "en"
    eud = json.loads((base / "eud.json").read_text(encoding="utf-8"))
    dat = json.loads((base / "dat.json").read_text(encoding="utf-8"))
    return eud.get("version", ""), {e["id"]: e for e in eud["entries"]}, {t["id"]: t for t in dat["tables"]}


def ref_entry(rid: str, entries, tables, lang: str):
    if rid in entries:
        e = entries[rid]
        d = e.get("detail") or {}
        return {
            "kind": "eud", "id": rid, "name": e.get("name", rid), "ko": e.get("ko", "") if lang == "ko" else "",
            "address": e.get("address", ""), "size": e.get("size"), "count": e.get("count"),
            "perm": e.get("perm", ""), "writeNote": e.get("writeNote", ""),
            "summary": d.get("summary", ""), "behavior": d.get("behavior", []),
            "caveats": d.get("caveats", []), "uses": d.get("uses", []),
            "related": [{"id": r["id"], "note": r.get("note", "")} for r in d.get("related", [])],
        }
    m = re.fullmatch(r"dat-(\w+)-(\d+)", rid)
    if m and m.group(1) in tables:
        t, n = tables[m.group(1)], int(m.group(2))
        names = t.get("names") or []
        info = {"kind": "dat", "id": rid, "table": t["id"], "index": n,
                "name": names[n] if n < len(names) else f"{t['id']} {n}"}
        if t["id"] == "orders" and t.get("orders") and n < len(t["orders"]):
            o = t["orders"][n]
            info.update({"does": o.get("does", ""), "ends": o.get("ends", ""),
                         "runs": LABELS[lang]["runsVal"].get(o.get("runs", ""), o.get("runs", ""))})
        return info
    return None


# ---------------------------------------------------------------- download files

def split_summary(md: str) -> tuple[str, str, str]:
    """Return (title, card summary, body). The summary line is for the card only."""
    title = re.search(r"(?m)^# (.+)$", md).group(1).strip()
    m = re.search(r"(?m)^> (.+)$", md)
    summary = m.group(1).strip().replace("`", "") if m else ""
    body = re.sub(r"(?m)^# .+\n", "", md, count=1)
    if m:
        body = body.replace(m.group(0), "", 1)
    return title, summary, body.lstrip("\n")


def plain_md(md: str, refs_file: str, concept_dir: str, have_concepts: set[str]) -> str:
    """Gallery markdown -> markdown for the download zip (no gallery-only links)."""
    md = re.sub(r"<!--.*?-->\n?", "", md, flags=re.S)
    md = re.sub(r"(?m)^!\[[^\]]*\]\(result/video\.mp4\)\s*\n\n?", "", md)  # the video stays on the site
    md = re.sub(LINK_LABEL + r"\(ref:([^)\s]+)\)", lambda m: f"[{m.group(1)}]({refs_file}#{m.group(2)})", md)

    def concept(m):
        name = Path(m.group(2)).stem.removesuffix(".en")
        return f"[{m.group(1)}]({concept_dir}{name}.md)" if name in have_concepts else m.group(1)

    md = re.sub(LINK_LABEL + r"\(([^)\s]*concepts/[^)\s]+\.md)\)", concept, md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def reference_md(ids: list[str], ref: dict, lang: str) -> str:
    L = LABELS[lang]
    out = ["# SCR UMS Reference", ""]
    for rid in ids:
        r = ref[rid]
        out += [f'<a id="{rid}"></a>', "", f"## {r['name']}", ""]
        if r["kind"] == "eud":
            size = (f"{r['size']}B" + (f" × {r['count']}" if (r.get("count") or 1) > 1 else "")) if r.get("size") else ""
            meta = " · ".join(x for x in [f"`{r['address']}`" if r.get("address") else "", size, r.get("perm", ""), r.get("ko", "")] if x)
            out += [meta, ""]
            if r.get("writeNote"):
                out += [f"> {r['writeNote']}", ""]
            if r.get("summary"):
                out += [r["summary"], ""]
            for key in ("behavior", "caveats", "uses"):
                if r.get(key):
                    out += [f"**{L[key]}**", ""] + [f"- {x}" for x in r[key]] + [""]
        else:
            out += [f"{r['table']}.dat · {r['index']}", ""]
            if r.get("does"):
                out += [f"- **{L['does']}** {r['does']}", f"- **{L['ends']}** {r['ends']}", f"- **{L['runs']}** {r['runs']}", ""]
    return "\n".join(out).rstrip() + "\n"


def copy_if_changed(src: Path, dst: Path) -> None:
    existing = directory_files(dst.parent).get(dst.name)
    if existing:
        s1 = directory_files(src.parent)[src.name].stat()
        s2 = existing.stat()
        if s1.st_size == s2.st_size and s1.st_mtime_ns == s2.st_mtime_ns:
            return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def write_shared(slug: str, src_dir: Path) -> list[list[str]]:
    """Maps, build settings and sources under files/<slug>/ (same for both languages)."""
    out = FILES / slug
    pairs: list[list[str]] = []
    base, built = src_dir / "map" / "base.scx", src_dir / "map" / "built.scx"
    maps = directory_files(src_dir / "map")
    if built.name in maps:
        copy_if_changed(built, out / f"{slug}.scx")
        pairs.append([f"{slug}.scx", f"{slug}.scx"])
    if base.name in maps:
        copy_if_changed(base, out / f"{slug}-base.scx")
        pairs.append([f"{slug}-base.scx", f"{slug}-base.scx"])
    eds_path = src_dir / "src" / "build.eds"
    if eds_path.is_file():
        eds = eds_path.read_text(encoding="utf-8")
        eds = re.sub(r"(?m)^input:.*$", f"input: {slug}-base.scx", eds)
        eds = re.sub(r"(?m)^output:.*$", f"output: {slug}.scx", eds)
        write_if_changed(out / "build.eds", eds)
        pairs.append(["build.eds", "build.eds"])
    order = {"tech.eps": 0, "main.eps": 1, "stage.eps": 2}
    sources = [name for name in directory_files(src_dir / "src") if name.endswith((".eps", ".py"))]
    for name in sorted(sources, key=lambda n: (order.get(n, 9), n)):
        copy_if_changed(src_dir / "src" / name, out / name)
        pairs.append([name, name])
    return pairs


def prepare_lang(outputs: dict[Path, str], slug: str, lang: str, readme: str,
                 concept_files: dict[str, str], refs_text: str) -> list[list[str]]:
    """README, concept cards and reference entries under files/<slug>/<lang>/."""
    out = FILES / slug / lang
    pairs: list[list[str]] = []

    def text(path, s):
        outputs[out / path] = s
        pairs.append([f"{lang}/{path}", path])

    text("README.md", readme)
    for name, body in concept_files.items():
        text(f"concepts/{name}.md", body)
    if refs_text:
        text("reference.md", refs_text)
    return pairs


def attach_html(slug: str, pairs: list[list[str]]) -> str:
    top: list[str] = []
    for _, zpath in pairs:
        head = zpath.split("/")[0] + "/" if "/" in zpath else zpath
        if head not in top:
            top.append(head)
    parts: list[str] = []
    for m in top:
        if m.endswith((".eps", ".eds", ".py")):
            parts.append(f'<a href="#" class="srcfile" data-file="{html.escape(m)}">{html.escape(m)}</a>')
        else:
            parts.append(html.escape(m))
    files = " · ".join(parts)
    return (f'<hr><div class="attach"><button class="dl" data-zip="{html.escape(slug)}">'
            f'Download {html.escape(slug)}.zip</button>'
            f'<div class="files">{files}</div></div>')


# ---------------------------------------------------------------- build

def link_maker(slug: str, refs: list, concepts: list, used_refs: set, concept_titles: dict):
    def link(url: str, text: str, image: bool = False) -> str:
        if image:
            if url.endswith("video.mp4"):
                return (f'<video class="demo" src="files/{slug}/video.mp4" poster="files/{slug}/thumb.webp" '
                        f'controls autoplay muted loop '
                        f'playsinline preload="metadata" aria-label="{text}"></video>')
            return f'<img src="{html.escape(url)}" alt="{text}">'
        if url.startswith("ref:"):
            rid = url[4:]
            used_refs.add(rid)
            if rid not in refs:
                refs.append(rid)
            return f'<a href="#" class="ref" data-ref="{html.escape(rid)}">{text}</a>'
        if url.endswith(".md") and "concepts/" in url:
            name = Path(url).stem.removesuffix(".en")
            concept_titles.setdefault(name, text)
            if name not in concepts:
                concepts.append(name)
            return f'<a href="#" class="concept" data-concept="{html.escape(name)}">{text}</a>'
        return f'<a href="{html.escape(url)}">{text}</a>'

    return link


def render(md: str, link_fn) -> str:
    out = md_to_html(md, link_fn)
    return re.sub(r"<p>(<video class=\"demo\"[^>]*></video>)</p>", r"\1", out)


def ref_summary(r: dict) -> dict:
    if r["kind"] == "dat":
        sub = f"{r['table']}.dat {r['index']}"
    else:
        sub = " · ".join(filter(None, [r["ko"], r["address"]]))
    result = {"id": r["id"], "name": r["name"], "sub": sub}
    # A link to an address inside a documented block can use its containing entry.
    if r["id"].startswith("eud-") and r.get("size") and r.get("count") == 1:
        result["size"] = r["size"]
    return result


def write_outputs(outputs: dict[Path, str]) -> None:
    # Compare independent small files concurrently, in batches to keep overhead low.
    def write_batch(batch):
        for path, text in batch:
            write_if_changed(path, text)

    files = list(outputs.items())
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(write_batch, (files[i::4] for i in range(4))))


def poster_is_wide(path: Path) -> bool:
    """Read the WebP canvas size without decoding the poster."""
    with path.open("rb") as f:
        header = f.read(30)
    chunk = header[12:16]
    if len(header) < 30 or header[8:12] != b"WEBP":
        raise ValueError(f"Invalid poster: {path}")
    if chunk == b"VP8 ":
        width = int.from_bytes(header[26:28], "little") & 0x3fff
        height = int.from_bytes(header[28:30], "little") & 0x3fff
    elif chunk == b"VP8L":
        bits = int.from_bytes(header[21:25], "little")
        width, height = (bits & 0x3fff) + 1, ((bits >> 14) & 0x3fff) + 1
    elif chunk == b"VP8X":
        width = int.from_bytes(header[24:27], "little") + 1
        height = int.from_bytes(header[27:30], "little") + 1
    else:
        raise ValueError(f"Unknown WebP format: {path}")
    return width > height * 2


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate key in taxonomy: {key}")
        obj[key] = value
    return obj


def load_taxonomy(site):
    tax = json.loads((ROOT / "taxonomy.json").read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    items = tax["items"]
    slugs = {i["slug"] for i in site["items"]}
    if slugs != items.keys() or len(site["items"]) != len(slugs) or len(slugs) != tax["item_count"]:
        raise SystemExit(f"Slug mismatch: site={len(site['items'])} unique={len(slugs)} "
                         f"taxonomy={len(items)} expected={tax['item_count']} "
                         f"missing={sorted(slugs - items.keys())} extra={sorted(items.keys() - slugs)}")

    added = [it.get("added") for it in items.values()]
    if not all(type(n) is int for n in added) or sorted(added) != list(range(1, len(items) + 1)):
        raise SystemExit("Addition order must contain each integer from 1 to the item count exactly once")

    halls = sorted(tax["halls"], key=lambda h: h["order"])
    shelves = {s["id"]: s for s in tax["shelves"]}
    ordered = [shelves[s] for h in halls for s in h["shelves"]]
    order = [slug for s in ordered for slug in s["items"]]
    if len(order) != len(slugs) or set(order) != slugs:
        raise SystemExit("Every slug must have exactly one primary shelf")
    for h in halls:
        for sid in h["shelves"]:
            for rank, slug in enumerate(shelves[sid]["items"], 1):
                it = items[slug]
                if (shelves[sid]["hall"], it["hall"], it["shelf"], it["rank"]) != (h["id"], h["id"], sid, rank):
                    raise SystemExit(f"Inconsistent topic or rank for {slug}")
    # Keep bilingual search vocabulary without shipping filter definitions.
    terms = []
    term_ids = {}
    for axis, facet in tax["facets"].items():
        for option in facet["options"]:
            term_ids[axis, option["id"]] = len(terms)
            words = list(option["label"].values())
            for aliases in option.get("aliases", {}).values():
                words.extend(aliases)
            terms.append(words)
    hall_ids = {h["id"]: i for i, h in enumerate(halls)}
    shelf_ids = {s["id"]: i for i, s in enumerate(ordered)}
    meta = {
        "halls": [{"id": h["id"], "label": h["label"], "count": h["count"],
                   "shelves": [shelf_ids[s] for s in h["shelves"]]} for h in halls],
        "shelves": [{k: s[k] for k in ("id", "hall", "label", "count", "keywords")} for s in ordered],
        "terms": terms,
        "ui": {k: tax["ui"][k] for k in ("result_count", "see_also", "related", "previous", "next")},
    }
    cards = {}
    for slug in order:
        it = items[slug]
        cards[slug] = {
            "slug": slug, "hall": hall_ids[it["hall"]], "shelf": shelf_ids[it["shelf"]],
            "added": it["added"],
            "also": [shelf_ids[s] for s in it["also"]],
            "terms": [term_ids[axis, key] for axis in tax["facets"] for key in it[axis]],
        }
    return items, meta, cards


def main() -> None:
    directory_files.cache_clear()
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    taxonomy, meta, cards = load_taxonomy(site)
    DIST.mkdir(parents=True, exist_ok=True)
    FILES.mkdir(parents=True, exist_ok=True)

    wanted_slugs = {it["slug"] for it in site["items"]}
    build_posters(sorted(wanted_slugs))
    for d in list(FILES.iterdir()):
        if d.is_dir() and d.name not in wanted_slugs:
            shutil.rmtree(d)

    outputs: dict[Path, str] = {}
    keep_files: set[Path] = set()
    data_items = []
    raw: dict[str, dict] = {}          # slug -> lang -> markdown body (full items)
    for it in site["items"]:
        slug = it["slug"]
        for filename in ("video.mp4", "thumb.webp"):
            src = ITEMS / slug / filename
            if filename in directory_files(src.parent):
                dst = FILES / slug / filename
                copy_if_changed(src, dst)
                keep_files.add(dst)
        rec = {"slug": slug, "full": f"{slug}.md" in directory_files(CONTENT / "ideas")}
        data_items.append(rec)

    version = ""
    out_ref: dict[str, dict] = {}
    concepts_out: dict[str, dict] = {}
    for lang in LANGS:
        version, entries, tables = load_ref(lang)
        used_refs: set[str] = set()
        concept_titles: dict[str, str] = {}
        sfx = "" if lang == "ko" else ".en"

        for rec, it in zip(data_items, site["items"]):
            slug = rec["slug"]
            md_path = CONTENT / "ideas" / f"{slug}{sfx}.md"
            if rec["full"] and md_path.name in directory_files(md_path.parent):
                md = md_path.read_text(encoding="utf-8")
                title, summary, body = split_summary(md)
                refs, cons = [], []
                rec[lang] = {"title": title, "summary": summary, "refs": refs, "concepts": cons,
                             "html": render(body, link_maker(slug, refs, cons, used_refs, concept_titles))}
                raw.setdefault(slug, {})[lang] = body
            else:
                rec[lang] = {"title": it.get("title" if lang == "ko" else "title_en", it.get("title", slug)),
                             "summary": it.get("summary" if lang == "ko" else "summary_en", it.get("summary", "")),
                             "refs": [], "concepts": [], "html": ""}

        cons_lang: dict[str, dict] = {}
        for f in sorted((CONTENT / "concepts").glob(f"*{sfx}.md") if sfx else
                        [p for p in (CONTENT / "concepts").glob("*.md") if not p.name.endswith(".en.md")]):
            name = f.name.removesuffix(".en.md").removesuffix(".md")
            md = f.read_text(encoding="utf-8")
            title = re.search(r"(?m)^# (.+)$", md).group(1).strip()
            body = re.sub(r"(?m)^# .+\n", "", md, count=1)
            crefs: list[str] = []
            cons_lang[name] = {"title": title, "md": body, "refs": crefs,
                               "html": render(body, link_maker("", crefs, [], used_refs, {}))}
        for name, t in concept_titles.items():
            cons_lang.setdefault(name, {"title": t, "html": "", "missing": True, "refs": []})
        # which ideas use each concept card
        for name, c in cons_lang.items():
            users = [r for r in data_items if name in r[lang]["concepts"]]
            c["usedIn"] = [r["slug"] for r in users]

        # Follow related entries to closure, including links from secondary entries.
        ref = {}
        pending = set(used_refs)
        while pending:
            rid = pending.pop()
            entry = ref_entry(rid, entries, tables, lang)
            if not entry:
                raise SystemExit(f"[{lang}] Missing reference: {rid}")
            ref[rid] = entry
            pending.update(r["id"] for r in entry.get("related", []) if r["id"] not in ref)
        for rid, entry in ref.items():
            for related in entry.get("related", []):
                related["name"] = ref[related["id"]]["name"]
            outputs[DATA / "refs" / f"{rid}.{lang}.json"] = compact(entry)
        out_ref[lang] = ref

        # download files for this language
        have = {n for n, c in cons_lang.items() if not c.get("missing")}
        downloads = {
            n: plain_md(f"# {cons_lang[n]['title']}\n\n{cons_lang[n]['md']}", "../reference.md", "", have)
            for n in have
        }
        for rec in data_items:
            if not rec["full"]:
                continue
            slug = rec["slug"]
            cnames = [n for n in rec[lang]["concepts"] if n in have]
            ids = list(dict.fromkeys(rec[lang]["refs"] + [r for n in cnames for r in cons_lang[n]["refs"]]))
            title = rec[lang]["title"]
            readme = plain_md(f"# {title}\n\n{raw[slug][lang]}", "reference.md", "concepts/", have)
            cfiles = {n: downloads[n] for n in cnames}
            rec.setdefault("files", {})[lang] = prepare_lang(
                outputs, slug, lang, readme, cfiles, reference_md(ids, ref, lang) if ids else ""
            )
        # The standalone reader loads one language on demand. Article links
        # still load individual cards with their article backlinks.
        outputs[DATA / f"concepts.{lang}.json"] = compact([
            {"name": name, "title": c["title"], "html": c["html"]}
            for name, c in cons_lang.items() if not c.get("missing")
        ])
        for name, c in cons_lang.items():
            concepts_out.setdefault(name, {})[lang] = c["title"]
            outputs[DATA / "concepts" / f"{name}.{lang}.json"] = compact(
                {k: v for k, v in c.items() if k not in ("md", "refs")}
            )

    records = {rec["slug"]: rec for rec in data_items}
    catalog = list(cards.values())
    src_order = {"tech.eps": 0, "main.eps": 1, "stage.eps": 2, "build.eds": 3}
    for rec in data_items:
        slug = rec["slug"]
        card = cards[slug]
        card["full"] = rec["full"]
        if poster_is_wide(ITEMS / slug / "thumb.webp"):
            card["wide"] = True
        topic = taxonomy[slug]
        shared = write_shared(slug, ITEMS / slug) if rec["full"] else []
        for rel, _ in shared:
            keep_files.add(FILES / slug / rel)
        sources = sorted(
            [zpath for _, zpath in shared if zpath.endswith((".eps", ".eds", ".py"))],
            key=lambda n: (src_order.get(n, 9), n),
        )
        for lang in LANGS:
            article = rec[lang]
            card[lang] = {k: article[k] for k in ("title", "summary")}
            if rec["full"]:
                files = rec["files"][lang] + shared
                outputs[DATA / "items" / f"{slug}.{lang}.json"] = compact({
                    **{k: topic[k] for k in ("hall", "shelf", "units", "maps", "traits", "rank", "also")},
                    "related": [{"slug": s, "title": records[s][lang]["title"]} for s in topic["related"][:3]],
                    "html": article["html"] + attach_html(slug, files),
                    "refs": [ref_summary(out_ref[lang][rid]) for rid in article["refs"]],
                    "concepts": [{"name": n, "title": concepts_out[n][lang]} for n in article["concepts"]],
                    "sources": sources, "files": files,
                })

    write_outputs(outputs)
    keep_files.update(outputs.keys())
    for sub in (DATA / "items", DATA / "concepts", DATA / "refs"):
        if sub.is_dir():
            for p in sub.iterdir():
                if p.is_file() and p not in outputs:
                    p.unlink()
    for slug in wanted_slugs:
        sdir = FILES / slug
        if not sdir.is_dir():
            continue
        for p in list(sdir.rglob("*")):
            if p.is_file() and p not in keep_files:
                p.unlink()
        for p in sorted((d for d in sdir.rglob("*") if d.is_dir()), reverse=True):
            try:
                p.rmdir()
            except OSError:
                pass
    data = {"site": {k: site[k] for k in ("title", "title_en", "links")},
            "items": catalog, **meta,
            "labels": {l: {k: v for k, v in LABELS[l].items() if k != "runsVal"} for l in LANGS}}
    tpl = (Path(__file__).parent / "template.html").read_text(encoding="utf-8")
    # The bilingual summaries alone exceed the HTML budget. Keep them inline
    # with deterministic gzip so the grid needs no catalog request.
    payload = base64.b64encode(gzip.compress(compact(data).encode("utf-8"), mtime=0)).decode("ascii")
    posters = "\n".join(
        f'<link rel="preload" as="image" href="files/{card["slug"]}/thumb.webp" fetchpriority="high">'
        for card in catalog[:8]
    )
    page = tpl.replace("<!--POSTERS-->", posters).replace("/*CATALOG*/", payload)
    write_if_changed(DIST / "index.html", page)
    write_if_changed(DIST / ".nojekyll", "")
    write_if_changed(DIST / "README.md", (
        f"# {site['title_en']} · {site['title']}\n\n"
        "StarCraft: Remastered (`1.23.10.13515`) custom map techniques gallery "
        f"({len(data_items)} techniques · {len(concepts_out)} concept cards · KOR/ENG).\n\n"
        "[Live gallery](https://eudtrg.github.io/mad-science-facility/)\n"
    ))
    print(f"items {len(data_items)} (full {sum(r['full'] for r in data_items)}), concepts {len(concepts_out)}, "
          f"ref rows ko {len(out_ref['ko'])} / en {len(out_ref['en'])}, ref-data {version} -> dist/")


if __name__ == "__main__":
    main()
