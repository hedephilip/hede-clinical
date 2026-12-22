"""Draw the app icons for the installable site (PWA).

Three PNGs, all the same mark: a green field with a white H built from
geometry, so the icon has no font dependency and re-renders identically.
  site/icons/icon-192.png          any
  site/icons/icon-512.png          any
  site/icons/icon-maskable-512.png maskable (art inside the 80% safe zone)
  site/icons/apple-touch-icon.png  180, full bleed
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "icons"

GREEN = (26, 107, 71, 255)  # --accent #1a6b47


def mark(size: int, inset: float, rounded: bool, bleed: bool) -> Image.Image:
    scale = 4
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if bleed:
        d.rectangle([0, 0, s, s], fill=GREEN)
    else:
        r = int(s * 0.22)
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=r, fill=GREEN)

    # The H sits inside a square of side `side`, centred.
    side = s * inset
    x0 = (s - side) / 2
    y0 = (s - side) / 2
    bar = side * 0.20
    cross = side * 0.19
    cy = y0 + side / 2
    left = x0
    right = x0 + side - bar
    corner = bar * 0.34
    for bx in (left, right):
        d.rounded_rectangle([bx, y0, bx + bar, y0 + side], radius=corner, fill="white")
    d.rectangle([left + bar * 0.5, cy - cross / 2, right + bar * 0.5, cy + cross / 2], fill="white")
    return img.resize((size, size), Image.LANCZOS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = {
        "icon-192.png": mark(192, 0.70, True, False),
        "icon-512.png": mark(512, 0.70, True, False),
        "icon-maskable-512.png": mark(512, 0.52, False, True),
        "apple-touch-icon.png": mark(180, 0.62, False, True),
    }
    for name, img in jobs.items():
        img.save(OUT / name, "PNG", optimize=True)
    print("icons:", ", ".join(f"{n} {i.size[0]}px" for n, i in jobs.items()))


if __name__ == "__main__":
    main()
