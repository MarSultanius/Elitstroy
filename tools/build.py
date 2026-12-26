"""Собирает страницы направлений, подвал, 404, sitemap.xml и llms.txt из index.html. Запуск: python tools/build.py"""
import json, re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
U = 'https://elitstroy-aktobe.kz'
# категория: адрес, картинка, ссылка в меню, h1, title, description, вводный текст
PAGES = {
    'edu': ('shkoly-i-detskie-sady', 'school', 'Школы и детские сады',
            'Строительство школ и детских садов в Актобе',
            'Строительство школ и детских садов в Актобе | Элитстройсервис',
            'Строим школы, детские сады и учебные корпуса в Актобе и Актюбинской области. {n} сданных объектов образования, генеральный подряд с 2001 года. Тел. +7 708 989 78 96.',
            'Строим, реконструируем и капитально ремонтируем школы, детские сады, колледжи и корпуса университетов. Сдано объектов образования: {n}.'),
    'eng': ('inzhenernye-seti', 'water', 'Инженерные сети',
            'Водоснабжение и канализация в Актобе и области',
            'Строительство сетей водоснабжения и канализации, Актобе',
            'Строительство и реконструкция сетей водоснабжения и канализации, насосных станций в Актобе и Актюбинской области. {n} сданных объектов. Тел. +7 708 989 78 96.',
            'Строим и реконструируем наружные сети, распределительные трубопроводы и насосные станции в городах и районах области. Сдано объектов: {n}.'),
    'housing': ('zhilye-doma', 'house', 'Жилые дома',
                'Строительство и капремонт жилых домов в Актобе',
                'Строительство и капитальный ремонт жилых домов в Актобе',
                'Строительство жилых домов и капитальный ремонт жилого фонда в Актобе. Элитстройсервис-Актобе, генеральный подрядчик с 2001 года. Тел. +7 708 989 78 96.',
                'Строим жилые комплексы и выполняем капитальный ремонт жилого фонда. Сдано объектов: {n}.'),
    'civil': ('obshchestvennye-zdaniya', 'crane', 'Общественные здания',
              'Строительство общественных и коммерческих зданий в Актобе',
              'Строительство зданий в Актобе: бизнес-центры, торговые дома',
              'Строительство бизнес-центров, торговых домов, административных и спортивных объектов в Актобе. Генеральный подрядчик с 2001 года. Тел. +7 708 989 78 96.',
              'Строим бизнес-центры, торговые дома, музеи, спортивные и административные объекты, проводим реконструкцию и капитальный ремонт. Сдано объектов: {n}.'),
}
FOOTER = ('<footer><div class="links">' + ''.join(f'<a href="/{p[0]}/">{p[2]}</a>' for p in PAGES.values())
          + '</div><span>© ТОО «Элитстройсервис-Актобе» · Элитстрой Актобе, строительная компания с 2001 года</span><a href="#top">Наверх ↑</a></footer>')

index = ROOT / 'index.html'
html = re.sub(r'<!--footer-->.*?<!--/footer-->', lambda _: f'<!--footer-->{FOOTER}<!--/footer-->', index.read_text(encoding='utf-8'), flags=re.S)
index.write_text(html, encoding='utf-8', newline='\n')

header = re.search(r'<header>.*?</header>', html, re.S).group(0).replace('href="#', 'href="/#').replace('href="/#top"', 'href="/"')
items = re.findall(r'<details data-cat="(\w+)" data-year="(\d+)"><summary><time>\d+</time><strong>(.*?)</strong><span>(.*?)</span></summary><p>(.*?)</p></details>', html, re.S)
assert len(items) == html.count('<details'), 'не все объекты разобраны'


def head(title, desc, url, image, extra=''):
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{extra}<meta name="theme-color" content="#07343a">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" as="image" href="/assets/{image}.webp"><link rel="stylesheet" href="/assets/style.css">
</head>'''


for cat, (slug, image, name, h1, title, desc, intro) in PAGES.items():
    rows = sorted((i for i in items if i[0] == cat), key=lambda i: -int(i[1]))
    assert rows, cat
    desc, intro, url = desc.format(n=len(rows)), intro.format(n=len(rows)), f'{U}/{slug}/'
    ld = [{'@context': 'https://schema.org', '@type': 'Service', 'name': h1, 'url': url, 'description': desc,
           'areaServed': 'Актюбинская область', 'provider': {'@type': 'GeneralContractor', '@id': U + '/#company', 'name': 'ТОО «Элитстройсервис-Актобе»', 'telephone': '+77089897896'}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Главная', 'item': U + '/'},
              {'@type': 'ListItem', 'position': 2, 'name': name, 'item': url}]}]
    extra = f'''<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="ru_RU"><meta property="og:url" content="{url}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{U}/assets/og.jpg"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
'''
    body = ''.join(f'<article><small>{y}</small><h3>{t}</h3><div><p>{place}</p><p>{info}</p></div></article>' for _, y, t, place, info in rows)
    others = ''.join(f'<a href="/{p[0]}/">{p[2]}</a>' for c, p in PAGES.items() if c != cat)
    page = f'''{head(title, desc, url, image, extra)}
<body id="top">{header}
<main><div class="panorama sub" style="--pic:url(/assets/{image}.webp)"><div class="crumbs"><a href="/">Главная</a> / {name}</div>
<h1>{h1}</h1><p>{intro}</p>
<div class="actions"><a class="btn" href="/#contacts">Обсудить проект ↗</a><a href="tel:+77089897896">+7 708 989 78 96</a></div><aside>ИИ-иллюстрация</aside></div>
<section class="rows"><small>Портфолио</small><h2>Сданные объекты</h2>{body}</section>
<section><h2>Другие направления</h2><div class="links">{others}<a href="/#projects">Все объекты</a></div></section></main>
{FOOTER}<script src="/assets/nav.js"></script></body></html>
'''
    (ROOT / slug).mkdir(exist_ok=True)
    (ROOT / slug / 'index.html').write_text(page, encoding='utf-8', newline='\n')

(ROOT / '404.html').write_text(head('Страница не найдена | Элитстройсервис-Актобе', 'Страница не найдена.', '', 'crane', '<meta name="robots" content="noindex">\n') + f'''
<body id="top">{header}<main><div class="panorama sub"><h1>Страница не найдена</h1><p>Возможно, адрес изменился. Начните с главной страницы.</p><div class="actions"><a class="btn" href="/">На главную</a></div></div></main>
{FOOTER}<script src="/assets/nav.js"></script></body></html>
''', encoding='utf-8', newline='\n')

urls = [U + '/'] + [f'{U}/{p[0]}/' for p in PAGES.values()]
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>{u}</loc><lastmod>{date.today()}</lastmod></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8', newline='\n')
(ROOT / 'llms.txt').write_text(f'''# Элитстройсервис-Актобе (Элитстрой)

> ТОО «Элитстройсервис-Актобе» — строительная компания в Актобе (Казахстан), генеральный подрядчик с 2001 года. Строит школы, детские сады, жилые и общественные здания, сети водоснабжения и канализации.

- Лицензия: № 008053 от 29.01.2002
- Где работает: Актюбинская и Костанайская области
- Объектов в портфолио на сайте: {len(items)}
- Адрес: г. Актобе, ул. Гастелло, 14
- Телефон и WhatsApp: +7 708 989 78 96, офис: +7 (7132) 40-14-77
- Email: essa-aktobe@mail.ru

## Страницы

- [Главная]({U}/): о компании, услуги, все сданные объекты, контакты
''' + ''.join(f"- [{p[3]}]({U}/{p[0]}/): {p[6].format(n=sum(i[0] == c for i in items))}\n" for c, p in PAGES.items()), encoding='utf-8', newline='\n')
print('Готово:', len(urls), 'страниц,', len(items), 'объектов')
