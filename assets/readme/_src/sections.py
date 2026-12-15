"""Structural assets: section headings, divider, stat cells, link pills, group labels."""
from __future__ import annotations

from emblem import mark
from kit import Doc, Theme, display, lin_grad, mono, n
from parts import ICONS_24, eyebrow_color, glyph_markup, panel, surface_defs

HEADINGS = [
    ("why", "01", "Why work with me", "Why work with me"),
    ("stack", "02", "Core Competencies & Tech Stack", "Core Competencies & Tech Stack"),
    ("focus", "03", "What I’m focused on right now", "What I'm focused on right now"),
    ("work", "04", "Selected work", "Selected work"),
    ("activity", "05", "GitHub Activity", "GitHub Activity"),
]

COMET = (
    ".comet{opacity:0;stroke-dasharray:70 930;animation:trace 14s linear infinite}"
    "@keyframes trace{0%{opacity:.8;stroke-dashoffset:0}100%{opacity:.8;stroke-dashoffset:-1000}}"
)


# --------------------------------------------------------------------- heading


def heading(T: Theme, idx: str, text: str, alt: str) -> str:
    f, m = display(600), mono(500)
    h, pad = 48.0, 14.0
    idx_w = m.width(idx, 11, 0.12)
    title_w = f.width(text, 20, -0.005)
    x_idx = pad + 24 + 12
    x_sep = x_idx + idx_w + 13
    x_title = x_sep + 14
    w = round(x_title + title_w + 24)
    doc = Doc(w, h, alt, f"Section heading {idx}: {alt}")
    surface_defs(doc, T, w, h)
    doc.add_def(lin_grad("cg", T.sig, 0, 0, w, 0, user=True))
    mdefs, mbody = mark(T, "mk", 24, pad, 12)
    doc.add_def(mdefs)
    body = (
        panel(w, h, h / 2)
        + f'<rect class="comet" x=".5" y=".5" width="{n(w - 1)}" height="{n(h - 1)}" rx="{n(h / 2 - .5)}" '
        f'pathLength="1000" stroke="url(#cg)" stroke-width="1.5" stroke-linecap="round"/>'
        + mbody
        + doc.text(m, idx, 11, x_idx, h / 2 + 11 * m.cap / 2, eyebrow_color(T), tracking=0.12)
        + f'<path d="M{n(x_sep)} 15V33" stroke="{T.line2}"/>'
        + doc.text(f, text, 20, x_title, h / 2 + 20 * f.cap / 2, T.text, tracking=-0.005)
    )
    doc.add_css(COMET)
    return doc.render(f'<g fill="none">{body}</g>')


# --------------------------------------------------------------------- divider

DIV_W, DIV_H = 840.0, 28.0
DIV_NODES = (300.0, 420.0, 540.0)


def divider(T: Theme) -> str:
    doc = Doc(DIV_W, DIV_H, "Section divider", "Decorative divider: a hairline with three nodes and a slow travelling light.")
    cy = DIV_H / 2
    col = T.text3 if T.mode == "dark" else T.line2
    doc.add_def(
        lin_grad(
            "fade",
            [(0, col), (0.18, col), (0.82, col), (1, col)],
            0,
            0,
            DIV_W,
            0,
            user=True,
            opacity=[0, 0.55, 0.55, 0],
        )
    )
    doc.add_def(
        '<linearGradient id="run" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="120" y2="0">'
        f'<stop offset="0" stop-color="{T.blue}" stop-opacity="0"/>'
        f'<stop offset=".6" stop-color="{T.teal}"/>'
        f'<stop offset="1" stop-color="{T.mint}"/></linearGradient>'
    )
    doc.add_def(lin_grad("sg", T.sig, 0, 0, 1, 1))
    nodes = []
    # head of the travelling light reaches node x at t = (x + 0 - (-120)) / speed
    cycle, travel = 10.0, DIV_W + 120
    speed = travel / cycle
    for i, x in enumerate(DIV_NODES):
        r = 4.0 if i == 1 else 3.0
        t = (x + 120) / speed
        nodes.append(
            f'<g transform="translate({n(x)} {n(cy)})">'
            f'<circle class="ping" style="animation-delay:{n(t)}s" r="{n(r + 2)}" stroke="url(#sg)" stroke-width="1.2"/>'
            f'<circle r="{n(r)}" stroke="url(#sg)" stroke-width="1.6"/></g>'
        )
    body = (
        f'<path d="M0 {n(cy)}H{n(DIV_NODES[0] - 10)}M{n(DIV_NODES[0] + 10)} {n(cy)}H{n(DIV_NODES[1] - 11)}'
        f'M{n(DIV_NODES[1] + 11)} {n(cy)}H{n(DIV_NODES[2] - 10)}M{n(DIV_NODES[2] + 10)} {n(cy)}H{n(DIV_W)}" stroke="url(#fade)"/>'
        f'<g class="run"><rect x="0" y="{n(cy - .75)}" width="120" height="1.5" rx=".75" fill="url(#run)"/></g>'
        + "".join(nodes)
    )
    doc.add_css(
        f".run{{opacity:0;animation:run {n(cycle)}s linear infinite}}"
        f"@keyframes run{{0%{{opacity:1;transform:translateX(-120px)}}100%{{opacity:1;transform:translateX({n(DIV_W)}px)}}}}"
        f".ping{{opacity:0;transform-box:fill-box;transform-origin:center;animation:ping {n(cycle)}s ease-out infinite}}"
        "@keyframes ping{0%{transform:scale(.7);opacity:.9}8%{transform:scale(1.9);opacity:0}100%{transform:scale(1.9);opacity:0}}"
    )
    return doc.render(f'<g fill="none">{body}</g>')


# ------------------------------------------------------------------------ stat

STATS = {
    "experience": dict(label="EXPERIENCE", value="6+", lines=["years shipping production", "frontend systems"], icon="calendar", alt="6+ years shipping production frontend systems"),
    "quality": dict(label="QUALITY", value="50%+", lines=["production bugs cut through", "architecture, testing and CI"], icon="shield", alt="Production bugs cut by 50%+ through better architecture, testing and CI discipline"),
    "reach": dict(label="REACH", value="3", lines=["regions served, remote-first:", "US, EU and APAC"], icon="globe", alt="Clients across three regions: the US, EU and APAC, remote-first"),
}


def stat(T: Theme, key: str, order: int = 0) -> str:
    s = STATS[key]
    w, h, r = 256.0, 148.0, 18.0
    f, f4, m = display(600), display(600), mono(500)
    doc = Doc(w, h, s["alt"], f"Key fact: {s['alt']}.")
    surface_defs(doc, T, w, h)
    val_w = f.width(s["value"], 46, -0.02)
    doc.add_def(lin_grad("vg", T.sig, 22, 0, 22 + max(val_w, 60), 0, user=True))
    doc.add_def(lin_grad("topline", T.sig, 0, 0, 1, 0))
    doc.add_def(f'<clipPath id="pc"><rect width="{n(w)}" height="{n(h)}" rx="{n(r)}"/></clipPath>')
    chip = 32.0
    gx, gy = w - 20 - chip, 20.0
    body = (
        panel(w, h, r)
        # top accent line, clipped to the panel's rounded top edge
        + f'<g clip-path="url(#pc)"><rect class="sweep" x="-60" y="0" width="60" height="2" fill="url(#topline)"/></g>'
        + doc.text(m, s["label"], 11, 22, 36, eyebrow_color(T), tracking=0.14)
        + f'<rect x="{n(gx + .5)}" y="{n(gy + .5)}" width="{n(chip - 1)}" height="{n(chip - 1)}" rx="10" fill="{T.raised}" stroke="{T.line}"/>'
        + f'<g transform="translate({n(gx + 6)} {n(gy + 6)}) scale(.8333)">'
        + glyph_markup(doc, T, ICONS_24[s["icon"]], grid=24, stroke_w=1.9, gid="ig")
        + "</g>"
        + doc.text(f, s["value"], 46, 20, 92, "none", tracking=-0.02, grad=(T.sig, 22, 22 + max(val_w, 60)))
    )
    for i, line in enumerate(s["lines"]):
        body += doc.text(f4, line, 13, 22, 114 + i * 18, T.text2)
    doc.add_css(
        f".sweep{{animation:sweep 9s ease-in-out {n(order * 1.6)}s infinite}}"
        f"@keyframes sweep{{0%{{transform:translateX(0)}}45%,100%{{transform:translateX({n(w + 60)}px)}}}}"
    )
    return doc.render(f'<g fill="none">{body}</g>')


# ------------------------------------------------------------------------ pills

PILLS = {
    "portfolio": dict(label="Portfolio", sub="bharathkumar.pro", glyph="globe", primary=True, alt="Portfolio: bharathkumar.pro"),
    "linkedin": dict(label="LinkedIn", sub="bharathkumarakkiraju", glyph="in", primary=False, alt="LinkedIn profile"),
    "x": dict(label="X / Twitter", sub="@BharathWebDev", glyph="x", primary=False, alt="X / Twitter: @BharathWebDev"),
    "all-projects": dict(label="View all projects", sub="bharathkumar.pro", glyph="folder", primary=True, alt="View all projects on the portfolio"),
}


def pill(T: Theme, key: str) -> str:
    p = PILLS[key]
    f, m = display(600), mono(500)
    w, h = 268.0, 56.0
    doc = Doc(w, h, p["alt"], f"Link button: {p['alt']}.")
    surface_defs(doc, T, w, h)
    doc.add_def(lin_grad("pg", T.sig, 0, 0, w, 0, user=True))
    chip = 36.0
    cx0, cy0 = 10.0, (h - chip) / 2
    if p["primary"]:
        base = (
            f'<rect x="0" y="0" width="{n(w)}" height="{n(h)}" rx="{n(h / 2)}" fill="url(#sf)"/>'
            f'<rect x="0" y="0" width="{n(w)}" height="{n(h)}" rx="{n(h / 2)}" fill="url(#pg)" fill-opacity="{".10" if T.mode == "dark" else ".08"}"/>'
            f'<rect x=".75" y=".75" width="{n(w - 1.5)}" height="{n(h - 1.5)}" rx="{n(h / 2 - .75)}" stroke="url(#pg)" stroke-width="1.5"/>'
        )
    else:
        base = panel(w, h, h / 2)
    glyph = p["glyph"]
    if glyph in ICONS_24:
        gl = (
            f'<g transform="translate({n(cx0 + 8)} {n(cy0 + 8)}) scale(.8333)">'
            + glyph_markup(doc, T, ICONS_24[glyph], grid=24, stroke_w=1.9, gid="ig")
            + "</g>"
        )
    elif glyph == "in":
        gl = doc.text(f, "in", 17, cx0 + chip / 2, cy0 + chip / 2 + 17 * f.cap / 2, T.text, anchor="middle", tracking=-0.01)
    else:  # x
        gl = (
            f'<g transform="translate({n(cx0 + 10)} {n(cy0 + 10)})"><path d="M2 2L14 14" stroke="{T.text}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M14 2L2 14" stroke="url(#pg)" stroke-width="2" stroke-linecap="round"/></g>'
        )
    arrow = (
        f'<g transform="translate({n(w - 40)} {n(h / 2 - 10)}) scale(.8333)">'
        + glyph_markup(doc, T, ICONS_24["arrow-up-right"], grid=24, stroke_w=1.9, gid="ag")
        + "</g>"
    )
    body = (
        base
        + f'<circle cx="{n(cx0 + chip / 2)}" cy="{n(cy0 + chip / 2)}" r="{n(chip / 2 - .5)}" fill="{T.raised}" stroke="{T.line}"/>'
        + gl
        + doc.text(f, p["label"], 15.5, 58, 25, T.text, tracking=-0.005)
        + doc.text(m, p["sub"], 11, 58, 42, T.text3, tracking=0.02)
        + arrow
    )
    return doc.render(f'<g fill="none">{body}</g>')


# ------------------------------------------------------------------ group label

GROUPS = {
    "languages": "Languages & Frameworks",
    "architecture": "Architecture, State & Testing",
    "tools": "Tools & DevOps",
}


def group(T: Theme, key: str) -> str:
    text = GROUPS[key]
    m = mono(500)
    label = text.upper()
    h = 32.0
    tw = m.width(label, 11, 0.14)
    w = round(30 + tw + 20)
    doc = Doc(w, h, text, f"Tech stack group: {text}.")
    surface_defs(doc, T, w, h)
    doc.add_def(lin_grad("dg", T.sig, 0, 0, 1, 1))
    body = (
        panel(w, h, h / 2)
        + f'<circle class="blink" cx="17" cy="{n(h / 2)}" r="3.2" fill="url(#dg)"/>'
        + doc.text(m, label, 11, 29, h / 2 + 11 * m.cap / 2, T.text2, tracking=0.14)
    )
    doc.add_css(".blink{animation:blink 4.5s ease-in-out infinite}@keyframes blink{0%,100%{opacity:1}50%{opacity:.35}}")
    return doc.render(f'<g fill="none">{body}</g>')


# -------------------------------------------------------------------- register


def register_all(register) -> None:
    for key, idx, text, alt in HEADINGS:
        register(f"heading-{key}")(lambda T, idx=idx, text=text, alt=alt: heading(T, idx, text, alt))
    register("divider")(divider)
    for i, key in enumerate(STATS):
        register(f"stat-{key}")(lambda T, key=key, i=i: stat(T, key, i))
    for key in PILLS:
        register(f"pill-{key}")(lambda T, key=key: pill(T, key))
    for key in GROUPS:
        register(f"group-{key}")(lambda T, key=key: group(T, key))
