"""Проверка: каталог, выпадающий список заявки и car.html не разошлись.

Запуск: python3 tools/check_models.py
Код выхода 0 — всё сходится, 1 — есть расхождения.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
index_html = (ROOT / "index.html").read_text(encoding="utf-8")
car_html = (ROOT / "car.html").read_text(encoding="utf-8")

errors = []

# --- Кнопки-фильтры ---
tabs = set(re.findall(r'data-filter="([^"]+)"', index_html)) - {"all"}

# --- Карточки каталога ---
card_re = re.compile(
    r'<div class="model-card" data-cat="([^"]+)">.*?<h3>(.*?)</h3><p>(.*?)</p>.*?car\.html\?model=([a-z0-9]+)',
    re.S,
)
cards = card_re.findall(index_html)
if not cards:
    errors.append("не нашёл ни одной карточки в index.html")

# --- Выпадающий список в форме ---
select_match = re.search(r"<select[^>]*>(.*?)</select>", index_html, re.S)
select_options = []
if select_match:
    select_options = [
        o.strip()
        for o in re.findall(r"<option>(.*?)</option>", select_match.group(1), re.S)
        if o.strip()
    ]
else:
    errors.append("не нашёл <select> с моделями в index.html")

# --- Названия и цены моделей на странице car.html ---
car_names = dict(re.findall(r'^\s*([a-z0-9]+):\s*\{name:"([^"]+)"', car_html, re.M))
car_prices = {}
for line in car_html.splitlines():
    m = re.match(r'\s*([a-z0-9]+):\s*\{name:"[^"]+".*?price:"([^"]+)"', line)
    if m:
        car_prices[m.group(1)] = m.group(2).strip()

# --- Сверка ---
seen_slugs = set()
for cat, title, price, slug in cards:
    title = title.strip()
    price = " ".join(price.split())
    if cat not in tabs:
        errors.append(f"{title}: категория «{cat}» не совпадает ни с одной кнопкой-фильтром")
    if slug in seen_slugs:
        errors.append(f"{title}: модель {slug} встречается в каталоге дважды")
    seen_slugs.add(slug)
    if slug not in car_names:
        errors.append(f"{title}: нет модели {slug} в car.html")
    elif car_names[slug] != title:
        errors.append(
            f"{slug}: в каталоге «{title}», а на странице модели «{car_names[slug]}»"
        )
    if slug in car_prices and car_prices[slug] != price:
        errors.append(
            f"{title}: в каталоге цена «{price}», а на странице модели «{car_prices[slug]}»"
        )

card_titles = {t.strip() for _, t, _, _ in cards}
missing_in_form = card_titles - set(select_options)
extra_in_form = set(select_options) - card_titles
if missing_in_form:
    errors.append("нет в списке заявки: " + ", ".join(sorted(missing_in_form)))
if extra_in_form:
    errors.append("лишние в списке заявки: " + ", ".join(sorted(extra_in_form)))

# --- Отчёт ---
counts = {}
for cat, _, _, _ in cards:
    counts[cat] = counts.get(cat, 0) + 1
print("Категории:", ", ".join(f"{c}={counts.get(c, 0)}" for c in sorted(tabs)))
print(f"Карточек: {len(cards)}, моделей в car.html: {len(car_names)}, в заявке: {len(select_options)}")
print(f"Цены сверены: {len(car_prices)}")

if errors:
    print("\nПроблемы:")
    for e in errors:
        print(" -", e)
    sys.exit(1)

print("OK: каталог, выпадающий список и страницы моделей согласованы")
