"""Compose the profile README from the generated assets.

usage: python3 -I compose_readme.py ASSET_ROOT OUT_README

ASSET_ROOT contains dark/ and light/; paths in the README are written as
assets/readme/<theme>/<name>.svg
"""
import os
import re
import sys
from html import escape

ASSET_ROOT, OUT = sys.argv[1], sys.argv[2]
BASE = "assets/readme"
COMPACT_MQ = "(max-width: 1000px)"


def size(name):
    with open(os.path.join(ASSET_ROOT, "light", name + ".svg"), encoding="utf-8") as fh:
        head = fh.read(400)
    w = re.search(r'width="([\d.]+)"', head).group(1)
    h = re.search(r'height="([\d.]+)"', head).group(1)
    return int(float(w)), int(float(h))


def a(text):
    return escape(text, quote=True)


def pic(name, alt, compact=None, fluid=False, indent="    "):
    """Theme-aware <picture>. `compact` swaps in a narrow-screen variant."""
    w, h = size(name)
    src = []
    if compact:
        # Narrow viewports get one dark panel for both colour schemes. The media query is deliberately width-only:
        # GitHub wraps <picture> in <themed-picture>, which rewrites colour-scheme queries, and a query that mixes
        # colour scheme and width could be mis-evaluated on desktop.
        src.append(f'<source media="{COMPACT_MQ}" srcset="{BASE}/compact/{compact}.svg">')
    src.append(f'<source media="(prefers-color-scheme: dark)" srcset="{BASE}/dark/{name}.svg">')
    # width only: with an explicit height an SVG letterboxes (blank bands) once the column is narrower than the image
    dim = 'width="100%"' if fluid else f'width="{w}"'
    img = f'<img src="{BASE}/light/{name}.svg" alt="{a(alt)}" {dim}>'
    inner = "\n".join(f"{indent}  {s}" for s in src + [img])
    return f"{indent}<picture>\n{inner}\n{indent}</picture>"


def link(href, picture, indent="  "):
    return f'{indent}<a href="{href}">\n{picture}\n{indent}</a>'


GH = "https://github.com/bharathkumar-12/"
LINKEDIN = "https://www.linkedin.com/in/bharathkumarakkiraju/"
PORTFOLIO = "https://bharathkumar.pro"
X = "https://x.com/BharathWebDev"

out = []
add = out.append

# ------------------------------------------------------------------ hero --
add(
    "<!--\n"
    '  Visual theme "Meridian": custom SVG assets in assets/readme/ (dark/ and light/ variants).\n'
    "  Design notes, asset catalogue and regeneration steps: assets/readme/DESIGN.md\n"
    "-->\n"
)
add('<div align="center">\n')
add(
    '<p align="center">\n'
    + pic(
        "hero",
        "Bharath Kumar — Senior Frontend Engineer · 6+ Years · Remote-First · US / EU / APAC. "
        "Vue.js & Nuxt.js Specialist. Building for Global Product Teams. "
        "Open to remote frontend contracts & full-time roles.",
        compact="hero",
        fluid=True,
        indent="  ",
    )
    + "\n</p>\n"
)
add(
    "<p align=\"center\">\n"
    "Building scalable, high-performance web applications for global clients.\n"
    "Specialized in <b>Vue.js &amp; Nuxt.js</b>, with a track record of measurable impact:\n"
    "<b>Core Web Vitals improved</b>, <b>production bugs cut 50%+</b>, and <b>multi-tenant SSR architectures</b> serving thousands of users reliably.\n"
    "</p>\n"
)
add(
    '<p align="center">\n'
    + link(PORTFOLIO, pic("pill-portfolio", "Portfolio: bharathkumar.pro", indent="    "))
    + "\n"
    + link(LINKEDIN, pic("pill-linkedin", "LinkedIn", indent="    "))
    + "\n"
    + link(X, pic("pill-x", "X / Twitter: @BharathWebDev", indent="    "))
    + "\n</p>\n"
)
add(
    '<p align="center">\n'
    + pic("stat-experience", "6+ years shipping production frontend systems", indent="  ")
    + "\n"
    + pic("stat-quality", "Production bugs cut by 50%+ through better architecture, testing and CI discipline", indent="  ")
    + "\n"
    + pic("stat-reach", "Clients across three regions: the US, EU and APAC; remote-first", indent="  ")
    + "\n</p>\n"
)
add("</div>\n")

DIVIDER = '<p align="center">\n' + pic("divider", "", fluid=True, indent="  ") + "\n</p>\n"


def heading(key, text):
    return f'<h3 align="center">\n{pic("heading-" + key, text, indent="  ")}\n</h3>\n'


def cards(items):
    body = "\n".join(pic(name, alt, indent="  ") for name, alt in items)
    return f'<p align="center">\n{body}\n</p>\n'


# ----------------------------------------------------------------- why ----
add(DIVIDER)
add(heading("why", "Why work with me"))
WHY = [
    ("why-global-delivery", "6+ years shipping production frontend systems for clients across the US, EU, and APAC"),
    ("why-vue-nuxt", "Deep specialization in Vue.js & Nuxt.js, with hands-on experience across React ecosystems too"),
    ("why-core-web-vitals", "Proven ability to improve Core Web Vitals (LCP, CLS, INP) on real, high-traffic applications"),
    ("why-fewer-bugs", "Cut production bugs by 50%+ through better architecture, testing, and CI discipline"),
    ("why-multi-tenant-ssr", "Designed and shipped multi-tenant SSR systems serving thousands of users reliably"),
    ("why-end-to-end", "Comfortable owning features end-to-end — from Figma handoff to deployment and monitoring"),
]
add(cards(WHY))

# --------------------------------------------------------------- stack ----
add(DIVIDER)
add(heading("stack", "Core Competencies & Tech Stack"))
GROUPS = [
    ("languages", "Languages & Frameworks", ["javascript", "typescript", "vue", "nuxt", "react", "tailwind", "html", "css"]),
    ("architecture", "Architecture, State & Testing", ["pinia", "jest", "cypress", "vuetify", "storybook"]),
    ("tools", "Tools & DevOps", ["git", "github", "vite", "webpack", "postman", "figma", "actions"]),
]
ALT_TECH = {
    "javascript": "JavaScript", "typescript": "TypeScript", "vue": "Vue.js", "nuxt": "Nuxt", "react": "React",
    "tailwind": "Tailwind CSS", "html": "HTML5", "css": "CSS3", "pinia": "Pinia", "jest": "Jest", "cypress": "Cypress",
    "vuetify": "Vuetify", "storybook": "Storybook", "git": "Git", "github": "GitHub", "vite": "Vite",
    "webpack": "Webpack", "postman": "Postman", "figma": "Figma", "actions": "GitHub Actions",
}
for gkey, gtext, techs in GROUPS:
    add(f'<h4 align="center">\n{pic("group-" + gkey, gtext, indent="  ")}\n</h4>\n')
    tiles = "\n".join(pic(f"tech/{t}", ALT_TECH[t], indent="  ") for t in techs)
    add(f'<p align="center">\n{tiles}\n</p>\n')
add(
    '<p align="center">\n'
    + pic(
        "diagram",
        "Delivery map showing end-to-end ownership in five stages: Handoff (Figma, Storybook), Build (Vue.js, Nuxt.js, Vite, Webpack), "
        "Verify (Jest, Cypress, Postman), Ship (Git, GitHub, GitHub Actions) and Monitor (Core Web Vitals: LCP, CLS, INP).",
        compact="diagram",
        fluid=True,
        indent="  ",
    )
    + "\n</p>\n"
)

# --------------------------------------------------------------- focus ----
add(DIVIDER)
add(heading("focus", "What I'm focused on right now"))
FOCUS = [
    ("focus-ssr-performance", "Pushing SSR performance further — LCP under 1.5s, zero layout shift, real Core Web Vitals wins"),
    ("focus-open-source-tooling", "Building open-source tooling around Nuxt 3 multi-tenant architecture"),
    ("focus-ai-workflows", "Integrating AI workflows into frontend systems that actually ship to production"),
    ("focus-remote-contracts", "Taking on remote contracts with US/EU product teams where ownership matters"),
]
add(cards(FOCUS))

# ---------------------------------------------------------------- work ----
add(DIVIDER)
add(heading("work", "Selected work"))
add('<p align="center">\nA few projects from my portfolio. Each card links to its repository.\n</p>\n')
WORK = [
    ("meal-pilot", "MealPilot", "Weekly meal planner with a grounded assistant", "Nuxt 3, Vue 3, TypeScript, Tailwind CSS 4", "MealPilot"),
    ("roster", "Roster", "Member directory with real sign-in", "Nuxt 3, TypeScript, PostgreSQL, Pinia", "nuxt3-postgres-auth"),
    ("embryology-kpi", "Embryology KPI Dashboard", "Lab quality indicators with control charts and actions", "Vue 3, Pinia, Chart.js, Tailwind CSS 3", "Dynamic-Dashboard"),
    ("nuxtlens", "NuxtLens", "Editorial dashboard for a small publication", "Nuxt 3, Vue 3, TypeScript, Pinia", "nuxt3-article-dashboard"),
    ("expense-tracker", "Smart Expense Tracker", "Type “Lunch 250 yesterday” and it becomes a transaction", "Vue 3, Pinia, Vue Router, Tailwind CSS 3", "Expense-Tracker"),
    ("expert-resumes", "Expert Resumes", "Resume builder with live preview, review checks and job match", "Nuxt 3, Vue 3, Pinia, Tailwind CSS 3", "expert-resumes"),
]
wl = []
for key, name, tag, tech, repo in WORK:
    wl.append(link(GH + repo, pic("work/" + key, f"{name}: {tag}. Stack: {tech}. Opens the {repo} repository.", indent="    ")))
add('<p align="center">\n' + "\n".join(wl) + "\n</p>\n")
add('<p align="center">\n' + link(PORTFOLIO, pic("pill-all-projects", "View all projects on the portfolio", indent="    ")) + "\n</p>\n")

# ------------------------------------------------------------ activity ----
add(DIVIDER)
add(heading("activity", "GitHub Activity"))

def widget(dark_url, light_url, alt, extra=""):
    return (
        "  <picture>\n"
        f'    <source media="(prefers-color-scheme: dark)" srcset="{dark_url}">\n'
        f'    <img src="{light_url}" alt="{a(alt)}"{extra}>\n'
        "  </picture>"
    )

U = "bharathkumar-12"
act_dark = (f"https://github-readme-activity-graph.vercel.app/graph?username={U}&theme=tokyo-night&hide_border=true"
            "&bg_color=10141B&color=00DC82&line=00DC82&point=ffffff")
act_light = (f"https://github-readme-activity-graph.vercel.app/graph?username={U}&hide_border=true"
             "&bg_color=F7F9FC&color=3A455A&line=195FBE&point=00704A")
stats_dark = (f"https://github-readme-stats.vercel.app/api?username={U}&show_icons=true&theme=tokyonight&hide_border=false"
              "&border_color=232A37&border_radius=14&bg_color=10141B&title_color=00DC82&icon_color=00DC82&text_color=B4BAC8")
stats_light = (f"https://github-readme-stats.vercel.app/api?username={U}&show_icons=true&hide_border=false"
               "&border_color=D6DDE8&border_radius=14&bg_color=F7F9FC&title_color=195FBE&icon_color=00875A&text_color=3A455A")
streak_dark = (f"https://streak-stats.demolab.com/?user={U}&theme=tokyonight&border_radius=14&background=10141B&border=232A37"
               "&stroke=232A37&ring=00DC82&fire=00DC82&currStreakNum=EFF0F3&sideNums=EFF0F3&currStreakLabel=00DC82&sideLabels=B4BAC8&dates=8E95A8")
streak_light = (f"https://streak-stats.demolab.com/?user={U}&border_radius=14&background=F7F9FC&border=D6DDE8"
                "&stroke=D6DDE8&ring=00875A&fire=195FBE&currStreakNum=0F1522&sideNums=0F1522&currStreakLabel=00704A&sideLabels=3A455A&dates=586379")

add(
    '<p align="center">\n'
    '  <a href="https://github.com/ashutosh00710/github-readme-activity-graph">\n'
    + widget(act_dark.replace("&", "&amp;"), act_light.replace("&", "&amp;"), "GitHub contribution activity graph", ' width="100%"')
    + "\n  </a>\n</p>\n"
)
add(
    '<p align="center">\n'
    + widget(stats_dark.replace("&", "&amp;"), stats_light.replace("&", "&amp;"), "GitHub stats", ' height="165"')
    + "\n"
    + widget(streak_dark.replace("&", "&amp;"), streak_light.replace("&", "&amp;"), "GitHub streak stats", ' height="165"')
    + "\n</p>\n"
)
# lowlighter/metrics: .github/workflows/metrics.yml commits github-metrics.svg to main (needs the METRICS_TOKEN secret).
# Referenced by absolute URL because the file only exists after the workflow's first run.
metrics_url = f"https://raw.githubusercontent.com/{U}/{U}/main/github-metrics.svg"
add(
    '<p align="center">\n'
    f'  <img src="{metrics_url}" alt="GitHub metrics: contribution calendar, most used languages, activity and coding habits" width="100%">\n'
    "</p>\n"
)

# -------------------------------------------------------------- footer ----
add(DIVIDER)
add(
    '<p align="center">\n'
    + pic("footer", "Open to remote frontend contracts & full-time roles — reach out via LinkedIn or check out my portfolio", indent="  ")
    + "\n</p>\n"
)
add(
    '<p align="center">\n'
    + link(LINKEDIN, pic("pill-linkedin", "LinkedIn", indent="    "))
    + "\n"
    + link(PORTFOLIO, pic("pill-portfolio", "Portfolio: bharathkumar.pro", indent="    "))
    + "\n</p>\n"
)
counter_dark = "https://komarev.com/ghpvc/?username=bharathkumar-12&amp;color=00DC82&amp;style=flat-square&amp;label=Profile+Views"
counter_light = "https://komarev.com/ghpvc/?username=bharathkumar-12&amp;color=00875A&amp;style=flat-square&amp;label=Profile+Views"
add('<p align="center">\n' + widget(counter_dark, counter_light, "Profile views") + "\n</p>\n")

text = "\n".join(out)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(text)
print("README bytes:", len(text.encode()))
