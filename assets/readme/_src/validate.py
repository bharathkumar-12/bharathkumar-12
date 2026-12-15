"""Validate the README asset collection. Standard library only.

usage:  python3 -I validate.py REPO_ROOT [ORIGINAL_README.md]

REPO_ROOT holds README.md and assets/readme/{dark,light}/**.svg.
With ORIGINAL_README.md it also checks that the text of the previous README is still present
(as visible text or as image alt text) and reports which external URLs were added or removed.

Exit status is 1 if any check fails.
"""
from __future__ import annotations

import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from html import unescape
from html.parser import HTMLParser

root = os.path.abspath(sys.argv[1])
original = sys.argv[2] if len(sys.argv) > 2 else None
ASSETS = os.path.join(root, "assets", "readme")
THEMES = ("dark", "light")
FOLDERS = ("dark", "light", "compact")  # compact/: narrow-viewport variants (dark panel, both schemes)

failures: list[str] = []
notes: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)
    print("  FAIL", msg)


def section(title: str) -> None:
    print(f"\n== {title}")


# ---------------------------------------------------------------- SVG files --
SVG_NS = "{http://www.w3.org/2000/svg}"
ALLOWED_URLS = {"http://www.w3.org/2000/svg", "http://www.w3.org/1999/xlink"}
# fill is used only for the three region labels of the hero emblem (tiny, 9 s loop)
ANIMATABLE = {"transform", "opacity", "stroke-dashoffset", "fill"}
IGNORED_IN_KEYFRAMES = {"animation-timing-function"}
BUDGET_KB = 60

svgs: dict[str, dict[str, str]] = {t: {} for t in FOLDERS}
for theme in FOLDERS:
    base = os.path.join(ASSETS, theme)
    for dirpath, _dirs, files in os.walk(base):
        for f in sorted(files):
            if f.endswith(".svg"):
                rel = os.path.relpath(os.path.join(dirpath, f), base).replace(os.sep, "/")
                with open(os.path.join(dirpath, f), encoding="utf-8") as fh:
                    svgs[theme][rel] = fh.read()
            else:
                fail(f"unexpected file in {theme}/: {os.path.join(dirpath, f)}")

section("SVG inventory")
names_dark, names_light = set(svgs["dark"]), set(svgs["light"])
print(f"  dark: {len(names_dark)} files   light: {len(names_light)} files   compact: {len(svgs['compact'])} files")
if names_dark != names_light:
    fail(f"dark/light file sets differ: {sorted(names_dark ^ names_light)}")
for need in ("hero.svg", "diagram.svg"):
    if need not in svgs["compact"]:
        fail(f"compact/{need} is missing")

section("SVG safety, structure and accessibility")
anim_files = 0
for theme in FOLDERS:
    for name, text in svgs[theme].items():
        tag = f"{theme}/{name}"
        try:
            tree = ET.fromstring(text)
        except ET.ParseError as exc:
            fail(f"{tag}: not well-formed XML ({exc})")
            continue
        if tree.tag != SVG_NS + "svg":
            fail(f"{tag}: root element is not <svg>")
        for attr in ("width", "height", "viewBox"):
            if attr not in tree.attrib:
                fail(f"{tag}: missing {attr}")
        w, h = float(tree.attrib.get("width", 0)), float(tree.attrib.get("height", 0))
        vb = [float(v) for v in tree.attrib.get("viewBox", "0 0 0 0").split()]
        if vb[2:] != [w, h]:
            fail(f"{tag}: viewBox {vb} does not match width/height {w}x{h}")
        if tree.attrib.get("role") != "img":
            fail(f"{tag}: missing role=img")
        if tree.find(f"{SVG_NS}title") is None:
            fail(f"{tag}: missing <title>")
        elements = [e.tag.replace(SVG_NS, "") for e in tree.iter()]
        for banned in ("script", "foreignObject", "iframe", "object", "embed", "audio", "video", "a"):
            if banned in elements:
                fail(f"{tag}: contains <{banned}>")
        if "text" in elements or "tspan" in elements or re.search(r"font-family|font-size", text):
            fail(f"{tag}: live text / font reference (text must be outlined)")
        if re.search(r"\son[a-z]+\s*=", text):
            fail(f"{tag}: inline event handler attribute")
        if re.search(r"javascript:|@import|expression\(", text, re.I):
            fail(f"{tag}: javascript:/@import/expression()")
        for url in re.findall(r"https?://[^\s\"')<>]+", text):
            if url not in ALLOWED_URLS:
                fail(f"{tag}: external URL {url}")
        for ref in re.findall(r'(?:xlink:)?href="([^"]*)"', text):
            if not (ref.startswith("#") or re.match(r"data:image/(webp|png|jpeg);base64,", ref)):
                fail(f"{tag}: href={ref[:60]!r} is neither a fragment nor an embedded image")
        for ref in re.findall(r"url\(([^)]*)\)", text):
            ref = ref.strip("'\" ")
            if not (ref.startswith("#") or ref.startswith("data:")):
                fail(f"{tag}: url({ref[:50]}) is not a local reference")
        # a stroked shape with no fill anywhere up its ancestry would paint a black interior
        parents = {c: p for p in tree.iter() for c in p}
        for el in tree.iter():
            kind = el.tag.replace(SVG_NS, "")
            if kind in ("path", "circle", "ellipse", "rect", "polygon", "polyline") and "stroke" in el.attrib:
                node, has_fill = el, False
                while node is not None:
                    if "fill" in node.attrib:
                        has_fill = True
                        break
                    node = parents.get(node)
                if not has_fill:
                    fail(f"{tag}: <{kind}> has a stroke but no fill (it would be filled black)")
                    break
        ids = re.findall(r'\sid="([^"]+)"', text)
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            fail(f"{tag}: duplicate ids {sorted(dupes)}")
        idset = set(ids)
        for ref in re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', text):
            ref = ref[0] or ref[1]
            if ref not in idset:
                fail(f"{tag}: unresolved reference #{ref}")
        # motion rules
        if "@keyframes" in text:
            anim_files += 1
            if not re.search(r"@media\s*\(prefers-reduced-motion:\s*reduce\)", text):
                fail(f"{tag}: animated but has no prefers-reduced-motion rule")
            for body in re.findall(r"@keyframes\s+[\w-]+\s*\{((?:[^{}]|\{[^{}]*\})*)\}", text):
                for prop in set(re.findall(r"([a-z-]+)\s*:", body)) - IGNORED_IN_KEYFRAMES:
                    if prop not in ANIMATABLE:
                        fail(f"{tag}: keyframes animate '{prop}' (allowed: {sorted(ANIMATABLE)})")
        else:
            if re.search(r"animation\s*:", text):
                fail(f"{tag}: animation declared without @keyframes")
print(f"  {sum(len(v) for v in svgs.values())} files checked; {anim_files} contain CSS animation")

section("Size report")
rows = []
for theme in FOLDERS:
    for name, text in svgs[theme].items():
        rows.append((len(text.encode()), f"{theme}/{name}"))
rows.sort(reverse=True)
total = sum(r[0] for r in rows)
per = {f: sum(len(t.encode()) for t in svgs[f].values()) / 1024 for f in FOLDERS}
print(f"  total {total/1024:.0f} KB over {len(rows)} files (" + ", ".join(f"{f} {kb:.0f} KB" for f, kb in per.items()) + ")")
for size, name in rows[:5]:
    print(f"  largest  {size/1024:5.1f} KB  {name}")
for size, name in rows:
    if size > BUDGET_KB * 1024:
        fail(f"{name}: {size/1024:.0f} KB exceeds the {BUDGET_KB} KB budget")
by_kind: dict[str, list[int]] = {}
for size, name in rows:
    kind = name.split("/", 1)[1].split("/")[0].split("-")[0].replace(".svg", "")
    by_kind.setdefault(kind, []).append(size)
print("  by family (per file, KB):", ", ".join(f"{k} {min(v)/1024:.1f}–{max(v)/1024:.1f}" for k, v in sorted(by_kind.items())))

# ------------------------------------------------------------------- README --
readme_path = os.path.join(root, "README.md")
with open(readme_path, encoding="utf-8") as fh:
    readme = fh.read()


class Scan(HTMLParser):
    VOID = {"img", "source", "br", "hr", "meta", "link", "input"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.imgs: list[dict[str, str | None]] = []
        self.sources: list[dict[str, str | None]] = []
        self.links: list[str] = []
        self.text: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img":
            self.imgs.append(a)
        elif tag == "source":
            self.sources.append(a)
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"unbalanced </{tag}> (open: {self.stack[-3:]})")
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()

    def handle_data(self, data):
        self.text.append(data)


section("README structure")
scan = Scan()
scan.feed(readme)
scan.close()
for err in scan.errors:
    fail(f"README HTML: {err}")
if scan.stack:
    fail(f"README HTML: unclosed tags {scan.stack}")
print(f"  {len(scan.imgs)} <img>, {len(scan.sources)} <source>, {len(scan.links)} links; {len(readme.encode())/1024:.1f} KB")

section("README image paths, alt text and widths")
local_refs = set()
for img in scan.imgs:
    src = img.get("src") or ""
    if "alt" not in img:
        fail(f"<img src={src[:70]!r}> has no alt attribute")
    if not src.startswith("http"):
        local_refs.add(src)
        full = os.path.join(root, src)
        if not os.path.isfile(full):
            fail(f"missing file {src}")
            continue
        if src.endswith(".svg"):
            head = open(full, encoding="utf-8").read(300)
            w = re.search(r'width="([\d.]+)"', head).group(1)
            h = re.search(r'height="([\d.]+)"', head).group(1)
            if img.get("width") not in (None, "100%", str(int(float(w)))):
                fail(f"{src}: width attr {img.get('width')} != svg width {w}")
            if img.get("height") is not None:
                fail(f"{src}: has a height attribute; SVGs would letterbox in a narrow column (set width only)")
            if img.get("width") is None:
                fail(f"{src}: <img> has no width")
    elif not img.get("alt"):
        fail(f"remote image without alt: {src[:70]}")
for s in scan.sources:
    for ref in (s.get("srcset") or "").split(","):
        ref = ref.strip().split(" ")[0]
        if ref and not ref.startswith("http"):
            local_refs.add(ref)
            if not os.path.isfile(os.path.join(root, ref)):
                fail(f"missing file {ref}")
empty_alt = [i.get("src") for i in scan.imgs if i.get("alt") == ""]
print(f"  local files referenced: {len(local_refs)}; decorative (empty alt): {[os.path.basename(p) for p in sorted(set(empty_alt))]}")
used = {p[len("assets/readme/"):] for p in local_refs if p.startswith("assets/readme/")}
on_disk = {f"{t}/{n}" for t in FOLDERS for n in svgs[t]}
orphans = sorted(on_disk - used)
if orphans:
    fail(f"assets not referenced by README: {orphans}")
else:
    print("  every asset on disk is referenced by README.md, and every reference exists")
pairs = [(f"dark/{n}", f"light/{n}") for n in svgs["light"]]
for d, l in pairs:
    if (d in used) != (l in used):
        fail(f"{d}/{l}: only one theme variant is referenced")

# ---------------------------------------------------- original-text checks ---
EMOJI = re.compile(
    "[\U0001F000-\U0001FAFF☀-➿️‍⭐⬆-⬇]+"
)


def norm(text: str) -> str:
    text = unescape(text)
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("**", "")
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = EMOJI.sub("", text)
    return re.sub(r"\s+", "", text).lower()  # compare without whitespace: tags split sentences into text nodes


if original:
    section("Original README text still present")
    with open(original, encoding="utf-8") as fh:
        orig = fh.read()
    sentences: list[str] = []
    for line in orig.splitlines():
        s = line.strip()
        if not s or s.startswith(("<", "[![", "---")):
            continue
        s = re.sub(r"^#+\s*", "", s)
        s = re.sub(r"^[-*]\s+", "", s)
        sentences.append(s)
    haystack_parts = list(scan.text) + [i.get("alt") or "" for i in scan.imgs]
    haystack = norm("".join(haystack_parts))
    missing = [s for s in sentences if norm(s) not in haystack]
    for s in missing:
        fail(f"original text not found in README text/alt: {s[:90]!r}")
    print(f"  {len(sentences) - len(missing)}/{len(sentences)} original text lines present")

    section("External URLs: original vs new")

    def urls(text: str) -> set[str]:
        found = set(re.findall(r"https?://[^\s\"')<>\]]+", unescape(text)))
        return {u.rstrip(".,") for u in found}

    old_u, new_u = urls(orig), urls(readme)

    def host(u: str) -> str:
        return re.sub(r"^https?://([^/?#]+).*", r"\1", u)

    print("  hosts removed:", sorted({host(u) for u in old_u} - {host(u) for u in new_u}))
    print("  hosts added:  ", sorted({host(u) for u in new_u} - {host(u) for u in old_u}))
    same_links = sorted(u for u in old_u if u in new_u)
    print(f"  unchanged URLs: {len(same_links)}")
    for u in same_links:
        print("    =", u)
    for u in sorted(old_u - new_u):
        print("    - removed:", u[:120])
    for u in sorted(new_u - old_u):
        print("    + added:  ", u[:120])
    # every original *link target* (not image URL) must still be linked
    no_images = re.sub(r"!\[[^\]]*\]\([^)]*\)", "IMG", orig)
    for href in re.findall(r"\[[^\]]*\]\((https?://[^)]+)\)", no_images) + re.findall(r'<a href="(https?://[^"]+)"', orig):
        if href not in scan.links and href.rstrip("/") not in [l.rstrip("/") for l in scan.links]:
            if href.rstrip("/") == "https://skillicons.dev":
                note = "link to skillicons.dev dropped: the third-party icon set is replaced by original tiles"
                if note not in notes:
                    notes.append(note)
            else:
                fail(f"original link no longer present: {href}")

print("\n== Summary")
for n in notes:
    print("  note:", n)
if failures:
    print(f"  {len(failures)} check(s) FAILED")
    raise SystemExit(1)
print("  all checks passed")
