"""Build the Meridian README asset collection.

Usage:  python3 -I build.py OUT_DIR [--only hero,divider,...]

Writes OUT_DIR/dark/*.svg and OUT_DIR/light/*.svg (identical file names), plus
OUT_DIR/compact/*.svg: the narrow-viewport variants (dark panel only, shared by both schemes).
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kit import DARK, LIGHT, THEMES  # noqa: E402

REGISTRY: dict[str, callable] = {}


def register(name: str):
    def deco(fn):
        REGISTRY[name] = fn
        return fn

    return deco


def load_modules() -> None:
    import hero as _hero

    register("hero")(_hero.hero)
    register("hero-compact")(_hero.hero_compact)
    for modname in ("sections", "tech", "features", "work", "diagram", "footer"):
        try:
            mod = __import__(modname)
        except ModuleNotFoundError as exc:  # modules are added incrementally
            if exc.name != modname:
                raise
            continue
        mod.register_all(register)


def main(argv: list[str]) -> int:
    out = argv[1]
    only = None
    if "--only" in argv:
        only = set(argv[argv.index("--only") + 1].split(","))
    load_modules()
    total = 0
    written = 0
    for mode, T in THEMES.items():
        written = 0
        for name, fn in REGISTRY.items():
            if only and not any(name == o or name.startswith(o) for o in only):
                continue
            if name.endswith("-compact"):
                # narrow-viewport variants: a single dark panel, used for both colour schemes
                if mode != "dark":
                    continue
                path = os.path.join(out, "compact", name[: -len("-compact")] + ".svg")
            else:
                path = os.path.join(out, mode, name + ".svg")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            svg = fn(T)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(svg)
            total += len(svg.encode())
            written += 1
    print(f"wrote {written} assets x {len(THEMES)} themes, {total/1024:.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
