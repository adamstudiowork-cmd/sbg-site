# Общие куски для внутренних страниц v5 (генератор: tools/build_v5_pages.py)
import re, math

def hexgrid(w, h, size, ox=0, oy=0, cls="hexgrid"):
    """Решётка правильных шестигранников (остриём вверх), ширина соты = size."""
    W = size; H = size / 0.866; dy = H * 0.75
    pts = []
    r = 0
    y = oy - H
    while y < h + H:
        x0 = ox - W + (W / 2 if r % 2 else 0)
        x = x0
        while x < w + W:
            cx, cy = x, y
            p = [(cx, cy - H/2), (cx + W/2, cy - H/4), (cx + W/2, cy + H/4), (cx, cy + H/2), (cx - W/2, cy + H/4), (cx - W/2, cy - H/4)]
            pts.append(" ".join(f"{a:.1f},{b:.1f}" for a, b in p))
            x += W
        y += dy; r += 1
    polys = "".join(f'<polygon points="{p}"/>' for p in pts)
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{polys}</svg>'

SOTA = '<span class="sota" aria-hidden="true"><svg><use href="#hx"/></svg><svg><use href="#hx"/></svg><svg><use href="#hx"/></svg></span>'
SOTA_W = '<span class="sota sota--white" aria-hidden="true"><svg><use href="#hx"/></svg><svg><use href="#hx"/></svg><svg><use href="#hx"/></svg></span>'

def kicker(t, light=False, rv=True):
    return f'<p class="kicker{" kicker--light" if light else ""}{" rv" if rv else ""}">{SOTA_W if light else SOTA}{t}</p>'

def h2(a, b="", cls="", tag="h2"):
    soft = f" <span>{b}</span>" if b else ""
    return f'<{tag} class="h2{(" " + cls) if cls else ""} rv">{a}{soft}</{tag}>'

def btn(t, href, kind="white", cls="", ext=False, d=None):
    extra = ' target="_blank" rel="noopener"' if ext else ""
    st = f' style="--d:{d}s"' if d is not None else ""
    return f'<a class="btn btn--{kind}{(" " + cls) if cls else ""}" href="{href}"{extra}{st}>{t}<span class="btn__c"><svg><use href="#i-ar"/></svg></span></a>'

def numhex(n, c="o"):
    return f'<span class="numhex numhex--{c}"><svg><use href="#hx"/></svg><b>{n}</b></span>'

def crumbs(items, R, light=True):
    out = []
    for i, (t, href) in enumerate(items):
        if i: out.append('<span class="crumbs__sep" aria-hidden="true">/</span>')
        if href is None: out.append(f'<span aria-current="page">{t}</span>')
        else: out.append(f'<a href="{href}">{t}</a>')
    return f'<nav class="crumbs{"" if light else " crumbs--dark"} hi" style="--d:.05s" aria-label="Навигация">{"".join(out)}</nav>'

def hero(R, A, img, crumbs_html, lines, lead, btns, tiles=None, tiles_mode="l", pos="50% 50%"):
    hl = "".join(f'<span class="hl{" hl--soft" if soft else ""}"><span style="--d:{.2 + i*.12:.2f}s">{t}</span></span>' for i, (t, soft) in enumerate(lines))
    b = "".join(btns)
    tl = ""
    if tiles:
        lis = "".join(f'<li class="hi" style="--d:{.7 + i*.1:.1f}s">{numhex(f"{i+1:02d}")}<b>{t}</b><span>{s}</span></li>' for i, (t, s) in enumerate(tiles))
        tl = f'<ul class="adv adv--{tiles_mode}" aria-label="Коротко">{lis}</ul>'
    mod = " ihero--row" if tiles and tiles_mode == "row" else ""
    return f'''<div class="hero-wrap ihero-wrap{mod}">
  <section class="panel hero ihero">
    <img class="ihero__img" src="{A}img/{img}" alt="" style="object-position:{pos}" fetchpriority="high">
    <div class="hero__shade ihero__shade" aria-hidden="true"></div>
    {hexgrid(1872, 760, 432, 340, 40, "hexgrid ihero__grid")}
    <div class="hero__glow ihero__glow" aria-hidden="true"></div>
    {crumbs_html}
    <div class="ihero__body">
      <h1 class="hero__title ihero__title">{hl}</h1>
      <p class="hero__lead hi" style="--d:.5s">{lead}</p>
      <div class="hero__btns hi" style="--d:.62s">{b}</div>
    </div>
  </section>
  {tl}
</div>'''

def ctaband(kick, title, text, button, color="blue", note=""):
    n = f'<p class="ctaband__note">{note}</p>' if note else ""
    return f'''<section class="panel ctaband ctaband--{color}">
  {hexgrid(1872, 330, 230, 1500, 60, "hexgrid ctaband__grid")}
  {kicker(kick, True)}
  <h2 class="ctaband__t rv">{title}</h2>
  <div class="ctaband__r rv" style="--d:.1s"><p>{text}</p>{button}{n}</div>
</section>'''
