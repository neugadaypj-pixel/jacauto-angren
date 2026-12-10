"""Страницы для сравнения первого экрана: /preview/a/ и /preview/b/.

Запуск из корня репозитория (после build_site.py):  python3 tools/build_preview.py

Берёт русскую главную index.html и меняет только первый экран. Страницы закрыты от поисковиков
(noindex + Disallow в robots.txt), в sitemap их нет. Когда владелец выберет вариант, его разметку
переносим в index.html, а папку preview/ удаляем.
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
e = html.escape

PHONE = '<svg class="ico" aria-hidden="true"><use href="/images/icons.svg#phone-alt"/></svg>'
CAR = '<svg class="ico" aria-hidden="true"><use href="/images/icons.svg#car"/></svg>'


def models():
    return {m["slug"]: m for m in json.loads((ROOT / "tools" / "models.json").read_text(encoding="utf-8"))}


def spec(m, key):
    return dict(m["specs"]).get(key, "")


def hero_a(ms):
    js8 = ms["js8"]
    low = min(int(re.sub(r"\D", "", m["price"])) for m in ms.values() if not m.get("hide_price"))
    low = low // 1_000_000 * 1_000_000
    return f"""<section class="hero hero-a" id="home"><div class="ha-glow" aria-hidden="true"></div><div class="ha-road" aria-hidden="true"></div><div class="container hero-grid">
<div class="hero-content">
<span class="hero-badge ha-in" style="--d:0">Официальный дилер JAC · Ангрен</span>
<h1 class="hero-title"><span class="hero-line ha-mask"><span class="ha-in" style="--d:1">Автомобили JAC в Ангрене</span></span><span class="hero-sub ha-in" style="--d:2">от <em><span data-count="{low}">{low:,}</span> сум</em></span></h1>
<p class="hero-text ha-in" style="--d:3">{len(ms)} моделей: седаны, кроссоверы, пикапы, минивэны и коммерческий транспорт. Кредит и рассрочка, тест-драйв, заводская гарантия и сервис.</p>
<div class="hero-btns ha-in" style="--d:4"><a href="#models" class="btn btn-primary">{CAR} Смотреть модели</a><a href="tel:+998712007711" class="btn btn-glass">{PHONE} 71 200 77 11</a></div>
</div>
<a href="/models/js8/" class="hero-car"><img src="/images/cars/js8.webp" alt="Кроссовер JAC JS8 — 7 мест, 1.5 Turbo 180 л.с." width="1000" height="463" fetchpriority="high"><span class="ha-sheen" aria-hidden="true"></span><span class="hero-car-label"><span>JAC JS8 · кроссовер, 7 мест</span><em>{e(js8["price"])}</em></span></a>
</div></section>""".replace(f"{low:,}", f"{low:,}".replace(",", " "))


# Модели на «витрине» варианта B — в порядке владельца; три цифры под машиной
SHOWCASE = [
    ("x200b", "X200", [("Мощность", "мощность"), ("Грузоподъёмность", "грузоподъёмность"), ("Двигатель", "двигатель")]),
    ("js6", "JS6", [("Мощность электромотора", "электромотор"), ("Запас хода на электричестве", "на электричестве"), ("Разгон 0–100 км/ч", "до 100 км/ч")]),
    ("js8", "JS8", [("Мощность", "мощность"), ("Количество мест", "мест"), ("Двигатель", "двигатель")]),
    ("t9", "T9", [("Мощность", "мощность"), ("Коробка передач", "коробка"), ("Двигатель", "двигатель")]),
    ("t8", "T8", [("Мощность", "мощность"), ("Привод", "привод"), ("Двигатель", "двигатель")]),
    ("rf8", "RF8", [("Мощность", "мощность"), ("Количество мест", "мест"), ("Двигатель", "двигатель")]),
    ("m4", "M4", [("Мощность", "мощность"), ("Количество мест", "мест"), ("Двигатель", "двигатель")]),
]

SHORT_TAG = {"x200b": "грузовик", "js6": "гибрид, новинка", "js8": "кроссовер", "t9": "пикап", "t8": "пикап 4×4", "rf8": "минивэн", "m4": "минивэн, 9 мест"}


def clean(v):
    v = re.sub(r"\s*\(.*?\)", "", v)          # «190 л.с. (140 кВт)» -> «190 л.с.»
    return v.replace(" бензин", "").replace("Автомат 8-ст.", "АКПП-8").replace("4×4 полный", "4×4")


def hero_b(ms):
    data = []
    for slug, code, keys in SHOWCASE:
        m = ms[slug]
        data.append({
            "slug": slug, "code": code, "name": m["name"], "tag": m["tag"], "url": f"/models/{slug}/",
            "price": "Цена по запросу" if m.get("hide_price") else m["price"],
            "img": f"/images/cars/{slug}.webp", "alt": f'{m["name"]} — {m["tag"].lower()}',
            "specs": [[clean(spec(m, k)), label] for k, label in keys],
        })
    first = data[0]
    low = min(int(re.sub(r"\D", "", m["price"])) for m in ms.values() if not m.get("hide_price")) // 1_000_000 * 1_000_000
    low_txt = f"{low:,}".replace(",", " ")
    tabs = "".join(
        f'<button class="hb-tab" role="tab" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" '
        f'aria-controls="hbStage"><i aria-hidden="true"></i><b>{d["code"]}</b><small>{SHORT_TAG[d["slug"]]}</small></button>'
        for i, d in enumerate(data)
    )
    specs = "".join(f'<div class="hb-spec"><b>{e(v)}</b><small>{e(k)}</small></div>' for v, k in first["specs"])
    return f"""<section class="hero-b" id="home">
<div class="container hb-grid">
<div class="hb-copy">
<p class="hb-kicker hb-rise" style="--d:0">Официальный дилер JAC в Ангрене</p>
<h1 class="hb-title hb-rise" style="--d:1">Грузовик для дела, кроссовер для семьи</h1>
<p class="hb-lead hb-rise" style="--d:2">{len(ms)} моделей JAC в одном салоне — <strong>от {low_txt} сум</strong>. Кредит и рассрочка, тест-драйв и сервис рядом с домом.</p>
<div class="hb-btns hb-rise" style="--d:3"><a href="#contact" class="btn hb-btn-dark">Записаться на тест-драйв</a><a href="tel:+998712007711" class="btn hb-btn-ghost">{PHONE} 71 200 77 11</a></div>
<div class="hb-specs hb-rise" style="--d:4" aria-live="polite">{specs}</div>
</div>
<div class="hb-stage" id="hbStage" role="tabpanel">
<div class="hb-code" aria-hidden="true"><span class="hb-enter-code">{first["code"]}</span></div>
<div class="hb-floor" aria-hidden="true"></div>
<img class="hb-car hb-enter" src="{first["img"]}" alt="{e(first["alt"])}" fetchpriority="high">
<div class="hb-plate hb-rise" style="--d:4"><div class="hb-plate-name">{e(first["name"])}</div><div class="hb-plate-tag">{e(first["tag"])}</div><div class="hb-plate-price">{e(first["price"])}</div><a href="{first["url"]}">Подробнее о модели</a></div>
</div>
</div>
<div class="hb-rail hb-rise" style="--d:5"><div class="container hb-rail-inner" role="tablist" aria-label="Модели на витрине">{tabs}</div></div>
<script type="application/json" id="hbData">{json.dumps(data, ensure_ascii=False)}</script>
</section>"""


def page(base, hero, variant):
    text = re.sub(r'<section class="hero" id="home">.*?</section>', lambda _: hero, base, count=1, flags=re.S)
    text = re.sub(r'\s*<link rel="(canonical|alternate)"[^>]*>', "", text)
    text = text.replace("<head>", '<head>\n    <meta name="robots" content="noindex, nofollow">\n    <link rel="canonical" href="https://jac-motors.uz/">', 1)
    extra = '    <link rel="stylesheet" href="/css/hero-variants.css?v=20261210">\n'
    if variant == "b":
        extra = ('    <link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@125,800&display=swap" rel="stylesheet">\n'
                 + extra)
        text = text.replace('<link rel="preload" as="image" href="/images/cars/js8.webp" fetchpriority="high">',
                            '<link rel="preload" as="image" href="/images/cars/x200b.webp" fetchpriority="high">')
    text = text.replace("</head>", extra + "</head>", 1)
    text = text.replace("<body>\n</div>", "<body>", 1)  # лишний закрывающий тег из старой разметки
    if variant == "b":
        text = text.replace("<body>", '<body class="variant-b">', 1)
    text = text.replace('<script src="/js/main.js"></script>', '<script src="/js/main.js"></script><script src="/js/hero-variants.js"></script>')
    out = ROOT / "preview" / variant / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")


def main():
    base = (ROOT / "index.html").read_text(encoding="utf-8")
    if '<section class="hero" id="home">' not in base:
        raise SystemExit("в index.html не найден первый экран")
    ms = models()
    page(base, hero_a(ms), "a")
    page(base, hero_b(ms), "b")
    robots = ROOT / "robots.txt"
    r = robots.read_text(encoding="utf-8")
    if "Disallow: /preview/" not in r:
        robots.write_text(r.replace("User-agent: *\n", "User-agent: *\nDisallow: /preview/\n", 1), encoding="utf-8")
    print("готово: preview/a/, preview/b/")


if __name__ == "__main__":
    main()
