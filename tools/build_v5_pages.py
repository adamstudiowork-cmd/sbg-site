#!/usr/bin/env python3
"""Генератор внутренних страниц /v5/ (Figma 1501:1100). Шапка, меню, подвал, форма и спрайт
берутся из v5/index.html (главная — единственный источник), ссылки пересчитываются под глубину страницы.
Запуск: python3 tools/build_v5_pages.py"""
import re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from v5_parts import *

ROOT = os.path.join(os.path.dirname(__file__), "..", "v5")
HOME = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
VER = "20261231-1"

def cut(start, end_marker, incl_end=True):
    i = HOME.index(start); j = HOME.index(end_marker, i)
    return HOME[i:j + (len(end_marker) if incl_end else 0)]

P_SPRITE = cut('<svg width="0" height="0"', '</svg>\n\n<!-- Шапка')[:-len('\n\n<!-- Шапка')]
P_HDR = cut('<header class="hdr">', '</header>')
P_MENU = cut('<div class="menu" id="menu"', '<main', incl_end=False).rstrip()
P_FOOT = cut('<footer class="panel footer"', '</footer>')
P_FORM = cut('<div class="duo duo--form" id="request">', '<!-- 09 Подвал -->', incl_end=False).rstrip()
P_GEO = cut('<section class="panel geo">', '</section>')
P_PARTNERS = cut('<section class="panel sec sec--partners" id="partners">', '</section>')

ICONS = {
 "recycle": ("0 0 23 23", "M20.9105 14.7786L18.5147 18.9282C18.0451 19.7523 17.173 20.1836 16.2913 20.1261H14.3747V22.0428L11.9788 17.7303L14.3747 13.4178V15.3344H17.0772L14.9497 11.6448L19.0992 9.24901L20.8242 12.239C21.3226 12.9769 21.3897 13.964 20.9105 14.7786ZM8.82591 2.93359H13.6176C14.5567 2.93359 15.3713 3.47984 15.7642 4.26568L16.7226 5.93318L18.3805 4.97484L15.8505 9.20109L10.9151 9.28734L12.573 8.32901L11.2217 5.98109L9.10383 9.67068L4.94466 7.27484L6.66966 4.28484C7.06258 3.48943 7.87716 2.93359 8.82591 2.93359ZM4.83925 18.9378L2.44341 14.7882C1.97383 13.9736 2.04091 12.9961 2.52966 12.2582L3.48799 10.6003L1.83008 9.64193L6.75591 9.71859L9.29549 13.9544L7.63758 12.9961L6.28633 15.3344H10.5413V20.1261H7.09133C6.20008 20.1932 5.31841 19.7523 4.83925 18.9378Z"),
 "solar": ("0 0 23 23", "M10.9732 1.91797V5.32005L14.3753 3.61422L10.9732 1.91797ZM10.0149 7.66797L7.66699 10.0255L11.2607 11.2234L10.0149 7.66797ZM1.91699 10.9742L3.61324 14.3763L5.31908 10.9742H1.91699ZM9.58366 1.91797H1.91699V9.58464C2.46324 9.74755 3.03824 9.82422 3.61324 9.82422C7.04408 9.8338 9.83283 7.04505 9.84241 3.59505C9.83283 3.02964 9.74658 2.46422 9.58366 1.91797ZM16.292 21.0846V15.3346H13.417L18.2087 6.70964V12.4596H21.0837L16.292 21.0846Z"),
 "homebolt": ("0 0 23 23", "M11.5003 2.875L1.91699 11.5H4.79199V19.1667H18.2087V11.5H21.0837L11.5003 2.875ZM11.0212 17.25V13.4167H8.62533L11.9795 6.70833V10.5417H14.3753L11.0212 17.25Z"),
 "chip": ("0 0 23 23", "M5.75 3.83203H17.25V4.79036H20.125V6.70703H17.25V8.6237H20.125V10.5404H17.25V12.457H20.125V14.3737H17.25V16.2904H20.125V18.207H17.25V19.1654H5.75V18.207H2.875V16.2904H5.75V14.3737H2.875V12.457H5.75V10.5404H2.875V8.6237H5.75V6.70703H2.875V4.79036H5.75V3.83203ZM10.5417 14.3737V17.2487H11.5V14.3737H10.5417ZM12.4583 14.3737V17.2487H13.4167V14.3737H12.4583ZM14.375 14.3737V17.2487H15.3333V14.3737H14.375Z"),
 "school": ("0 0 23 23", "M11.4997 2.875L0.958008 8.625L11.4997 14.375L20.1247 9.66958V16.2917H22.0413V8.625L11.4997 2.875ZM4.79134 12.6308V16.4642L11.4997 20.125L18.208 16.4642V12.6308L11.4997 16.2917L4.79134 12.6308Z"),
 "microscope": ("0 0 23 23", "M9.06616 6.01896L10.5899 8.62563C8.11741 8.87479 6.22949 10.9352 6.22949 13.4173C6.22949 14.6881 6.73433 15.9069 7.63294 16.8055C8.53155 17.7041 9.75033 18.209 11.0212 18.209C12.9857 18.209 14.6724 17.0302 15.4103 15.334H12.9378V13.4173H20.6045V15.334H18.4482C18.0553 16.8385 17.2216 18.1706 16.0907 19.1673H18.6878V21.084H3.35449V19.1673H5.95158C4.36074 17.7585 3.35449 15.7077 3.35449 13.4173C3.35449 9.93854 5.71199 6.90062 9.06616 6.01896ZM12.2095 1.98438L12.9378 3.23021L13.762 2.75104L17.1162 8.55854L13.7907 10.4752L10.4366 4.66771L11.2703 4.18854L10.542 2.94271L12.2095 1.98438Z"),
 "office": ("0 0 20 20", "M4.16699 2.5V17.5H9.16699V14.5833H10.8337V17.5H15.8337V2.5H4.16699ZM5.83366 4.16667H7.50033V5.83333H5.83366V4.16667ZM9.16699 4.16667H10.8337V5.83333H9.16699V4.16667ZM12.5003 4.16667H14.167V5.83333H12.5003V4.16667ZM5.83366 7.5H7.50033V9.16667H5.83366V7.5ZM9.16699 7.5H10.8337V9.16667H9.16699V7.5ZM12.5003 7.5H14.167V9.16667H12.5003V7.5ZM5.83366 10.8333H7.50033V12.5H5.83366V10.8333ZM9.16699 10.8333H10.8337V12.5H9.16699V10.8333ZM12.5003 10.8333H14.167V12.5H12.5003V10.8333ZM5.83366 14.1667H7.50033V15.8333H5.83366V14.1667ZM12.5003 14.1667H14.167V15.8333H12.5003V14.1667Z"),
 "factory": ("0 0 20 20", "M3.33366 15.0013V16.668H6.66699V15.0013H3.33366ZM3.33366 11.668V13.3346H11.667V11.668H3.33366ZM8.33366 15.0013V16.668H11.667V15.0013H8.33366ZM13.3337 11.668V13.3346H16.667V11.668H13.3337ZM13.3337 15.0013V16.668H16.667V15.0013H13.3337ZM1.66699 18.3346V6.66797L5.83366 10.0013V6.66797L10.0003 10.0013V6.66797L14.167 10.0013L15.0003 1.66797H17.5003L18.3337 10.0013V18.3346H1.66699Z"),
 "water": ("0 0 20 20", "M10 16.6654C8.67392 16.6654 7.40215 16.1386 6.46447 15.2009C5.52678 14.2632 5 12.9914 5 11.6654C5 8.33203 10 2.70703 10 2.70703C10 2.70703 15 8.33203 15 11.6654C15 12.9914 14.4732 14.2632 13.5355 15.2009C12.5979 16.1386 11.3261 16.6654 10 16.6654V16.6654Z"),
 "waves": ("0 0 20 20", "M16.667 9.99896H18.3337V11.6656H16.667C15.517 11.6656 14.3837 11.374 13.3337 10.8323C11.2503 11.9156 8.75033 11.9156 6.66699 10.8323C5.61699 11.374 4.47533 11.6656 3.33366 11.6656H1.66699V9.99896H3.33366C4.49199 9.99896 5.65033 9.60729 6.66699 8.89062C8.70033 10.3156 11.3003 10.3156 13.3337 8.89062C14.3503 9.60729 15.5087 9.99896 16.667 9.99896ZM16.667 4.99896H18.3337V6.66562H16.667C15.517 6.66562 14.3837 6.37396 13.3337 5.83229C11.2503 6.91562 8.75033 6.91562 6.66699 5.83229C5.61699 6.37396 4.47533 6.66562 3.33366 6.66562H1.66699V4.99896H3.33366C4.49199 4.99896 5.65033 4.60729 6.66699 3.89062C8.70033 5.31562 11.3003 5.31562 13.3337 3.89062C14.3503 4.60729 15.5087 4.99896 16.667 4.99896ZM16.667 14.999H18.3337V16.6656H16.667C15.517 16.6656 14.3837 16.374 13.3337 15.8323C11.2503 16.9156 8.75033 16.9156 6.66699 15.8323C5.61699 16.374 4.47533 16.6656 3.33366 16.6656H1.66699V14.999H3.33366C4.49199 14.999 5.65033 14.6073 6.66699 13.8906C8.70033 15.3156 11.3003 15.3156 13.3337 13.8906C14.3503 14.6073 15.5087 14.999 16.667 14.999Z"),
 "tower": ("0 0 20 20", "M6.90033 4.54297L5.41699 3.79297L6.46699 1.66797H13.5253L14.5837 3.79297L13.1003 4.53464L12.5003 3.33464H7.50033L6.90033 4.54297ZM15.517 6.66797H11.742L11.0837 4.16797H8.91699L8.25866 6.66797H4.48366L3.41699 8.79297L4.90866 9.53464L5.51699 8.33464H14.4837L15.0837 9.54297L16.5753 8.8013L15.517 6.66797ZM14.8087 18.3346H13.0837L12.8837 17.5846L10.0003 13.2513L7.10866 17.5846L6.91699 18.3346H5.19199L7.60033 9.16797H9.32533L9.02533 10.293L10.0003 11.7513L10.967 10.293L10.6753 9.16797H12.4003L14.8087 18.3346ZM9.50033 12.5013L8.75033 11.3763L7.76699 15.1096L9.50033 12.5013ZM12.2337 15.1013L11.2503 11.368L10.5003 12.5013L12.2337 15.1013Z"),
 "road": ("0 0 20 20", "M9.16634 13.3346H10.833V16.668H9.16634V13.3346ZM9.16634 8.33464H10.833V11.668H9.16634V8.33464ZM9.16634 3.33464H10.833V6.66797H9.16634V3.33464ZM3.33301 18.3346H16.6663V1.66797H3.33301V18.3346Z"),
 "ruler": ("0 0 20 20", "M2.49987 14.3768V17.5018H5.62487L14.8415 8.27682L11.7165 5.15182L2.49987 14.3768ZM18.8415 15.3018L15.2999 18.8435L10.9665 14.5102L12.4415 13.0352L13.2749 13.8685L15.3332 11.8018L16.5165 12.9852L15.2999 14.1685L16.1832 15.0018L17.3665 13.8352L18.8415 15.3018ZM5.5082 9.02682L1.1582 4.70182L4.69987 1.16016L6.16654 2.63516L4.1082 4.70182L4.99987 5.58516L7.04987 3.51849L8.2332 4.70182L7.04987 5.87682L7.8832 6.71016L5.5082 9.02682ZM17.2582 5.83516C17.5832 5.51016 17.5832 5.00182 17.2582 4.66016L15.3082 2.74349C14.9999 2.41849 14.4582 2.41849 14.1332 2.74349L12.5999 4.26849L15.7249 7.39349L17.2582 5.83516Z"),
 "wall": ("0 0 20 20", "M2.50033 13.332H10.0003V17.4987H2.50033V13.332ZM1.66699 8.33203H6.66699V12.4987H1.66699V8.33203ZM7.50033 8.33203H12.5003V12.4987H7.50033V8.33203ZM13.3337 8.33203H18.3337V12.4987H13.3337V8.33203ZM10.8337 13.332H17.5003V17.4987H10.8337V13.332ZM2.50033 3.33203H9.16699V7.4987H2.50033V3.33203ZM10.0003 3.33203H17.5003V7.4987H10.0003V3.33203Z"),
}
SPRITE = P_SPRITE.replace("  </defs>", "".join(f'    <symbol id="i-{k}" viewBox="{vb}"><path d="{d}"/></symbol>\n' for k, (vb, d) in ICONS.items()) + "  </defs>")

NAV = ["about/", "products/", "portfolio/", "partners/", "news/", "contacts/"]

def relink(html, R, A):
    html = html.replace('../assets/', A)
    html = html.replace('data-thanks="thanks/"', f'data-thanks="{R}thanks/"')
    def f(m):
        h = m.group(1)
        if h.startswith(('#', 'http', 'tel:', 'mailto:')): return m.group(0)
        return f'href="{R}{"" if h == "./" else h}"'
    return re.sub(r'href="([^"]*)"', f, html)

def chrome(html, R, A, active):
    html = relink(html, R, A)
    if active:
        html = html.replace(f'href="{R}{active}">', f'href="{R}{active}" class="is-on" aria-current="page">')
        html = html.replace(f'href="{R}{active}">', f'href="{R}{active}" class="is-on" aria-current="page">')
    return html

def page(path, title, desc, active, body):
    depth = path.count("/")
    R = "../" * depth; A = R + "../assets/"
    hdr = chrome(P_HDR, R, A, active)
    menu = re.sub(r'(<nav class="menu__nav"[^>]*>)(.*?)(</nav>)', lambda m: m.group(1) + (m.group(2).replace(f'href="{R}{active}">', f'href="{R}{active}" class="is-on" aria-current="page">') if active else m.group(2)) + m.group(3), relink(P_MENU, R, A), flags=re.S)
    body = body(R, A)
    html = f'''<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} — SBG, Shirin Business Group</title>
  <meta name="description" content="{desc}">
  <link rel="icon" href="{A}icons/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{R}v5.css?v={VER}">
  <link rel="stylesheet" href="{R}inner.css?v={VER}">
  <script>document.documentElement.classList.add('js');</script>
</head>
<body class="inner">
<!-- Сгенерировано tools/build_v5_pages.py — правьте генератор, а не этот файл -->
{SPRITE}

{hdr}

{menu}

<main class="page" id="top">

{body}

{chrome(P_FOOT, R, A, None)}

</main>
<script src="{R}v5.js?v={VER}" defer></script>
</body>
</html>
'''
    out = os.path.join(ROOT, path, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(html)
    print("ok", path)

def form_block(R, A, a, b):
    f = relink(P_FORM, R, A)
    f = re.sub(r'<h2 class="h2 h2--52 rv">.*?</h2>', f'<h2 class="h2 h2--52 rv">{a} <span>{b}</span></h2>', f, flags=re.S)
    return f

def partners_block(R, A):
    return relink(P_PARTNERS, R, A).replace(' id="partners"', '')

def icon(k, cls=""):
    return f'<svg class="{cls}"><use href="#i-{k}"/></svg>'

PIC = lambda A, n: f"{A}img/{n}"

# =================== О компании ===================
def about(R, A):
    tiles = [("14 инженеров", "проектно-технический отдел"), ("4 бригады", "собственные строительные"), ("7 из 7", "областей Кыргызстана"), ("3 партнёра", "HUBER, GRAF, Xylem")]
    principles = [("recycle", "g", "Зелёная экономика", "Поддерживаем повторное использование материалов и бережное расходование воды и сырья."),
                  ("solar", "g", "Зелёная энергетика", "Поддерживаем переход на возобновляемые источники энергии."),
                  ("homebolt", "o", "Энергоэффективность", "При проектировании учитываем, сколько энергии понадобится зданию и оборудованию в эксплуатации."),
                  ("chip", "b", "Новые технологии", "Изучаем, как цифровые инструменты и искусственный интеллект могут помочь инженерам в работе."),
                  ("school", "o", "Обучение", "Поддерживаем повышение квалификации инженеров и обмен опытом с международными партнёрами."),
                  ("microscope", "b", "Исследования", "Изучаем свойства строительных материалов и технологии очистки сточных вод.")]
    pr = "".join(f'<li class="tile tile--pr rv" style="--d:{(i%3)*.08:.2f}s"><span class="ichex ichex--{c}"><svg class="ichex__bg"><use href="#hx"/></svg>{icon(ic)}</span><b class="tile__t">{t}</b><span class="tile__s">{s}</span></li>' for i, (ic, c, t, s) in enumerate(principles))
    strat = [("Технологии", "Внедрять международные технологии и новые инженерные решения."), ("Сложные объекты", "Расширять перечень работ и строить технически сложные объекты."),
             ("Сотрудничество", "Привлекать международных партнёров и расширять географию проектов."), ("Водная инфраструктура", "Развивать водоснабжение, водоотведение и очистку стоков."),
             ("Производство", "Расширять мощности, осваивать производство и сборку оборудования."), ("Специалисты", "Повышать квалификацию команды и развивать проектный отдел."),
             ("Безопасность и экология", "Контролировать качество, соблюдать требования безопасности и экологии.")]
    st = "".join(f'<li class="rv" style="--d:{i*.07:.2f}s">{numhex(f"{i+1:02d}")}<b>{t}</b><span>{s}</span></li>' for i, (t, s) in enumerate(strat))
    regions = [("o", "Ошская область", "Очистные сооружения в Узгене"), ("o", "Иссык-Кульская область", "Канализационная сеть в селе Тюп"),
               ("b", "Таласская область", "Цех железобетонных опор"), ("b", "Нарынская область", "Производственный цех 992 м²"),
               ("g", "Чуйская область", "Площадка для большегрузов, СВХ «Кант»"), ("g", "Жалал-Абадская область", "Здание Сузакского энергосбыта"),
               ("g", "Баткенская область", "Аэропорт Баткен: спецгараж и асфальт")]
    rg = "".join(f'<li class="rv" style="--d:{i*.05:.2f}s"><svg class="c-{c}"><use href="#hx"/></svg><b>{t}</b><span>{s}</span></li>' for i, (c, t, s) in enumerate(regions))
    geo = relink(P_GEO, R, A)
    return f'''{hero(R, A, "team-lg.jpg", crumbs([("Главная", R), ("О компании", None)], R), [("Shirin Business Group", False)],
        "Строительно-инжиниринговая компания из Оша. С 2018 года проектируем и строим объекты по всему Кыргызстану.",
        [btn("Обсудить проект", R + "contacts/"), btn("Смотреть портфолио", R + "portfolio/", "glass")], tiles, "l", "50% 30%")}

<section class="panel sec">
  {kicker("НАШИ ПРИНЦИПЫ")}
  {h2("За что", "мы выступаем")}
  <ul class="tiles3 hscroll">{pr}</ul>
</section>

<div class="duo2">
  <section class="panel mv mv--o">{hexgrid(924, 544, 474, 520, -90, "hexgrid mv__grid")}{kicker("МИССИЯ", True)}<p class="mv__t rv">Создавать современную, надёжную и экологически безопасную инфраструктуру, которая помогает регионам развиваться и улучшает качество жизни людей.</p></section>
  <section class="panel mv mv--b">{hexgrid(924, 544, 474, 520, -90, "hexgrid mv__grid")}{kicker("ВИДЕНИЕ", True)}<p class="mv__t rv">Стать одной из ведущих строительно-инжиниринговых компаний Центральной Азии и выйти на международный уровень по масштабу и сложности проектов.</p></section>
</div>

<section class="panel sec">
  {kicker("СТРАТЕГИЯ РАЗВИТИЯ")}
  {h2("Куда движется", "компания")}
  <ol class="strat">{st}</ol>
</section>

<div class="duo2 duo2--res">
  <section class="panel photo rv"><img src="{A}img/quarry.jpg" alt="Собственный завод SBG: дробильные установки в карьере" loading="lazy"><p class="photo__cap">На собственном заводе добываем и обрабатываем гранит, мрамор, оникс и травертин. Поставляем камень и нерудные материалы на площадки.</p></section>
  <section class="panel nums nums--res">
    <svg class="nums__deco" viewBox="0 0 450 520" aria-hidden="true"><polygon points="225,1 449,130 449,390 225,519 1,390 1,130"/></svg>
    {kicker("РЕСУРСЫ", True)}
    <h2 class="h2 h2--light rv">Производственная база и масштаб</h2>
    <dl class="nums__list">
      <div class="rv"><dt>Инженеров в штате</dt><dd><span data-count="14">14</span></dd></div>
      <div class="rv" style="--d:.08s"><dt>Строительных бригад</dt><dd><span data-count="4">4</span></dd></div>
      <div class="rv" style="--d:.16s"><dt>Единиц своей тяжёлой техники</dt><dd><span data-count="7">7</span></dd></div>
      <div class="rv" style="--d:.24s"><dt>Единиц техники в аренде</dt><dd><span data-count="16">16</span></dd></div>
    </dl>
  </section>
</div>

<div class="duo2 duo2--geo">
  {geo}
  <section class="panel regions">
    {kicker("ВЫПОЛНЕННЫЕ ОБЪЕКТЫ")}
    {h2("Пример работ", "в каждой области", "h2--46")}
    <ul class="regions__list">{rg}</ul>
    {btn("Смотреть портфолио", R + "portfolio/", "line", "rv")}
  </section>
</div>

{partners_block(R, A)}

{ctaband("ДЛЯ ТЕНДЕРОВ И ЗАКУПОК", "Нужны документы компании?", "Укажите, для какого проекта нужны реквизиты, разрешительные документы или письма партнёров.", btn("Запросить документы", R + "contacts/"), "blue")}'''

# =================== Продукты ===================
PRODUCTS = [
 ("office", "Гражданское", "civil.jpg", "b", "Гражданское и административное строительство", "Строительство, перепрофилирование и капремонт общественных зданий.", "ПРИМЕРЫ РАБОТ", "Корпус школы им. М. Ботобекова в селе Кароол и Центр молодёжи в Пахта-Абаде.", "obj"),
 ("factory", "Промышленное", "industrial.jpg", "g", "Промышленное строительство", "Строительство цехов, складов и производственных комплексов.", "ПРИМЕРЫ РАБОТ", "Цех площадью 992 м² в Нарынской области и цех железобетонных опор в Таласе.", "obj"),
 ("water", "Вода и стоки", "kos-plant.jpg", "o", "Водоснабжение, водоотведение и очистка сточных вод", "Водозаборы, канализационные сети и очистные сооружения.", "ПРИМЕРЫ РАБОТ", "Станция в Узгене мощностью 2 400 м³ в сутки и канализационная сеть в селе Тюп.", "more"),
 ("waves", "Гидротехника", "hydro.jpg", "o", "Гидротехника и инженерная защита территорий", "Водоотвод, ирригация, дренаж и укрепление склонов.", "ПРИМЕРЫ РАБОТ", "Канал в Узгенском районе и ирригационная система аэропорта Ош.", "obj"),
 ("tower", "Энергетика", "energy.jpg", "b", "Энергетическая инфраструктура", "Реконструкция зданий РЭС, ремонт линий электропередачи.", "ПРИМЕРЫ РАБОТ", "Административные здания Жумгальского и Чаткальского РЭС.", "obj"),
 ("road", "Дороги", "roads.jpg", "g", "Дороги, бетонирование и благоустройство", "Асфальтирование дорог и бетонирование площадок для грузового транспорта.", "ПРИМЕРЫ РАБОТ", "Площадка на СВХ «Кант» и дорога в аэропорту Баткена.", "obj"),
 ("ruler", "Проектирование", "design.jpg", "o", "Проектирование и инженерные решения", "Проектная и рабочая документация, технический надзор и сопровождение стройки.", "О ПРОДУКТЕ", "В отделе 14 инженеров. Для сложных объектов привлекаем три проектные организации.", "req"),
 ("wall", "Стройматериалы", "quarry.jpg", "b", "Производство строительных материалов", "Добыча и обработка гранита, мрамора, оникса и травертина.", "О ПРОДУКТЕ", "Поставляем камень и нерудные материалы с собственного завода.", "req"),
]
def products(R, A):
    nav = "".join(f'<a href="#p{i+1:02d}"{" class=\"is-on\"" if i == 0 else ""}>{icon(ic)}{lab}</a>' for i, (ic, lab, *_r) in enumerate(PRODUCTS))
    cards = []
    for i, (ic, lab, img, c, t, s, k, ex, act) in enumerate(PRODUCTS):
        if act == "more": b = btn("Подробнее о продукте", R + "products/water/", "orange")
        elif act == "req": b = btn("Отправить запрос", "#request", "line")
        else: b = btn("Смотреть объекты", R + "portfolio/", "line")
        cards.append(f'''<article class="panel pcard rv" id="p{i+1:02d}" style="--d:{(i%2)*.08:.2f}s">
    <div class="pcard__img pcard__img--{c}"><img src="{A}img/{img}" alt="" loading="lazy">{numhex(f"{i+1:02d}", "w0")}</div>
    <div class="pcard__body"><h2 class="pcard__t">{t}</h2><p class="pcard__s">{s}</p><p class="pcard__k">{k}</p><p class="pcard__x">{ex}</p>{b}</div>
  </article>''')
    return f'''{hero(R, A, "industrial-lg.jpg", crumbs([("Главная", R), ("Продукты", None)], R), [("Продукты", False), ("и услуги", False)],
        "Проектируем и строим здания, дороги и инженерные сети. Поставляем камень и нерудные материалы с собственного завода.",
        [btn("Обсудить проект", "#request")], pos="50% 40%")}

<nav class="panel pnav-wrap" aria-label="Продукты"><div class="pnav">{nav}</div></nav>

<div class="pcards">
  {"".join(cards)}
</div>

{form_block(R, A, "Обсудим", "ваш проект?")}'''

# =================== Вода ===================
def water(R, A):
    tasks = [("b", "Обеспечить подачу воды", "Бурим водозаборные скважины и строим сети водоснабжения. Пример — скважина в селе Кок-Жар."),
             ("g", "Подключить объект к канализации", "Прокладываем канализационные сети. В селе Тюп построили сеть для отвода сточных вод."),
             ("o", "Построить или обновить очистную станцию", "Подбираем схему очистки под объём и состав стоков, монтируем оборудование.")]
    tk = "".join(f'<a class="tile tile--task tile--{c} rv" style="--d:{i*.08:.2f}s" href="#request"><span class="tile__n">{i+1:02d}</span><b class="tile__t">{t}</b><span class="tile__s">{s}</span><span class="proj__go"><svg><use href="#i-ar"/></svg></span></a>' for i, (c, t, s) in enumerate(tasks))
    eq = [("huber", "HUBER", "HUBER SE, Германия", "Механическая очистка сточных вод и обезвоживание осадка."),
          ("graf", "GRAF", "Otto Graf GmbH, Германия", "Сбор дождевой воды, резервуары и локальная очистка."),
          ("xylem", "Xylem", "Xylem, США", "Насосы для подачи и отвода воды, измерение расхода.")]
    eqh = "".join(f'<div class="pcell pcell--eq rv" style="--d:{i*.08:.2f}s"><img src="{A}logos/{k}.svg" alt="{n}" class="pcell__{k}" loading="lazy"><span>{cap}</span><p>{t}</p></div>' for i, (k, n, cap, t) in enumerate(eq))
    return f'''{hero(R, A, "kos-aerial.jpg", crumbs([("Главная", R), ("Продукты", R + "products/"), ("Водоснабжение и очистка стоков", None)], R), [("Водоснабжение", False), ("и очистка стоков", False)],
        "Для городов, сёл и предприятий проектируем и строим системы подачи воды, канализации и очистки стоков.",
        [btn("Обсудить систему", "#request"), btn("Кейс Узгена", R + "portfolio/uzgen/", "glass")], pos="40% 50%")}

<section class="panel sec">
  {kicker("ЗАДАЧИ ЗАКАЗЧИКОВ")}
  {h2("Что нужно", "сделать?")}
  <div class="tiles3 tiles3--task hscroll">{tk}</div>
</section>

<div class="duo2 duo2--case">
  <a class="panel photo photo--case rv" href="{R}portfolio/uzgen/"><img src="{A}img/germany-lg.jpg" alt="Команда SBG на очистной станции" loading="lazy"><span class="tag glass">{SOTA}Узген, 2024–2025</span><span class="photo__t">Городская канализационно-очистная станция</span></a>
  <section class="panel bignum">
    {hexgrid(748, 720, 300, 560, -60, "hexgrid bignum__grid")}
    {kicker("РЕАЛИЗОВАННЫЙ ПРОЕКТ", True)}
    <p class="bignum__n rv"><span data-count="2400" data-fmt="sp">2 400</span></p>
    <p class="bignum__u rv">м³ стоков в сутки</p>
    <p class="bignum__s rv">В 2024–2025 годах построили городскую канализационно-очистную станцию. В карточке объекта — параметры проекта и состав работ.</p>
    {btn("Смотреть кейс", R + "portfolio/uzgen/", "white", "rv")}
  </section>
</div>

<section class="panel sec">
  {kicker("ОБОРУДОВАНИЕ")}
  {h2("Какие задачи решает", "оборудование")}
  <div class="pgrid pgrid--eq">{eqh}</div>
</section>

{stages3(R, A)}

{form_block(R, A, "Обсудить систему", "водоснабжения")}'''

def stages3(R, A):
    home = HOME[HOME.index('<section class="panel stages">'):]
    grid = home[home.index('<svg class="stages__grid"'):home.index('</svg>') + 6]
    polys = re.findall(r'<polygon style="--i:\d" points="[^"]+"/>', home[home.index('<svg class="steps__grid"'):])[:6]
    msvg = f'<svg class="steps__grid" viewBox="0 0 366 693" aria-hidden="true">{"".join(polys)}</svg>'
    steps = [("Место и тип объекта", "Укажите населённый пункт и назначение объекта. Отметьте, нужна новая система или реконструкция.", 874, 261),
             ("Расход и состав воды", "Если есть данные, укажите объём в м³ за сутки и приложите анализ стоков.", 1278, 261),
             ("Материалы по площадке", "План участка, технические условия и схема сетей помогут уточнить объём работ.", 1076, 611)]
    li = "".join(f'<li class="step rv" style="--x:{x};--y:{y};--d:{i*.12:.2f}s"><span class="step__n">{i+1:02d}</span><span class="step__t">{t}</span><span class="step__s">{s}</span></li>' for i, (t, s, x, y) in enumerate(steps))
    return f'''<section class="panel stages stages--3">
  {grid}
  <div class="stages__head">
    {kicker("ПОДГОТОВКА ЗАЯВКИ", True)}
    <h2 class="h2 h2--light rv">Что сообщить <span>инженеру</span></h2>
  </div>
  {msvg}
  <ol class="steps">{li}</ol>
  <div class="cta-card rv">
    <p class="cta-card__t">Нет исходных данных?</p>
    <p class="cta-card__s">Начните с описания объекта — инженер подскажет, какие данные собрать.</p>
    {btn("Обсудить систему", "#request")}
  </div>
</section>'''

# =================== Портфолио ===================
def proj(R, A, img, chips, t, s, cat, href=None, cls="", extra=""):
    ch = "".join(f'<span class="chip">{c}</span>' for c in chips)
    tag = "a" if href else "div"
    hr = f' href="{href}"' if href else ""
    go = '<span class="proj__go"><svg><use href="#i-atr"/></svg></span>' if href else ""
    return f'<{tag} class="proj{cls} rv"{hr} data-cat="{cat}"><img src="{A}img/{img}" alt="" loading="lazy"><span class="proj__tags">{ch}</span><span class="proj__t">{t}</span><span class="proj__s">{s}</span>{extra}{go}</{tag}>'

def portfolio(R, A):
    f = [("all", "Все проекты"), ("water", "Вода и стоки"), ("ind", "Промышленность"), ("civil", "Гражданское"), ("road", "Дороги и аэродромы"), ("energy", "Энергетика"), ("hydro", "Гидротехника")]
    chips = "".join(f'<button type="button" class="fchip{" is-on" if k == "all" else ""}" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in f)
    rows = [("Корпус школы им. М. Ботобекова в селе Кароол", "Ошская область", "b", "Гражданское строительство"),
            ("Производственный цех площадью 992 м²", "Нарынская область", "b", "Промышленность"),
            ("Канализационная сеть в селе Тюп", "Иссык-Кульская область", "o", "Водоотведение"),
            ("Административное здание Сузакского энергосбыта", "Жалал-Абадская область", "g", "Энергетика"),
            ("Цех железобетонных опор в Таласе", "Таласская область", "b", "Промышленность"),
            ("Площадка для большегрузов на СВХ «Кант»", "Чуйская область", "g", "Дорожное строительство"),
            ("Центральный канал в селе Бужум", "Баткенская область", "o", "Гидротехника")]
    lk = {"Гражданское строительство": "products/#p01", "Промышленность": "products/#p02", "Водоотведение": "products/water/", "Энергетика": "products/#p05", "Дорожное строительство": "products/#p06", "Гидротехника": "products/#p04"}
    rw = "".join(f'<li class="rv" style="--d:{i*.04:.2f}s"><b>{o}</b><span>{r}</span><span class="pill pill--{c}"><svg><use href="#hx"/></svg>{d}</span><a class="reg__lnk" href="{R}{lk[d]}" aria-label="{d}: {o}"></a></li>' for i, (o, r, c, d) in enumerate(rows))
    return f'''{hero(R, A, "kant-aerial.jpg", crumbs([("Главная", R), ("Портфолио", None)], R), [("Портфолио", False)],
        "Городские сети, производственные здания, дороги и энергетика. Посмотрите, какую задачу решала команда на каждом объекте.",
        [btn("Обсудить проект", R + "contacts/")], pos="50% 60%")}

<div class="panel fbar-wrap"><div class="fbar" data-filter="#works" role="group" aria-label="Фильтр по направлениям">{chips}</div></div>

<div class="works" id="works">
  {proj(R, A, "germany-lg.jpg", ["Вода и стоки", "2024–2025"], "Очистные сооружения в Узгене", "Узген, Ошская область", "water", R + "portfolio/uzgen/", " proj--big", '<span class="proj__x">Станция для городских стоков мощностью 2 400 м³ в сутки.</span>')}
  <div class="works__rest hscroll">
  {proj(R, A, "kant-aerial.jpg", ["Дороги"], "Склад «Кант»", "Чуйская область, транспорт", "road", R + "products/#p06")}
  {proj(R, A, "talas-plant.jpg", ["Промышленность"], "Цех железобетонных опор", "Талас, промышленность", "ind", R + "products/#p02")}
  {proj(R, A, "airport.jpg", ["Дороги и аэродромы", "2023"], "Аэропорт Баткен", "Баткен: спецгараж, асфальт, благоустройство", "road", R + "products/#p06", cls=" proj--third")}
  {proj(R, A, "hydro.jpg", ["Гидротехника", "2025"], "Водоотводный канал", "Узгенский район, оползнеопасный участок", "hydro", R + "products/#p04", cls=" proj--third")}
  {proj(R, A, "energy.jpg", ["Энергетика", "2023"], "Линии электропередачи", "Кызыл-Кыя и Баткен, проект АБР", "energy", R + "products/#p05", cls=" proj--third")}
  </div>
  <p class="works__empty">По этому направлению объекты скоро появятся. Примеры работ по областям — ниже.</p>
</div>
<div class="works__more rv">{btn("Показать ещё объекты", "#regions", "line")}</div>

<section class="panel sec" id="regions">
  {kicker("ПО РЕГИОНАМ")}
  {h2("Примеры работ", "в каждой области")}
  <div class="reg"><div class="reg__head"><span>ОБЪЕКТ</span><span>ОБЛАСТЬ</span><span>НАПРАВЛЕНИЕ</span></div><ul>{rw}</ul></div>
</section>

{ctaband("ЗАЯВКА", "Обсудим ваш проект?", "Пришлите описание объекта или техническое задание. Инженер SBG уточнит, какие данные нужны для расчёта.", btn("Оставить заявку", R + "contacts/"), "orange")}'''

# =================== Кейс Узген ===================
def uzgen(R, A):
    tiles = [("2 400 м³/сутки", "проектная мощность"), ("2024–2025", "период строительства"), ("Узген", "Ошская область")]
    cols = [("Задача города", "Обеспечить очистку стоков, поступающих из городской канализации."), ("Работы", "Построили канализационно-очистную станцию в Узгене."), ("Результат", "Станция рассчитана на очистку 2,4 миллиона литров сточных вод в сутки.")]
    cl = "".join(f'<li class="rv" style="--d:{i*.1:.1f}s"><span class="big3__n">{i+1:02d}</span><b>{t}</b><span>{s}</span></li>' for i, (t, s) in enumerate(cols))
    return f'''{hero(R, A, "germany-lg.jpg", crumbs([("Главная", R), ("Портфолио", R + "portfolio/"), ("Очистные сооружения в Узгене", None)], R), [("Очистные сооружения", False), ("в Узгене", False)],
        "Для городской канализационной сети SBG построила станцию очистки сточных вод.",
        [btn("Обсудить похожий объект", R + "contacts/")], tiles, "row", "50% 40%")}

<section class="panel sec">
  {kicker("ВОДНАЯ ИНФРАСТРУКТУРА")}
  {h2("Что сделала", "SBG")}
  <ol class="big3">{cl}</ol>
</section>

<div class="gallery">
  <figure class="panel photo gallery__big rv"><img src="{A}img/kos-aerial.jpg" alt="Очистная станция в Узгене с высоты" loading="lazy"><span class="chip">Станция в Узгене</span></figure>
  <figure class="panel photo rv" style="--d:.08s"><img src="{A}img/kos-plant.jpg" alt="Оборудование очистной станции" loading="lazy"></figure>
  <figure class="panel photo rv" style="--d:.16s"><img src="{A}img/kant-aerial.jpg" alt="Площадка объекта" loading="lazy"></figure>
</div>

{ctaband("ВОДОКАНАЛАМ И ПРЕДПРИЯТИЯМ", "Как подготовить похожий проект", "Для подбора технологии понадобятся объём стоков, их состав и сведения о площадке. Собрали список исходных данных для первой консультации.", btn("Обсудить похожий объект", R + "contacts/"), "orange", "Укажите населённый пункт и предполагаемый расход воды, если он известен.")}'''

# =================== Партнёры ===================
def partners(R, A):
    tech = [("huber", "HUBER", "o", "Германия", "HUBER SE", "Очистка сточных вод", "Решётки и песколовки для механической очистки, установки для флотации и обезвоживания осадка.", "https://www.huber.de"),
            ("graf", "GRAF", "b", "Германия", "GRAF", "Сбор и хранение воды", "Резервуары для питьевой и пожарной воды, системы сбора осадков и локальной очистки.", "https://www.graf.info"),
            ("xylem", "Xylem", "g", "Международная компания", "Xylem", "Перекачка и учёт воды", "Насосы, приборы учёта и системы управления для водоканалов и промышленных предприятий.", "https://www.xylem.com")]
    th = "".join(f'''<article class="tile tile--tech rv" style="--d:{i*.08:.2f}s"><div class="tile__logo"><img src="{A}logos/{k}.svg" alt="{alt}" class="pcell__{k}" loading="lazy"></div>
      <span class="pill pill--{c}"><svg><use href="#hx"/></svg>{country}</span><h3 class="tile__name">{name}</h3><p class="tile__sub tile__sub--{c}">{sub}</p><p class="tile__s">{txt}</p>{btn("Сайт производителя", url, "line", ext=True)}</article>''' for i, (k, alt, c, country, name, sub, txt, url) in enumerate(tech))
    docs = [("Лицензии и разрешения", "Укажите вид работ и требования закупки, чтобы мы подготовили подходящий комплект.", "Запросить"),
            ("Письма производителей", "Уточните, чьё авторизационное письмо нужно для вашего проекта.", "Запросить"),
            ("Реквизиты компании", "Для подготовки договора направьте запрос от имени вашей организации.", "Контакты")]
    dh = "".join(f'<article class="tile tile--doc{" tile--hot" if i == 1 else ""} rv" style="--d:{i*.08:.2f}s">{numhex(f"{i+1:02d}", "w" if i == 1 else "o")}<b class="tile__t">{t}</b><span class="tile__s">{s}</span>{btn(b, R + "contacts/", "white" if i == 1 else "line")}</article>' for i, (t, s, b) in enumerate(docs))
    return f'''{hero(R, A, "kos-aerial.jpg", crumbs([("Главная", R), ("Партнёры", None)], R), [("Партнёры и", False), ("международное", False), ("сотрудничество", False)],
        "Работаем в сотрудничестве с топовыми производителями оборудования международного класса.",
        [btn("Подобрать оборудование", R + "contacts/")], pos="40% 50%")}

<section class="panel sec">
  {kicker("ПОДБОР ОБОРУДОВАНИЯ")}
  {h2("Технологии", "по задачам")}
  <div class="tiles3 tiles3--tech hscroll">{th}</div>
</section>

<div class="duo2 duo2--case">
  <figure class="panel photo rv"><img src="{A}img/germany-lg.jpg" alt="Команда SBG на очистной станции в Германии" loading="lazy"></figure>
  <section class="panel bignum bignum--b">
    {hexgrid(748, 628, 300, 560, -60, "hexgrid bignum__grid")}
    {kicker("ОБМЕН ОПЫТОМ", True)}
    <h2 class="h2 h2--light bignum__h rv">Знакомство с технологиями в Германии</h2>
    <p class="bignum__s rv">Команда SBG изучила оборудование HUBER SE и Otto Graf GmbH для очистки стоков и водоснабжения.</p>
    {btn("Читать новость", R + "news/germany/", "white", "rv")}
  </section>
</div>

<section class="panel sec">
  {kicker("ДЛЯ ЗАКУПОК И ТЕНДЕРОВ")}
  {h2("Документы", "по запросу")}
  <div class="tiles3 tiles3--doc hscroll">{dh}</div>
</section>'''

# =================== Новости ===================
SHORT = [("kant-aerial.jpg", "g", "Чуйская область", "Завершены работы на СВХ «Кант»", "Бригада SBG забетонировала площадку для большегрузов."),
         ("talas-plant.jpg", "b", "Талас", "Сдан производственный цех", "В новом цехе будут изготавливать железобетонные опоры для энергетической отрасли."),
         ("civil.jpg", "b", "Пахта-Абад", "Капремонт Центра молодёжи", "Команда SBG переоборудовала здание бывшего Дома культуры под Центр молодёжи.")]
DATED = [("kos-plant.jpg", "12.12.2026", "Завершён монтаж КОС для предприятия в Чуйской области", "site"),
         ("design.jpg", "28.11.2026", "Подписано партнёрское соглашение с GRAF (Германия)", "partner"),
         ("talas-poles.jpg", "15.11.2026", "Делегация Минводресурсов КР посетила партнёров: рабочую поездку организовала «Ширин Бизнес Групп»", "company")]
def short_cards(A, cat=True):
    return "".join(f'<article class="post post--short rv" style="--d:{i*.08:.2f}s"{" data-cat=\"site\"" if cat else ""}><span class="post__img"><img src="{A}img/{img}" alt="" loading="lazy"></span><span class="post__d"><svg class="c-{c}"><use href="#hx"/></svg>{reg}</span><span class="post__t">{t}</span><span class="post__x">{s}</span></article>' for i, (img, c, reg, t, s) in enumerate(SHORT))

def news(R, A):
    f = [("all", "Все"), ("partner", "Партнёрство"), ("site", "События на объектах"), ("company", "Компания")]
    chips = "".join(f'<button type="button" class="fchip{" is-on" if k == "all" else ""}" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in f)
    dated = "".join(f'<article class="post rv" style="--d:{i*.08:.2f}s" data-cat="{cat}"><span class="post__img"><img src="{A}img/{img}" alt="" loading="lazy"></span><span class="post__d"><svg class="c-o"><use href="#hx"/></svg>{d}</span><span class="post__t">{t}</span></article>' for i, (img, d, t, cat) in enumerate(DATED))
    return f'''<section class="panel ihead">
  {hexgrid(1872, 474, 300, 1520, 90, "hexgrid ihead__grid")}
  {crumbs([("Главная", R), ("Новости", None)], R, False)}
  {kicker("ПРЕСС-ЦЕНТР")}
  {h2("Новости", "компании", "ihead__t", "h1")}
  <p class="ihead__s rv">Строительство, сдача объектов и международное сотрудничество.</p>
  <div class="fbar rv" data-filter="#newslist" role="group" aria-label="Рубрики">{chips}</div>
</section>

<div id="newslist" class="newslist">
<div class="duo2 duo2--case feat" data-cat="partner">
  <a class="panel photo rv" href="{R}news/germany/"><img src="{A}img/germany-lg.jpg" alt="Команда SBG на очистной станции в Германии" loading="lazy"></a>
  <section class="panel feat__t">
    <span class="pill pill--o rv"><svg><use href="#hx"/></svg>Партнёрство</span>
    <h2 class="feat__h rv"><a href="{R}news/germany/">Команда SBG изучила технологии очистки воды в Германии</a></h2>
    <p class="feat__s rv">Руководство компании познакомилось с оборудованием HUBER SE и Otto Graf GmbH.</p>
    {btn("Читать новость", R + "news/germany/", "orange", "rv")}
  </section>
</div>

<section class="news-sec news-sec--inner" data-cat="site">
  {kicker("СОБЫТИЯ НА ОБЪЕКТАХ")}
  {h2("Коротко", "о проектах", "h2--52")}
  <div class="news">{short_cards(A, False)}</div>
</section>

<section class="news-sec news-sec--inner news-sec--tight">
  <div class="news">{dated}</div>
</section>
<p class="works__empty">В этой рубрике пока нет новостей.</p>
</div>'''

def post(R, A):
    return f'''<section class="panel ihead ihead--post">
  <a class="back hi" href="{R}news/"><span class="back__c"><svg><use href="#i-al"/></svg></span>Все новости</a>
  <div class="ihead__pills rv"><span class="pill pill--o"><svg><use href="#hx"/></svg>Международное сотрудничество</span><span class="pill pill--b"><svg><use href="#hx"/></svg>Водная инфраструктура</span></div>
  <h1 class="h2 ihead__t ihead__t--post rv">Команда SBG изучила технологии <br>очистки воды в Германии</h1>
</section>

<figure class="panel photo photo--wide rv"><img src="{A}img/germany-lg.jpg" alt="Руководство SBG на очистной станции в Германии"></figure>

<section class="panel sec article">
  <div class="article__text">
    <p class="article__lead rv">Руководство Shirin Business Group посетило Германию, чтобы изучить решения HUBER SE и Otto Graf GmbH для водоснабжения и очистки стоков.</p>
    <p class="rv">У производителей разные специализации. HUBER выпускает оборудование для механической очистки стоков и обработки осадка. GRAF разрабатывает системы сбора дождевой воды, резервуары и локальные очистные сооружения.</p>
    <p class="rv">Для SBG это часть работы над проектами в Кыргызстане. Инженеры компании подбирают оборудование для коммунальных сетей и промышленных объектов с учётом задачи заказчика.</p>
    {btn("Партнёры и оборудование", R + "partners/", "line", "rv")}
  </div>
  <aside class="article__card rv">
    <span class="article__img"><img src="{A}img/kos-aerial.jpg" alt="" loading="lazy"></span>
    <p class="pcard__k">ПРОЕКТ ПО ТЕМЕ</p>
    <p class="article__t">Очистная станция в Узгене</p>
    <p class="article__s">Мощность станции — 2 400 м³ в сутки. Посмотрите, какую задачу решала команда SBG.</p>
    {btn("Смотреть проект", R + "portfolio/uzgen/", "orange")}
  </aside>
</section>

<section class="news-sec news-sec--inner">
  {kicker("ЧИТАЙТЕ ТАКЖЕ")}
  <div class="sec__head sec__head--arrows">
    {h2("Другие", "новости", "h2--52")}
    {btn("Все новости", R + "news/", "line", "news__all rv")}
  </div>
  <div class="news">{short_cards(A, False)}</div>
  {btn("Все новости", R + "news/", "line", "news__all news__all--m")}
</section>'''

# =================== Контакты ===================
def contacts(R, A):
    maps = "https://www.google.com/maps/search/?api=1&query=%D0%9E%D1%88%2C+%D1%83%D0%BB.+%D0%A3%D0%B7%D0%B3%D0%B5%D0%BD%D1%81%D0%BA%D0%B0%D1%8F+48"
    steps = ["Инженер свяжется с вами и уточнит задачу.", "Обсудим, какие документы и данные уже есть.", "Определим следующий шаг и необходимость выезда на объект."]
    st = "".join(f'<li class="rv" style="--d:{i*.1:.1f}s"><span>{i+1:02d}</span><p>{t}</p></li>' for i, t in enumerate(steps))
    return f'''<section class="panel ihead ihead--short">
  {hexgrid(1872, 325, 300, 1520, 90, "hexgrid ihead__grid")}
  {crumbs([("Главная", R), ("Контакты", None)], R, False)}
  {kicker("КОНТАКТЫ")}
  {h2("Обсудим", "ваш проект", "ihead__t", "h1")}
</section>

<div class="duo2 duo2--contacts" id="request">
  <section class="panel cpanel">
    {hexgrid(748, 910, 300, 420, -40, "hexgrid cpanel__grid")}
    {kicker("СВЯЗАТЬСЯ НАПРЯМУЮ", True)}
    <dl class="cpanel__list">
      <div class="rv"><dt>Телефон</dt><dd><a class="cpanel__phone" href="tel:+996880722722">+996 880 722 722</a><span class="cpanel__ic"><a class="ic ic--wa" href="https://wa.me/996880722722" target="_blank" rel="noopener" aria-label="WhatsApp"><svg><use href="#i-wa"/></svg></a><a class="ic ic--tg" href="https://t.me/+996880722722" target="_blank" rel="noopener" aria-label="Telegram"><svg><use href="#i-send"/></svg></a><span>WhatsApp и Telegram</span></span></dd></div>
      <div class="rv"><dt>Почта</dt><dd><a href="mailto:shirinbg@mail.ru">shirinbg@mail.ru</a></dd></div>
      <div class="rv"><dt>Адрес</dt><dd>Кыргызстан, г. Ош, ул. Узгенская, 48</dd></div>
      <div class="rv"><dt>Генеральный директор</dt><dd>Бектаева Ырыс Жамгырчыевна</dd></div>
      <div class="rv"><dt>Компания</dt><dd>ОсОО «Ширин Бизнес Групп»</dd></div>
    </dl>
    {btn("Открыть адрес на карте", maps, "white", "rv", ext=True)}
  </section>
  <section class="panel form-panel form-panel--full">
    {kicker("ЗАЯВКА ИНЖЕНЕРУ")}
    {h2("Расскажите", "о задаче", "h2--52")}
    <p class="form__hint rv">Звёздочкой отмечены обязательные поля.</p>
    <form class="form form--lab rv" novalidate data-thanks="{R}thanks/">
      <label class="fld"><span>Ваше имя *</span><input name="name" placeholder="Имя и фамилия" autocomplete="name" required></label>
      <label class="fld"><span>Телефон *</span><input name="phone" type="tel" placeholder="+996" autocomplete="tel" required></label>
      <label class="fld"><span>Организация</span><input name="company" placeholder="Название компании или учреждения" autocomplete="organization"></label>
      <label class="fld"><span>Тип объекта и место строительства</span><input name="object" placeholder="Например, очистная станция в Ошской области"></label>
      <label class="fld fld--w"><span>Что нужно сделать? *</span><textarea name="msg" rows="4" placeholder="Опишите задачу, стадию проекта и примерные объёмы работ." required></textarea></label>
      <label class="attach"><input type="file" name="file" multiple><span class="attach__hx"><svg class="ichex__bg"><use href="#hx"/></svg><svg><use href="#i-plus"/></svg></span><span><b>Прикрепить файл</b><span class="attach__s">Техническое задание, чертёж или фото</span></span></label>
      <label class="form__agree"><input type="checkbox" checked required><span class="form__box"><svg><use href="#i-check"/></svg></span><span>Нажимая кнопку, вы соглашаетесь на обработку персональных данных.</span></label>
      <div class="form__send">
        <button class="btn btn--orange" type="submit">Отправить заявку<span class="btn__c"><svg><use href="#i-ar"/></svg></span></button>
        <span class="form__note" aria-live="polite">Инженер ответит в течение 1 рабочего дня</span>
      </div>
    </form>
  </section>
</div>

<section class="panel steps3">
  {hexgrid(1872, 592, 300, 1240, 250, "hexgrid steps3__grid")}
  {kicker("ПОСЛЕ ЗАЯВКИ", True)}
  <h2 class="h2 h2--light rv">Как пройдёт <span>первая консультация</span></h2>
  <ol class="steps3__list">{st}</ol>
</section>'''

def thanks(R, A):
    steps = ["Инженер свяжется с вами и уточнит задачу.", "Обсудим, какие документы и данные уже есть.", "Определим следующий шаг и необходимость выезда на объект."]
    st = "".join(f'<li class="panel rv{" is-hot" if i == 2 else ""}" style="--d:{i*.1:.1f}s"><span>{i+1:02d}</span><p>{t}</p></li>' for i, t in enumerate(steps))
    return f'''<section class="panel thx">
  {hexgrid(1872, 790, 300, 236, 60, "hexgrid thx__grid")}
  <div class="thx__ic hi" aria-hidden="true"><svg class="thx__g"><use href="#hx"/></svg><svg class="thx__o"><use href="#hx"/></svg><svg class="thx__b"><use href="#hx"/></svg><svg class="thx__ck"><use href="#i-check"/></svg></div>
  <p class="kicker hi" style="--d:.15s">{SOTA}СВЯЗЬ С ИНЖЕНЕРОМ</p>
  <h1 class="thx__t hi" style="--d:.25s">Спасибо, заявка принята</h1>
  <p class="thx__s hi" style="--d:.35s">Инженер SBG свяжется с вами в ближайшее рабочее время. Если хотите дополнить заявку, отправьте материалы на <a href="mailto:shirinbg@mail.ru">shirinbg@mail.ru</a>.</p>
  <div class="thx__btns hi" style="--d:.45s">{btn("На главную", R, "orange")}{btn("Смотреть портфолио", R + "portfolio/", "line")}</div>
</section>
<ol class="thx3">{st}</ol>'''

# =================== Брендбук ===================
# Слайды: assets/brandbook/NN.webp (1920×1358) и t/NN.webp (миниатюры) — из Figma, секция 1881:5491; PDF — assets/docs/sbg-brandbook.pdf
BRANDBOOK = [
 ("Основа", ["Обложка", "О бренде"]),
 ("Логотип", ["Логотип", "Версии логотипа", "Охранное поле", "Минимальный размер", "Логотип на фоне", "Плашка логотипа", "Одноцветная версия", "Чего не делать"]),
 ("Цвет и шрифт", ["Цвета", "Один цвет на носитель", "Шрифт", "Заголовки и текст"]),
 ("Соты и фото", ["Соты", "Размер соты", "Фото", "Объект и сота"]),
 ("Носители", ["Визитка", "Бланк", "Сторис", "Презентация", "Билборд", "Ограждение", "Транспорт", "Спецодежда", "Буклет и бейдж"]),
 ("Мокапы", ["Набор бренда", "Худи, бейдж, брелок", "Сайт на планшете", "Экран в зале", "Папка и бланк", "Визитки", "Набор сверху", "Плакаты", "Раскладка плакатов", "Световые короба", "Сторис в ленте", "Посты", "Профиль"]),
]
def brandbook(R, A):
    total = sum(len(l) for _, l in BRANDBOOK)
    n = 0; slides = []; toc = []
    for g, items in BRANDBOOK:
        li = []
        for t in items:
            n += 1
            lazy = "" if n == 1 else ' loading="lazy"'
            slides.append(f'<li class="bb__slide" id="s{n}"><img src="{A}brandbook/{n:02d}.webp" width="1920" height="1358" alt="{g}: {t}. Слайд {n} из {total}" decoding="async"{lazy}></li>')
            li.append(f'<li><a href="#s{n}" data-bb="{n}"><img src="{A}brandbook/t/{n:02d}.webp" width="320" height="226" alt="" loading="lazy"><span>{n:02d}</span><b>{t}</b></a></li>')
        toc.append(f'<p class="bb__g">{g}</p><ul>{"".join(li)}</ul>')
    pdf = f"{A}docs/sbg-brandbook.pdf"
    mb = round(os.path.getsize(os.path.join(ROOT, "..", "assets", "docs", "sbg-brandbook.pdf")) / 1048576)
    return f'''<section class="panel ihead bbhead">
  {crumbs([("Главная", R), ("Брендбук", None)], R, False)}
  <div class="bbhead__row"><h1 class="h2 hi">Брендбук <span>SBG</span></h1>
  <a class="btn btn--orange hi" style="--d:.1s" href="{pdf}" download>Скачать PDF, {mb} МБ<span class="btn__c"><svg><use href="#i-ar"/></svg></span></a></div>
</section>

<section class="panel bb" aria-roledescription="слайдер" aria-label="Брендбук по слайдам">
  <div class="bb__main">
    <ol class="bb__track" tabindex="0">{"".join(slides)}</ol>
    <div class="bb__bar">
      <button class="bb__b bb__b--prev" type="button" data-bb-prev aria-label="Предыдущий слайд"><svg><use href="#i-ar"/></svg></button>
      <button class="bb__b" type="button" data-bb-next aria-label="Следующий слайд"><svg><use href="#i-ar"/></svg></button>
      <p class="bb__cap" aria-live="polite"><b data-bb-n>1</b> / {total}<span data-bb-t>Обложка</span></p>
      <a class="bb__full" href="{A}brandbook/01.webp" target="_blank" rel="noopener" data-bb-full>Во весь экран</a>
    </div>
  </div>
  <nav class="bb__toc" aria-label="Содержание брендбука">{"".join(toc)}</nav>
</section>'''

PAGES = [
 ("about/", "О компании", "Shirin Business Group — строительно-инжиниринговая компания из Оша: принципы, миссия, стратегия, ресурсы и объекты во всех областях Кыргызстана.", "about/", about),
 ("products/", "Продукты и услуги", "Восемь продуктов SBG: гражданское и промышленное строительство, вода и стоки, гидротехника, энергетика, дороги, проектирование, стройматериалы.", "products/", products),
 ("products/water/", "Водоснабжение и очистка стоков", "Проектируем и строим системы подачи воды, канализации и очистки стоков для городов, сёл и предприятий Кыргызстана.", "products/", water),
 ("portfolio/", "Портфолио", "Объекты SBG: очистные сооружения, производственные здания, дороги, аэродромы и энергетика по всему Кыргызстану.", "portfolio/", portfolio),
 ("portfolio/uzgen/", "Очистные сооружения в Узгене", "Кейс SBG: городская канализационно-очистная станция в Узгене мощностью 2 400 м³ в сутки, 2024–2025.", "portfolio/", uzgen),
 ("partners/", "Партнёры", "Партнёры SBG: HUBER SE, GRAF и Xylem — оборудование для очистки стоков, сбора и перекачки воды. Документы для тендеров по запросу.", "partners/", partners),
 ("news/", "Новости", "Новости Shirin Business Group: строительство, сдача объектов и международное сотрудничество.", "news/", news),
 ("news/germany/", "Команда SBG изучила технологии очистки воды в Германии", "Руководство Shirin Business Group посетило Германию, чтобы изучить решения HUBER SE и Otto Graf GmbH.", "news/", post),
 ("contacts/", "Контакты", "Контакты Shirin Business Group: +996 880 722 722, shirinbg@mail.ru, г. Ош, ул. Узгенская, 48. Заявка инженеру.", "contacts/", contacts),
 ("thanks/", "Заявка принята", "Спасибо, заявка принята — инженер SBG свяжется с вами в ближайшее рабочее время.", None, thanks),
 ("brandbook/", "Брендбук", "Брендбук SBG: логотип, цвета, шрифт, соты, фото и носители фирменного стиля Shirin Business Group.", None, brandbook),
]
if __name__ == "__main__":
    for p in PAGES: page(*p)
