"""One-off helper: derive the small WebP previews used by the 'Selected work' cards.

Reads the cover screenshots from the portfolio project (public/images/projects/<slug>/<name>-1200.jpg)
and writes 776px-wide WebPs to ./previews. The WebPs are committed, and the build step only needs
./previews, so this script (and the portfolio checkout) is only required to refresh the screenshots.

usage: python3 -I prep_previews.py /path/to/framer-portfolio/public/images/projects
"""
import os
import sys

from PIL import Image

# preview key -> (portfolio slug, light cover, dark cover or None)
COVERS = {
    "meal-pilot": ("meal-pilot", "planner", None),
    "roster": ("roster-member-directory", "directory", None),
    "embryology-kpi": ("fertilization-dashboard", "overview", "overview-dark"),
    "nuxtlens": ("nuxtlens-article-dashboard", "feed", None),
    "expense-tracker": ("smart-expense-tracker", "overview", "overview-dark"),
    "expert-resumes": ("expert-resumes", "builder", None),
}

WIDTH, QUALITY = 776, 68


def main(src: str) -> None:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "previews")
    os.makedirs(out, exist_ok=True)
    for key, (slug, light, dark) in COVERS.items():
        for mode, name in (("light", light), ("dark", dark or light)):
            im = Image.open(os.path.join(src, slug, f"{name}-1200.jpg")).convert("RGB")
            im = im.resize((WIDTH, round(WIDTH * im.height / im.width)), Image.LANCZOS)
            dest = os.path.join(out, f"{key}-{mode}.webp")
            im.save(dest, "WEBP", quality=QUALITY, method=6)
            print(dest, os.path.getsize(dest) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])
