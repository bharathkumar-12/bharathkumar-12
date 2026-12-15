"""Closing card: availability + call to action."""
from __future__ import annotations

from emblem import mark
from kit import Doc, Theme, display, lin_grad, mono, n, rad_grad
from parts import eyebrow_color

LINE1 = "Open to remote frontend contracts"
LINE2 = "& full-time roles"
SUB = "Reach out via LinkedIn or check out my portfolio"
ALT = "Open to remote frontend contracts and full-time roles. Reach out via LinkedIn or check out my portfolio."


def footer(T: Theme) -> str:
    W, H = 440.0, 204.0
    f, m = display(600), mono(500)
    doc = Doc(W, H, "Open to remote frontend contracts & full-time roles", ALT)
    cx = W / 2
    if T.mode == "dark":
        doc.add_def(lin_grad("bg", [(0, "#131923"), (0.55, "#0D1118"), (1, "#0A0C10")], 0, 0, 1, 1))
        doc.add_def(lin_grad("edge", [(0, "#3B475C"), (0.5, "#232A37"), (1, "#1A202B")], 0, 0, 1, 1))
    else:
        doc.add_def(lin_grad("bg", [(0, "#FFFFFF"), (0.6, "#F4F7FB"), (1, "#E9EFF7")], 0, 0, 1, 1))
        doc.add_def(lin_grad("edge", [(0, "#BAC6D8"), (0.5, "#D6DDE8"), (1, "#C9D3E2")], 0, 0, 1, 1))
    doc.add_def(rad_grad("ga", [(0, T.blue, T.glow_a), (1, T.blue, 0)], 0.5, 0.5, 0.5))
    doc.add_def(rad_grad("gb", [(0, T.mint, T.glow_b), (1, T.mint, 0)], 0.5, 0.5, 0.5))
    doc.add_def(
        f'<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="12" cy="12" r=".9" fill="{T.text3}" fill-opacity="{n(T.grid)}"/></pattern>'
    )
    doc.add_def(f'<clipPath id="pc"><rect width="{n(W)}" height="{n(H)}" rx="26"/></clipPath>')
    doc.add_def(lin_grad("cg", T.sig, 0, 0, W, 0, user=True))
    w2 = f.width(LINE2, 25, -0.01)
    eyebrow = "OPEN TO WORK"
    ew = m.width(eyebrow, 11.5, 0.18)
    mdefs, mbody = mark(T, "mk", 22, cx - ew / 2 - 22 - 12, 31)
    doc.add_def(mdefs)
    row_y = 42.0
    dot_x = cx + ew / 2 + 18
    body = (
        f'<g clip-path="url(#pc)"><rect width="{n(W)}" height="{n(H)}" fill="url(#bg)"/>'
        f'<rect width="{n(W)}" height="{n(H)}" fill="url(#dots)"/>'
        f'<g class="drift1"><ellipse cx="{n(cx)}" cy="{n(H + 30)}" rx="300" ry="150" fill="url(#ga)"/></g>'
        f'<g class="drift2"><ellipse cx="{n(W - 40)}" cy="-10" rx="220" ry="120" fill="url(#gb)"/></g></g>'
        f'<rect x=".5" y=".5" width="{n(W - 1)}" height="{n(H - 1)}" rx="25.5" stroke="url(#edge)"/>'
        f'<rect class="comet" x=".5" y=".5" width="{n(W - 1)}" height="{n(H - 1)}" rx="25.5" pathLength="1000" '
        f'stroke="url(#cg)" stroke-width="2" stroke-linecap="round"/>'
        + mbody
        + doc.text(m, eyebrow, 11.5, cx - ew / 2, row_y, eyebrow_color(T), tracking=0.18)
        + f'<circle class="halo" cx="{n(dot_x)}" cy="{n(row_y - 4)}" r="3.6" fill="none" stroke="{T.mint}" stroke-width="1.4"/>'
        + f'<circle cx="{n(dot_x)}" cy="{n(row_y - 4)}" r="3.6" fill="{T.mint}"/>'
        + doc.text(f, LINE1, 25, cx, 94, T.text, anchor="middle", tracking=-0.015)
        + doc.text(f, LINE2, 25, cx, 126, "none", anchor="middle", tracking=-0.01, grad=(T.sig, cx - w2 / 2, cx + w2 / 2))
        + doc.text(f, SUB, 13.5, cx, 168, T.text2, anchor="middle")
    )
    doc.add_css(
        ".comet{opacity:0;stroke-dasharray:90 910;animation:trace 18s linear infinite}"
        "@keyframes trace{0%{opacity:.85;stroke-dashoffset:0}100%{opacity:.85;stroke-dashoffset:-1000}}"
        ".drift1{animation:d1 30s ease-in-out infinite alternate}.drift2{animation:d2 36s ease-in-out infinite alternate}"
        "@keyframes d1{to{transform:translate(-30px,-14px)}}@keyframes d2{to{transform:translate(-22px,16px)}}"
        ".halo{opacity:0;transform-box:fill-box;transform-origin:center;animation:halo 2.6s ease-out infinite}"
        "@keyframes halo{0%{transform:scale(1);opacity:.7}70%{transform:scale(3);opacity:0}100%{transform:scale(3);opacity:0}}"
    )
    return doc.render(f'<g fill="none">{body}</g>')


def register_all(register) -> None:
    register("footer")(footer)
