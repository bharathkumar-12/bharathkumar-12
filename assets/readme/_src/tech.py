"""Animated technology tiles: 20 original monoline glyphs on a 32 grid.

Each glyph is a simplified abstraction of the tool's core idea (a chevron for
Vue, two peaks for Nuxt, an orbit for React ...), drawn in the Meridian icon
language: round caps, one accent element per tile, signal-gradient accent.
"""
from __future__ import annotations

from kit import Doc, Theme, display, mono, n
from parts import GLYPH_CSS, SHIMMER_CSS, glyph_markup, surface_defs, panel

# key -> (label, alt text, elements)   element = (shape, accent)
TILES: dict[str, tuple[str, str, list[tuple[str, int]] | str]] = {
    # ---- languages & frameworks ---------------------------------------
    "javascript": ("JavaScript", "JavaScript", "text:JS"),
    "typescript": ("TypeScript", "TypeScript", "text:TS"),
    "vue": ("Vue.js", "Vue.js", [("M4.5 7.5L16 26.5L27.5 7.5", 0), ("M10.2 7.5L16 17.2L21.8 7.5", 1)]),
    "nuxt": (
        "Nuxt",
        "Nuxt",
        [("M12.8 26L20.6 9L29 26Z", 0), ("M3 26L9.4 14.2L15.8 26", 1)],
    ),
    "react": (
        "React",
        "React",
        [("e 16,16,12.4,4.8", 0), ("e 16,16,12.4,4.8,60", 0), ("e 16,16,12.4,4.8,120", 0), ("c 16,16,2", 1)],
    ),
    "tailwind": (
        "Tailwind CSS",
        "Tailwind CSS",
        [
            ("M4.5 13.5C6.5 8.5 11 7.5 14.2 10.2C17.4 12.9 20.4 12.6 22.2 10.4", 0),
            ("M9.8 23C11.8 18 16.3 17 19.5 19.7C22.7 22.4 25.7 22.1 27.5 19.9", 1),
        ],
    ),
    "html": (
        "HTML5",
        "HTML5",
        [("M11 9L4 16L11 23", 0), ("M21 9L28 16L21 23", 0), ("M18.2 7L13.8 25", 1)],
    ),
    "css": (
        "CSS3",
        "CSS3",
        [
            ("M12 5C9 5 8 6.6 8 9.2V13C8 14.8 7 16 5 16C7 16 8 17.2 8 19V22.8C8 25.4 9 27 12 27", 0),
            ("M20 5C23 5 24 6.6 24 9.2V13C24 14.8 25 16 27 16C25 16 24 17.2 24 19V22.8C24 25.4 23 27 20 27", 0),
            ("c 16,16,1.7", 1),
        ],
    ),
    # ---- architecture, state & testing ----------------------------------
    "pinia": (
        "Pinia",
        "Pinia",
        [
            ("e 16,19.8,7.6,8.4", 0),
            ("M16 11.4V4.6M16 11.4C15 8.2 13.2 6 10.6 5M16 11.4C17 8.2 18.8 6 21.4 5", 0),
            ("M16 14.8L19.8 19.8L16 24.8L12.2 19.8Z", 1),
        ],
    ),
    "jest": (
        "Jest",
        "Jest",
        [
            ("M12.8 4.5H19.2", 0),
            ("M14 4.5V12.2L7.4 23.8C6.4 25.6 7.5 27.5 9.6 27.5H22.4C24.5 27.5 25.6 25.6 24.6 23.8L18 12.2V4.5", 0),
            ("M10.2 21H21.8", 1),
            ("c 15,16.6,1", 1),
        ],
    ),
    "cypress": (
        "Cypress",
        "Cypress",
        [("r 4,6,24,20,4", 0), ("M4 11.5H28", 0), ("M11 19.2L14.6 22.6L21.4 15.6", 1)],
    ),
    "vuetify": (
        "Vuetify",
        "Vuetify",
        [
            ("M16 4.5L28 11L16 17.5L4 11Z", 1),
            ("M4 16.2L16 22.7L28 16.2", 0),
            ("M4 21.4L16 27.9L28 21.4", 0),
        ],
    ),
    "storybook": (
        "Storybook",
        "Storybook",
        [("r 6,4.5,20,23,3.5", 0), ("M11.2 4.5V27.5", 0), ("M18 4.5V13.2L20.7 11.1L23.4 13.2V4.5", 1)],
    ),
    # ---- tools & devops ---------------------------------------------------
    "git": (
        "Git",
        "Git",
        [
            ("c 9,6.5,2.7", 0),
            ("c 9,25.5,2.7", 0),
            ("M9 9.2V22.8", 0),
            ("M9 18.5C9 14.5 12.4 14.2 16 14.2H20.3", 1),
            ("c 23,14.2,2.7", 1),
        ],
    ),
    "github": (
        "GitHub",
        "GitHub",
        [
            ("c 8,7,2.7", 0),
            ("c 8,25,2.7", 0),
            ("M8 9.7V22.3", 0),
            ("c 24,25,2.7", 1),
            ("M24 22.3V13.5C24 11.8 23.2 11 21.5 11H15", 1),
            ("M18 8L15 11L18 14", 1),
        ],
    ),
    "vite": (
        "Vite",
        "Vite",
        [("M18.6 3.5L7 18.2H15L13 28.5L25 13.2H17Z", 0), ("c 26,6.5,1.6", 1)],
    ),
    "webpack": (
        "Webpack",
        "Webpack",
        [
            ("M16 3.5L27.5 10V22L16 28.5L4.5 22V10Z", 0),
            ("M16 18.7V28.5M13.7 14.7L4.5 10M18.3 14.7L27.5 10", 0),
            ("c 16,16,2.7", 1),
        ],
    ),
    "postman": (
        "Postman",
        "Postman",
        [("M4 15.6L28 5L22 27L15.4 19.6Z", 0), ("M15.4 19.6L28 5", 1)],
    ),
    "figma": (
        "Figma",
        "Figma",
        [("M16 4L24 14L19.4 28H12.6L8 14Z", 0), ("M16 4V15", 0), ("c 16,18.6,2.3", 1)],
    ),
    "actions": (
        "Actions",
        "GitHub Actions",
        [
            ("M25.4 11.2A10.2 10.2 0 1 0 26.2 17.2", 0),
            ("M26.4 5.8V11.4H20.8", 0),
            ("M13.6 11.6L21 16L13.6 20.4Z", 1),
        ],
    ),
}

ORDER = [
    "javascript", "typescript", "vue", "nuxt", "react", "tailwind", "html", "css",
    "pinia", "jest", "cypress", "vuetify", "storybook",
    "git", "github", "vite", "webpack", "postman", "figma", "actions",
]

CELL_W, CELL_H = 96.0, 110.0
TILE = 72.0


def tile(T: Theme, key: str) -> str:
    label, alt, elements = TILES[key]
    idx = ORDER.index(key)
    doc = Doc(CELL_W, CELL_H, alt, f"Technology: {alt}.")
    surface_defs(doc, T, TILE, TILE)
    m = mono(500)
    x0 = (CELL_W - TILE) / 2
    # glyph box: 48px centred in the tile
    gx, gy, scale = x0 + 12, 12, 1.5
    if isinstance(elements, str):
        text = elements.split(":", 1)[1]
        f = display(600)
        doc.add_def(
            f'<linearGradient id="ig" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="32" y2="32">'
            + "".join(f'<stop offset="{n(o)}" stop-color="{c}"/>' for o, c in T.sig)
            + "</linearGradient>"
        )
        g = (
            '<g class="dr2">' + doc.text(f, text, 17.5, 16, 21.2, T.text, anchor="middle", tracking=-0.02) + "</g>"
            + f'<path class="dr sh" pathLength="1" style="animation-delay:.35s" d="M9.6 25.6H22.4" stroke="url(#ig)" stroke-width="1.8" stroke-linecap="round"/>'
        )
    else:
        g = glyph_markup(
            doc,
            T,
            elements,
            grid=32,
            stroke_w=1.7,
            gid="ig",
            draw=True,
            delay=0.1,
            shimmer=True,
        )
    body = (
        f'<g transform="translate({n(x0)} 0)">{panel(TILE, TILE, 20)}</g>'
        f'<g transform="translate({n(gx)} {n(gy)}) scale({n(scale)})">{g}</g>'
        + doc.text(m, label, 11, CELL_W / 2, 98, T.text2, anchor="middle", tracking=0.02)
    )
    doc.add_css(
        GLYPH_CSS
        + SHIMMER_CSS.replace("shine 7s ease-in-out infinite", f"shine 7s ease-in-out {n((idx % 8) * 0.55)}s infinite")
        + ".dr2{animation:rise .8s cubic-bezier(.2,.7,.2,1) backwards}@keyframes rise{from{opacity:0;transform:translateY(3px)}}"
    )
    return doc.render(f'<g fill="none">{body}</g>')


def register_all(register) -> None:
    for key in ORDER:
        register(f"tech/{key}")(lambda T, key=key: tile(T, key))
