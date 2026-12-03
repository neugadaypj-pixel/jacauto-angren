"""SVG-спрайт вместо Font Awesome.

  python3 tools/icons.py sprite <папка svgs из @fortawesome/fontawesome-free>
      — пересобрать images/icons.svg (нужно только при добавлении новой иконки в ICONS);
  convert_html(text) — замена <i class="fas fa-x"></i> на <svg><use/></svg>,
      вызывается из build_site.py для всех HTML-страниц.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPRITE = "/images/icons.svg"

# имя на сайте -> (набор, файл в Font Awesome 6)
ICONS = {
    "home": ("solid", "house"), "car": ("solid", "car"), "building": ("solid", "building"),
    "tools": ("solid", "screwdriver-wrench"), "envelope": ("solid", "envelope"),
    "phone-alt": ("solid", "phone"), "arrow-right": ("solid", "arrow-right"),
    "arrow-left": ("solid", "arrow-left"), "award": ("solid", "award"), "car-side": ("solid", "car-side"),
    "chevron-left": ("solid", "chevron-left"), "chevron-right": ("solid", "chevron-right"),
    "chevron-up": ("solid", "chevron-up"), "check-circle": ("solid", "circle-check"),
    "clock": ("solid", "clock"), "credit-card": ("solid", "credit-card"), "handshake": ("solid", "handshake"),
    "map-marker-alt": ("solid", "location-dot"), "paper-plane": ("solid", "paper-plane"),
    "road": ("solid", "road"), "shield-alt": ("solid", "shield-halved"), "spinner": ("solid", "spinner"),
    "wrench": ("solid", "wrench"), "truck": ("solid", "truck"),
    "telegram-plane": ("brands", "telegram"), "instagram": ("brands", "instagram"),
    "whatsapp": ("brands", "whatsapp"),
}

I_RE = re.compile(r'<i class="fa[sb] fa-([a-z0-9-]+)"></i>')


def svg(name):
    if name not in ICONS:
        raise SystemExit(f"иконка {name} не в спрайте — добавьте в tools/icons.py и пересоберите")
    return f'<svg class="ico" aria-hidden="true"><use href="{SPRITE}#{name}"/></svg>'


def convert_html(text):
    return I_RE.sub(lambda m: svg(m.group(1)), text)


def build_sprite(svgs_dir):
    parts = []
    for name, (kind, file) in ICONS.items():
        src = (Path(svgs_dir) / kind / f"{file}.svg").read_text()
        vb = re.search(r'viewBox="([^"]+)"', src).group(1)
        paths = "".join(re.findall(r"<path[^>]*/>", src))
        paths = re.sub(r"\s*fill=\"[^\"]*\"", "", paths)
        parts.append(f'<symbol id="{name}" viewBox="{vb}">{paths}</symbol>')
    out = ROOT / "images" / "icons.svg"
    out.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg">'
        "<!-- Font Awesome Free 6.5.1, CC BY 4.0, https://fontawesome.com/license/free -->"
        + "".join(parts) + "</svg>\n",
        encoding="utf-8",
    )
    print(f"{out}: {len(parts)} иконок, {out.stat().st_size // 1024} КБ")


if __name__ == "__main__" and len(sys.argv) == 3 and sys.argv[1] == "sprite":
    build_sprite(sys.argv[2])
