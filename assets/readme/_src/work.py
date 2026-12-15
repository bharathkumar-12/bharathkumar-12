"""'Selected work' project cards: embedded screenshot + name + tagline + stack."""
from __future__ import annotations

import base64
import os

from kit import Doc, Theme, display, lin_grad, mono, n, wrap
from parts import ICONS_24, glyph_markup, panel, surface_defs

HERE = os.path.dirname(os.path.abspath(__file__))

# Facts come from the portfolio's project data (names, taglines, stacks, repositories).
WORK = [
    dict(
        key="meal-pilot",
        name="MealPilot",
        tagline="Weekly meal planner with a grounded assistant",
        tech=["Nuxt 3", "Vue 3", "TypeScript", "Tailwind CSS 4"],
        repo="MealPilot",
        shot="the weekly planner view",
    ),
    dict(
        key="roster",
        name="Roster",
        tagline="Member directory with real sign-in",
        tech=["Nuxt 3", "TypeScript", "PostgreSQL", "Pinia"],
        repo="nuxt3-postgres-auth",
        shot="the member directory",
    ),
    dict(
        key="embryology-kpi",
        name="Embryology KPI Dashboard",
        tagline="Lab quality indicators with control charts and actions",
        tech=["Vue 3", "Pinia", "Chart.js", "Tailwind CSS 3"],
        repo="Dynamic-Dashboard",
        shot="the KPI overview",
    ),
    dict(
        key="nuxtlens",
        name="NuxtLens",
        tagline="Editorial dashboard for a small publication",
        tech=["Nuxt 3", "Vue 3", "TypeScript", "Pinia"],
        repo="nuxt3-article-dashboard",
        shot="the article feed",
    ),
    dict(
        key="expense-tracker",
        name="Smart Expense Tracker",
        tagline="Type “Lunch 250 yesterday” and it becomes a transaction",
        tech=["Vue 3", "Pinia", "Vue Router", "Tailwind CSS 3"],
        repo="Expense-Tracker",
        shot="the monthly overview",
    ),
    dict(
        key="expert-resumes",
        name="Expert Resumes",
        tagline="Resume builder with live preview, review checks and job match",
        tech=["Nuxt 3", "Vue 3", "Pinia", "Tailwind CSS 3"],
        repo="expert-resumes",
        shot="the resume builder",
    ),
]

W, H = 408.0, 402.0
PAD = 10.0
IMG_W = W - 2 * PAD
IMG_H = round(IMG_W * 0.625, 1)  # 16:10


def _b64(path: str) -> str:
    with open(path, "rb") as fh:
        return base64.b64encode(fh.read()).decode()


def card(T: Theme, item: dict, order: int) -> str:
    f, m = display(600), mono(500)
    doc = Doc(W, H, item["name"], f"Project card for {item['name']}: {item['tagline']}. Stack: {', '.join(item['tech'])}.")
    surface_defs(doc, T, W, H)
    doc.add_def(f'<clipPath id="ic"><rect x="{n(PAD)}" y="{n(PAD)}" width="{n(IMG_W)}" height="{n(IMG_H)}" rx="12"/></clipPath>')
    doc.add_def(lin_grad("sh", [(0, "#FFFFFF"), (0.5, "#FFFFFF"), (1, "#FFFFFF")], 0, 0, 1, 0, opacity=[0, 0.22 if T.mode == "dark" else 0.5, 0]))
    img = _b64(os.path.join(HERE, "previews", f"{item['key']}-{T.mode}.webp"))
    ix, iy = PAD, PAD
    body = [panel(W, H, 20)]
    body.append(
        f'<image href="data:image/webp;base64,{img}" x="{n(ix)}" y="{n(iy)}" width="{n(IMG_W)}" height="{n(IMG_H)}" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#ic)"/>'
    )
    body.append(
        f'<rect x="{n(ix + .5)}" y="{n(iy + .5)}" width="{n(IMG_W - 1)}" height="{n(IMG_H - 1)}" rx="11.5" stroke="{T.line}"/>'
    )
    body.append(
        f'<g clip-path="url(#ic)"><g transform="skewX(-18)"><rect class="sheen" x="-140" y="{n(iy)}" width="90" height="{n(IMG_H)}" fill="url(#sh)"/></g></g>'
    )
    y = iy + IMG_H
    name_b = y + 38
    body.append(doc.text(f, item["name"], 19.5, 22, name_b, T.text, tracking=-0.01))
    tag_lines = wrap(f, item["tagline"], 13.5, W - 44 - 8)
    for i, line in enumerate(tag_lines[:2]):
        body.append(doc.text(f, line, 13.5, 22, name_b + 25 + i * 19, T.text2))
    sep_y = H - 50
    body.append(f'<path d="M22 {n(sep_y)}H{n(W - 22)}" stroke="{T.line}"/>')
    tech = "  ·  ".join(item["tech"])
    body.append(doc.text(m, tech.replace("  ·  ", " · "), 11, 22, H - 24, T.text3, tracking=0.02))
    body.append(
        f'<g transform="translate({n(W - 22 - 18)} {n(H - 24 - 14)}) scale(.75)">'
        + glyph_markup(doc, T, ICONS_24["arrow-up-right"], grid=24, stroke_w=2.2, gid="ag")
        + "</g>"
    )
    doc.add_css(
        f".sheen{{animation:sheen 13s ease-in-out {n(order * 2.1)}s infinite}}"
        f"@keyframes sheen{{0%{{transform:translateX(0)}}12%,100%{{transform:translateX({n(IMG_W + 260)}px)}}}}"
    )
    return doc.render(f'<g fill="none">{"".join(body)}</g>')


def register_all(register) -> None:
    for i, item in enumerate(WORK):
        register(f"work/{item['key']}")(lambda T, item=item, i=i: card(T, item, i))
