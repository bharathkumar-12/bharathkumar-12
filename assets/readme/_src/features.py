"""Feature cards: icon chip + the profile's own sentences (emphasis kept).

Text is outlined for the art-directed look; the exact sentence is supplied as
alt text in the README so nothing is lost for assistive tech or search.
"""
from __future__ import annotations

from kit import Doc, Theme, display, n, rich_lines
from parts import ICONS_24, glyph_markup, panel, surface_defs

# key, icon, sentence (**...** = emphasis, as in the original README)
WHY = [
    ("why-global-delivery", "globe", "**6+ years** shipping production frontend systems for clients across the US, EU, and APAC"),
    ("why-vue-nuxt", "stack", "Deep specialization in **Vue.js & Nuxt.js**, with hands-on experience across React ecosystems too"),
    ("why-core-web-vitals", "gauge", "Proven ability to **improve Core Web Vitals** (LCP, CLS, INP) on real, high-traffic applications"),
    ("why-fewer-bugs", "shield", "Cut **production bugs by 50%+** through better architecture, testing, and CI discipline"),
    ("why-multi-tenant-ssr", "tenants", "Designed and shipped **multi-tenant SSR systems** serving thousands of users reliably"),
    ("why-end-to-end", "route", "Comfortable owning features end-to-end — from Figma handoff to deployment and monitoring"),
]

FOCUS = [
    ("focus-ssr-performance", "stopwatch", "Pushing SSR performance further — LCP under 1.5s, zero layout shift, real Core Web Vitals wins"),
    ("focus-open-source-tooling", "package", "Building open-source tooling around Nuxt 3 multi-tenant architecture"),
    ("focus-ai-workflows", "spark", "Integrating AI workflows into frontend systems that actually ship to production"),
    ("focus-remote-contracts", "briefcase", "Taking on remote contracts with US/EU product teams where ownership matters"),
]

W, H = 408.0, 108.0
SIZE, LEAD = 15.0, 22.0
TEXT_X = 80.0
MAX_W = W - TEXT_X - 22


def plain(sentence: str) -> str:
    return sentence.replace("**", "")


def feature(T: Theme, key: str, icon: str, sentence: str) -> str:
    f = display(600)
    doc = Doc(W, H, plain(sentence), f"Feature: {plain(sentence)}")
    surface_defs(doc, T, W, H)
    chip = 44.0
    cx0, cy0 = 20.0, (H - chip) / 2
    lines = rich_lines(f, sentence, SIZE, MAX_W, balance=True)
    block = len(lines) * LEAD
    y0 = (H - block) / 2 + LEAD / 2 + SIZE * f.cap / 2 - 1
    emph = T.text
    base = T.text2 if any(b for ln in lines for _, b, _ in ln) else T.text
    body = [panel(W, H, 18)]
    body.append(
        f'<rect x="{n(cx0 + .5)}" y="{n(cy0 + .5)}" width="{n(chip - 1)}" height="{n(chip - 1)}" rx="13" fill="{T.raised}" stroke="{T.line}"/>'
    )
    body.append(
        f'<g transform="translate({n(cx0 + (chip - 24) / 2)} {n(cy0 + (chip - 24) / 2)})">'
        + glyph_markup(doc, T, ICONS_24[icon], grid=24, stroke_w=1.9, gid="ig")
        + "</g>"
    )
    for i, line in enumerate(lines):
        for text, bold, x in line:
            body.append(doc.text(f, text, SIZE, TEXT_X + x, y0 + i * LEAD, emph if bold else base, tracking=0))
    return doc.render(f'<g fill="none">{"".join(body)}</g>')


def register_all(register) -> None:
    for key, icon, sentence in WHY + FOCUS:
        register(key)(lambda T, key=key, icon=icon, sentence=sentence: feature(T, key, icon, sentence))
