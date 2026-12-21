#!/usr/bin/env python3
"""Static site generator for the Placent Active site. Run: python3 _src/build.py (from placent-active/)."""
import json, re, html, os, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '_src')
D = json.load(open(SRC + '/data.json'))
MP, CARDS, POSTS, PRODS = D['map'], D['cards'], D['posts'], D['prods']
for _p in POSTS: _p['summ'] = re.sub(r'\s*Rohkem$', '', _p['summ']).strip()
SHOP = 'https://placentactive.ee'
esc = html.escape


def norm(u):
    u = html.unescape(u)
    if u.startswith('//'): u = 'https:' + u
    u = re.sub(r'https://cdn\.shopify\.com/s/files/[^/]+/[^/]+/[^/]+/[^/]+/', 'https://placentactive.ee/cdn/shop/', u)
    u = re.sub(r'[?&](v|width|height|crop)=[^&]*', '', u).rstrip('?&')
    return u


def local(u):
    r = MP.get(norm(u))
    return ('img/' + r) if r else None


def money(v):
    return f"{float(v):.2f}".replace('.', ',') + ' €'


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w').write(content)


# ---------- shared shell ----------
NAV = [
    ('pood.html', 'E-pood'), ('platsenta-ekstrakt.html', 'Platsentaekstrakt'),
    ('juuksehooldusrutiin.html', 'Rutiin'), ('kkk.html', 'KKK'),
    ('blogi.html', 'Blogi'), ('meie-lugu.html', 'Meie lugu'), ('rituaal.html', 'Rituaal'),
]
GUIDES = [
    ('juuksehooldusrutiin.html', 'Juuksehooldusrutiin: kolm sammu'),
    ('seerumi-juhend.html', 'Seerum: pakendid ja kasutamine'),
    ('ampullide-kasutamine.html', 'Kuidas kasutada ampulle?'),
    ('sampooni-valimine.html', 'Šampoon: 250 ml või 500 ml?'),
    ('palsami-valimine.html', 'Palsam: valimine ja kasutamine'),
]


INTRO = '''<div class="intro" id="intro" aria-hidden="true"><i class="ic ic-l"></i><i class="ic ic-r"></i><div class="in-dust"></div><i class="in-glow"></i><i class="in-vline"></i>
<div class="intro-c"><span class="logo-gold intro-logo" style="--logo:url(__P__img/PA-logo.png)"></span><b class="intro-line"></b>
<ol class="in-steps"><li><em>I</em><span>Puhasta</span></li><li><em>II</em><span>Toida</span></li><li><em>III</em><span>Elusta</span></li></ol>
<p class="intro-tag">Kolm sammu · Üks rituaal</p></div>
<button class="intro-skip" type="button">Jäta vahele</button></div>
<script>(function(){var d=document.documentElement,i=document.getElementById('intro');try{if(sessionStorage.getItem('pa-intro')||matchMedia('(prefers-reduced-motion:reduce)').matches){i.remove();return}}catch(e){}
d.classList.add('intro-on');var du=i.querySelector('.in-dust');for(var k=0;k<46;k++){var s=document.createElement('s'),z=1+Math.random()*3;s.style.cssText='left:'+Math.random()*100+'%;top:'+(55+Math.random()*50)+'%;width:'+z+'px;height:'+z+'px;animation-delay:'+(Math.random()*5).toFixed(2)+'s;animation-duration:'+(4+Math.random()*4).toFixed(2)+'s';du.appendChild(s)}
var t;function end(){if(!i.parentNode)return;clearTimeout(t);i.classList.add('out');d.classList.remove('intro-on');try{sessionStorage.setItem('pa-intro','1')}catch(e){}setTimeout(function(){i.remove()},2000)}
t=setTimeout(end,7600);i.querySelector('.intro-skip').onclick=end;})();</script>'''

def shell(depth, title, desc, body, current='', hero_home=False, og=None, extra_css='', extra_js='', body_class=''):
    P = '../' * depth
    nav = ''.join(f'<a href="{P}{h}"{" aria-current=page" if h == current else ""}>{t}</a>' for h, t in NAV)
    mnav = nav + f'<a href="{P}kontakt.html">Kontakt</a><a href="{P}edasimuujad.html">Edasimüüjad</a>'
    return f'''<!doctype html>
<html lang="et">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#52171c">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">{f'<meta property="og:image" content="{og}">' if og else ''}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400;1,500&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="icon" href="{P}img/favicon.png">
<link rel="stylesheet" href="{P}style.css">
{extra_css and f'<link rel="stylesheet" href="{P}{extra_css}">'}
</head>
<body{(' class="' + ('home ' if hero_home else '') + body_class + '"') if (hero_home or body_class) else ''}>
{INTRO.replace('__P__',P) if hero_home else ''}
<a class="skip" href="#main">Jäta vahele ja tutvu sisuga</a>
<div class="bar">TASUTA tarne pakiautomaati alates 45 € · 60 päeva tasuta tagastusõigus · Osta kohe, maksa hiljem</div>
<header class="nav" id="nav">
  <a class="logo" href="{P}index.html" aria-label="Placent Active"><span class="logo-gold" role="img" aria-label="Placent Active" style="--logo:url({P}img/PA-logo.png)"></span></a>
  <nav aria-label="Peamenüü">{nav}</nav>
  <a class="lang" href="__LANG__" hreflang="en" lang="en" aria-label="English">EN</a>
  <a class="btn btn-sm" href="{P}pood.html">OSTA</a>
  <button class="burger" id="burger" aria-label="Menüü" aria-expanded="false"><span></span><span></span></button>
</header>
<div class="mnav" id="mnav">{mnav}</div>
<main id="main">
{body}
</main>
<footer class="footer">
  <div class="foot-grid">
    <div><span class="logo-gold sm" role="img" aria-label="Placent Active" style="--logo:url({P}img/PA-logo.png)"></span>
      <p>Juuksehooldus platsentaekstraktiga. Valmistatud Itaalias. Apteekrite soovitus aastast 2008.</p></div>
    <div><h4>Pood</h4><a href="{P}pood.html">Kõik tooted</a><a href="{P}tooted/juuksekasvu-enimmuudud.html">Enimmüüdud komplekt</a><a href="{P}tooted/juuksekasvu-seerum.html">Seerum</a><a href="{P}edasimuujad.html">Edasimüüjad</a></div>
    <div><h4>Juhendid</h4>{''.join(f'<a href="{P}{h}">{t}</a>' for h, t in GUIDES)}<a href="{P}kkk.html">KKK</a></div>
    <div><h4>Info</h4><a href="{P}rituaal.html">Rituaal</a><a href="{P}meie-lugu.html">Meie lugu</a><a href="{P}blogi.html">Blogi</a><a href="{P}kontakt.html">Kontakt</a><a href="{P}loosi-tingimused.html">Jõululoosi tingimused</a></div>
  </div>
  <p class="legal">Placent Store OÜ · Registrikood 17654102 · Pärnu mnt 18, 10141 Tallinn · <a href="mailto:info@placentactive.ee">info@placentactive.ee</a> · Klienditugi: E–R kell 10:00–16:00</p>
</footer>
<script src="{P}script.js"></script>
{extra_js and f'<script src="{P}{extra_js}"></script>'}
</body>
</html>
'''


def subhero(P, crumbs, title, lead=''):
    c = ' <i>/</i> '.join(f'<a href="{P}{h}">{t}</a>' if h else f'<span>{t}</span>' for h, t in crumbs)
    return f'''<section class="subhero">
  <canvas id="silk" aria-hidden="true"></canvas><div class="hero-grain" aria-hidden="true"></div>
  <div class="wrap"><p class="crumbs">{c}</p><h1 class="sub-title">{title}</h1>{f'<p class="sub-lead">{lead}</p>' if lead else ''}</div>
</section>'''


def inbank(P):
    img = MP[norm('https://placentactive.ee/cdn/shop/files/inBank_kodulehe_banner_2_desktop.jpg')]
    return f'''<aside class="ad" aria-label="Reklaam: Osta kohe, maksa hiljem">
  <div class="ad-card">
    <a class="ad-img" href="{P}kkk.html#maksmine"><img src="{P}img/{img}" alt="Inbank: osta kohe, maksa hiljem — 0% intress, 0% lisatasu, 0 € tagasiraha" loading="lazy" width="600" height="600"></a>
    <div class="ad-copy">
      <p class="eyebrow">Inbank</p>
      <h2 class="display">Osta kohe, <em>maksa hiljem!</em></h2>
      <p>Kvaliteetne juuksehooldus peab kõigile kättesaadav olema. Vali maksmisel Inbank maksa hiljem — ilma lisatasudeta.</p>
      <ul><li>Maksa 30 päeva jooksul, ilma lisatasudeta</li><li>Maksa 3-s võrdses osas — esimene makse järgneval kuul, 0% intress</li></ul>
      <a class="btn btn-light" href="{P}kkk.html#maksmine">LOE LÄHEMALT</a>
    </div>
  </div>
</aside>'''


def ship_ad():
    return '''<div class="usp"><div><b>TASUTA tarne</b><span>pakiautomaati alates 45 €</span></div><div><b>60 päeva</b><span>tasuta tagastusõigus</span></div><div><b>Osta kohe, maksa hiljem</b><span>ilma lisatasudeta (Inbank)</span></div><div><b>Tarne kuni 3 tööpäeva</b><span>laos olevatele toodetele</span></div></div>'''


def video(P, name, cap=''):
    return f'<figure class="vid"><video muted loop playsinline preload="none" poster="{P}vid/{name}.jpg" data-src="{P}vid/{name}.mp4" aria-label="{esc(cap)}"></video>{f"<figcaption>{esc(cap)}</figcaption>" if cap else ""}</figure>'


# ---------- products ----------
BY = {p['handle']: p for p in PRODS}
SLUGMAP = {}


def pimgs(p):
    out = []
    for i in p['images']:
        l = local(i['src'])
        if l: out.append(l)
    return out


def short(p):
    t = p['title']
    return t


def card(P, p, tag=None):
    imgs = pimgs(p)
    v = p['variants'][0]
    cmp_ = v.get('compare_at_price')
    price = f'<b>{money(v["price"])}</b>' + (f'<s>{money(cmp_)}</s>' if cmp_ else '')
    tg = tag or ('Soodushind' if cmp_ else '')
    sub = ''
    m = re.search(r'\((.*?)\)$', p['title'])
    return f'''<article class="product reveal">
  <a href="{P}tooted/{p['handle']}.html"><div class="pic"><img src="{P}{imgs[0]}" alt="{esc(p['title'])}" loading="lazy" width="600" height="600">{f'<img class="alt" src="{P}{imgs[1]}" alt="" loading="lazy">' if len(imgs) > 1 else ''}</div></a>
  {f'<span class="tag">{tg}</span>' if tg else ''}
  <h3><a href="{P}tooted/{p['handle']}.html">{esc(p['title'])}</a></h3>
  <div class="price">{price}</div>
  <a class="btn btn-sm btn-dark" href="{P}tooted/{p['handle']}.html">VAATA TOODET</a>
</article>'''


def parse_reviews(handle):
    f = f'{SRC}/txt/products_{handle}.txt'
    if not os.path.exists(f): return None, []
    L = open(f).read().split('\n')
    rating = None
    revs = []
    for i, l in enumerate(L):
        m = re.match(r'Overall rating: ([\d.]+) / 5 from (\d+) reviews', l)
        if m: rating = (round(float(m.group(1)), 1), int(m.group(2)))
        if l.startswith('"') and l.endswith('"') and i + 1 < len(L) and L[i + 1].startswith('—'):
            who = re.match(r'— (.+?) \((\d)/5\)', L[i + 1])
            if who and len(l) > 40: revs.append((l.strip('"'), who.group(1), int(who.group(2))))
    return rating, revs[:6]


def accordion_blocks(handle):
    f = f'{SRC}/txt/products_{handle}.txt'
    if not os.path.exists(f): f = f'{SRC}/txt/products_juuksekasvu-enimmuudud.txt'
    t = open(f).read()
    def sect(a, b):
        m = re.search(r'\n' + a + r'\nexpand_more\n(.*?)\n' + b, t, re.S)
        return m.group(1).strip() if m else ''
    return sect('Kasutamine', 'Koostisosad'), sect('Koostisosad', 'Säilivus'), sect('Säilivus', 'Osta kohe')


def product_page(p):
    P = '../'
    h = p['handle']
    imgs = pimgs(p)
    v = p['variants'][0]
    cmp_ = v.get('compare_at_price')
    body_html = p['body_html']
    first_p = re.search(r'<p>(.*?)</p>', body_html, re.S)
    lead = re.sub(r'<[^>]+>', '', first_p.group(1)) if first_p else ''
    use, ingr, shelf = accordion_blocks(h)
    def paras(t): return ''.join(f'<p>{esc(x)}</p>' for x in t.split('\n') if x.strip())
    rating, revs = parse_reviews(h)
    thumbs = ''.join(f'<button class="th{" on" if i == 0 else ""}" data-i="{i}" aria-label="Pilt {i + 1}"><img src="{P}{x}" alt="" loading="lazy"></button>' for i, x in enumerate(imgs))
    gallery = f'''<div class="gallery"><div class="gmain"><img id="gmain" src="{P}{imgs[0]}" alt="{esc(p['title'])}" width="900" height="900"></div><div class="gthumbs">{thumbs}</div></div>'''
    rv = ''
    if revs:
        rv = f'''<section class="section prod-reviews"><div class="wrap"><p class="eyebrow dark">Arvustused</p><h2 class="display">{rating[0]} / 5 <em>{rating[1]} arvustuse põhjal</em></h2><div class="rev-grid">''' + ''.join(
            f'<figure class="rev reveal"><div class="stars" aria-label="{n} / 5">{"★" * n}</div><blockquote>{esc(q)}</blockquote><figcaption>— {esc(who)}</figcaption></figure>' for q, who, n in revs) + '</div></div></section>'
    others = [x for x in PRODS if x['handle'] != h][:4]
    rel = f'''<section class="section shop"><div class="wrap"><p class="eyebrow dark">Sulle võib meeldida</p><h2 class="display">Teised <em>tooted</em></h2><div class="products">{''.join(card(P, x) for x in others)}</div></div></section>'''
    price = f'<b>{money(v["price"])}</b>' + (f'<s>{money(cmp_)}</s><span class="save">−{round((1 - float(v["price"]) / float(cmp_)) * 100)}%</span>' if cmp_ else '')
    main = f'''<section class="subhero small"><canvas id="silk" aria-hidden="true"></canvas><div class="hero-grain"></div><div class="wrap"><p class="crumbs"><a href="{P}index.html">Pealeht</a> <i>/</i> <a href="{P}pood.html">E-pood</a> <i>/</i> <span>{esc(p['title'])}</span></p></div></section>
<section class="pdp"><div class="wrap two pdp-grid">
  {gallery}
  <div class="pinfo">
    <h1>{esc(p['title'])}</h1>
    <div class="price big">{price}</div>
    <p class="lead">{esc(lead)}</p>
    <ul class="perks"><li><b>Platsentaekstrakt</b> toetab juuste kasvu</li><li><b>Siidiproteiin</b> lisab pehmust ja läiget</li><li><b>Aminohapped</b> ennetavad murdumist</li></ul>
    <a class="btn btn-dark btn-block" href="{SHOP}/products/{h}">OSTA PLACENTACTIVE.EE POEST</a>
    <p class="fine">Laos · tarneaeg kuni 3 tööpäeva · TASUTA tarne pakiautomaati alates 45 € · 60 päeva tasuta tagastusõigus</p>
    <div class="rte">{body_html}</div>
    <details open><summary>Kasutamine</summary><div>{paras(use)}</div></details>
    <details><summary>Koostisosad</summary><div>{paras(ingr)}</div></details>
    <details><summary>Säilivus</summary><div>{paras(shelf)}</div></details>
    <details><summary>Osta kohe, maksa hiljem!</summary><div><p>Kvaliteetne juuksehooldus peab kõigile kättesaadav olema, seega saad vajadusel meie toodete eest maksta ka hiljem. Selleks vali maksmisel Inbank maksa hiljem platvorm.</p><p>• Maksa 30 päeva jooksul, ilma lisatasudeta.<br>• Maksa 3-s võrdses osas, ilma lisatasudeta. Esimene makse on järgneval kuul ja 0% intress.</p></div></details>
  </div>
</div></section>
{ship_ad()}
{rv}
{inbank(P)}
{rel}'''
    return shell(1, f'{p["title"]} — Placent Active', lead or p['title'], main, 'pood.html', og=None)


# ---------- generic text pages ----------
def read_lines(name):
    t = open(f'{SRC}/txt/{name}.txt').read().split('\nIMGS:')[0]
    return [x for x in t.split('\n') if x.strip()]


def is_heading(l, nxt):
    return len(l) < 70 and not re.search(r'[.!:;]$', l) and nxt is not None and len(nxt) > 40


NOTE = 'Oluline teada'


def guide_page(slug, aside_img=None, aside_video=None, eyebrow='Hooldusjuhend'):
    L = read_lines('pages_' + slug)
    P = ''
    title, lead = L[0], L[1]
    body, prods, note, i = [], [], [], 2
    mode = 'body'
    others = []
    while i < len(L):
        l = L[i]; nxt = L[i + 1] if i + 1 < len(L) else None
        if l == 'Vaata tooteid': mode = 'prods'
        elif l == NOTE: mode = 'note'
        elif l.startswith('Teised hooldusjuhendid'): mode = 'others'
        elif mode == 'body':
            body.append(f'<h2>{esc(l)}</h2>' if is_heading(l, nxt) else f'<p>{esc(l)}</p>')
        elif mode == 'prods': prods.append(l)
        elif mode == 'note': note.append(l)
        i += 1
    plink = {'seerum': 'juuksekasvu-seerum', 'šampoon': 'placent-active-juuksekasvu-sampoon', 'palsam': 'juuksekasvu-palsam', 'enimm': 'juuksekasvu-enimmuudud', 'stardi': 'juuksekasvu-stardikomplekt', 'kuur': 'juuksekasvu-seerumikuur'}
    def target(t):
        tl = t.lower()
        if '6-kuud' in tl: return 'suur-juuksekasvu-seerumi-kuur'
        if 'kuur' in tl: return 'juuksekasvu-seerumikuur'
        if '500' in tl and 'šampoon' in tl: return 'juuksekasvu-sampoon500ml'
        if '500' in tl and 'palsam' in tl: return 'juuksekasvu-palsam-500-ml-pumbaga-pudel'
        if 'enimm' in tl: return 'juuksekasvu-enimmuudud'
        if 'stardi' in tl: return 'juuksekasvu-stardikomplekt'
        if 'seerum' in tl: return 'juuksekasvu-seerum'
        if 'šampoon' in tl: return 'placent-active-juuksekasvu-sampoon'
        if 'palsam' in tl: return 'juuksekasvu-palsam'
        return 'juuksekasvu-enimmuudud'
    pcards = ''.join(card('', BY[target(t)]) for t in prods if target(t) in BY)
    media = ''
    if aside_video: media = video('', aside_video, '')
    elif aside_img: media = f'<img class="aside-img" src="img/l/{aside_img}.jpg" alt="" loading="lazy">'
    gl = ''.join(f'<a href="{h}">{t}</a>' for h, t in GUIDES if h != slug + '.html')
    main = f'''{subhero('', [('index.html', 'Pealeht'), (None, 'Hooldusjuhendid')], esc(title), esc(lead))}
<section class="section"><div class="wrap two article-grid">
  <div class="prose reveal">{''.join(body)}</div>
  <div class="reveal">{media}</div>
</div></section>
{f'<section class="section shop"><div class="wrap"><p class="eyebrow dark">Vaata tooteid</p><div class="products">{pcards}</div></div></section>' if pcards else ''}
<section class="section"><div class="wrap">
  <div class="notice reveal"><h3>{NOTE}</h3>{''.join(f'<p>{esc(x)}</p>' for x in note)}</div>
  <div class="more-guides reveal"><h3>Teised hooldusjuhendid</h3>{gl}</div>
</div></section>
{inbank('')}'''
    return shell(0, f'{title} — Placent Active', lead, main, slug + '.html')


def kkk_page():
    L = read_lines('pages_kkk')
    P = ''
    qa, q, a = [], None, []
    for l in L[1:]:
        if l == 'Edasimüüjad': continue
        if l.endswith('?') and len(l) < 120:
            if q: qa.append((q, a))
            q, a = l, []
        else: a.append(l)
    if q: qa.append((q, a))
    items = ''.join(f'<details{" id=maksmine" if "makseviisid" in q else ""}><summary>{esc(q)}</summary><div>{"".join(f"<p>{esc(x)}</p>" for x in a)}</div></details>' for q, a in qa)
    main = f'''{subhero('', [('index.html', 'Pealeht'), (None, 'KKK')], 'Korduma kippuvad küsimused', 'Placent Active tooted ja kasutamine')}
<section class="section"><div class="wrap two article-grid">
  <div class="faq reveal">{items}<p class="fine"><a href="edasimuujad.html">Edasimüüjad →</a> · <a href="kontakt.html">Küsi meilt →</a></p></div>
  <div class="reveal"><img class="aside-img" src="img/l/serum-girl.jpg" alt="" loading="lazy">{video('', 'serum-pour', 'Seerumi kasutamine')}</div>
</div></section>
{inbank('')}'''
    return shell(0, 'KKK — Placent Active tooted ja kasutamine', 'Korduma kippuvad küsimused Placent Active toodete, kasutamise, tarne ja maksete kohta.', main, 'kkk.html')


def simple_pages():
    # Meie lugu
    L = read_lines('pages_meie-lugu')
    secs = [(L[i], L[i + 1]) for i in range(2, len(L) - 1, 2)]
    sec_html = ''.join(f'<div class="reveal"><h2>{esc(h)}</h2><p>{esc(t)}</p></div>' for h, t in secs if not h.startswith('Tutvu'))
    main = f'''{subhero('', [('index.html', 'Pealeht'), (None, 'Meie lugu')], 'Meie lugu', esc(L[1]))}
<section class="section"><div class="wrap two article-grid"><div class="prose">{sec_html}<p><a class="link-dark" href="juuksehooldusrutiin.html">Tutvu hooldusrutiiniga →</a> · <a class="link-dark" href="kkk.html">Korduma kippuvad küsimused →</a></p></div>
<div class="reveal"><img class="aside-img" src="img/l/wash.jpg" alt="" loading="lazy">{video('', 'hair-flow', 'Placent Active juuksehooldus')}</div></div></section>
{ship_ad()}{inbank('')}'''
    write('meie-lugu.html', shell(0, 'Meie lugu — Placent Active', L[1], main, 'meie-lugu.html'))
    # Platsentaekstrakt
    L = read_lines('pages_platsenta-ekstrakt')
    main = f'''{subhero('', [('index.html', 'Pealeht'), (None, 'Platsentaekstrakt')], 'Platsentaekstrakt Placent Active koostises')}
<section class="section"><div class="wrap two article-grid"><div class="prose reveal"><p class="big">{esc(L[1])}</p><p>{esc(L[2])}</p>
<h2>Koostisosad lühidalt</h2>
<p><b>Platsentaekstrakt</b> — looduslikud kasvufaktorid, aminohapped, valgud ja vitamiinid.</p><p><b>Keratiin</b> — tugevdab juukseid ning muudab need siledamaks ja elastsemaks.</p><p><b>Siidiproteiin</b> — niisutab, ennetab kuivust ja taltsutab kahu.</p><p><b>Glütseriin</b> — hoiab juuste niiskustasakaalu.</p>
<p><a class="link-dark" href="seerumi-juhend.html">Seerumi juhend →</a></p></div>
<div class="reveal"><img class="aside-img" src="img/l/ampoules-box.jpg" alt="Placent Active seerumiampullid" loading="lazy"><img class="aside-img" src="img/l/ampoules.jpg" alt="" loading="lazy"></div></div></section>
{inbank('')}'''
    write('platsenta-ekstrakt.html', shell(0, 'Platsentaekstrakt — Placent Active', L[1], main, 'platsenta-ekstrakt.html'))
    # Kontakt
    main = f'''{subhero('', [('index.html', 'Pealeht'), (None, 'Kontakt')], 'Klienditugi ja kontakt', 'Küsimused toodete või tellimuste kohta: info@placentactive.ee. Võid kasutada ka allolevat kontaktivormi.')}
<section class="section"><div class="wrap two"><div class="reveal contact-card"><h2>Aljona Gorbatškova</h2><p>Placent Active'i asutaja</p><p><a href="mailto:info@placentactive.ee">info@placentactive.ee</a></p><h3>Müüja andmed</h3><p>Placent Store OÜ<br>Registrikood 17654102<br>Pärnu mnt 18, 10141 Tallinn<br>info@placentactive.ee</p><p>Klienditugi: E–R kell 10:00–16:00</p></div>
<form class="reveal cform" onsubmit="event.preventDefault();this.querySelector('button').textContent='TÄNAME!'"><h2>Saada sõnum</h2><p>Täida allolev vorm ja vastame sulle esimesel võimalusel.</p><label>Nimi *<input required name="n" autocomplete="name"></label><label>E-post *<input required type="email" name="e" autocomplete="email"></label><label>Telefon<input type="tel" name="t" autocomplete="tel"></label><label>Sõnum *<textarea required rows="5" name="m"></textarea></label><button class="btn btn-dark">SAADA</button></form></div></section>'''
    write('kontakt.html', shell(0, 'Kontakt — Placent Active', 'Klienditugi ja kontakt.', main, ''))
    # Edasimüüjad
    main = f'''{subhero('', [('index.html', 'Pealeht'), (None, 'Edasimüüjad')], 'Placent Active edasimüüjad', 'Placent Active tooteid saad tellida meie veebipoest. Allpool on avaliku tootevaliku järgi kontrollitud edasimüüja.')}
<section class="section"><div class="wrap"><div class="notice reveal"><h3>Apotheka — Placent Activ Milano</h3><p>Edasimüüja pakend, hind ja saadavus võivad erineda meie veebipoest. Kontrolli neid enne ostu. Meie praegune seerumipakend on 15 ampulli × 5 ml; vanema pakendi juhised ei pruugi sellele sobida.</p><p><a href="mailto:info@placentactive.ee">info@placentactive.ee</a></p></div></div></section>'''
    write('edasimuujad.html', shell(0, 'Edasimüüjad — Placent Active', 'Placent Active edasimüüjad.', main, ''))
    # Loosi tingimused
    L = read_lines('pages_loosi-tingimused')
    out, i = [], 2
    body = L[2:]
    for j, l in enumerate(body):
        nxt = body[j + 1] if j + 1 < len(body) else None
        out.append(f'<h2>{esc(l)}</h2>' if (len(l) < 40 and not l.endswith('.') and nxt) else f'<p>{esc(l)}</p>')
    main = f'''{subhero('', [('index.html', 'Pealeht'), (None, 'Loosi tingimused')], esc(L[0]), esc(L[2] if False else L[1]))}
<section class="section"><div class="wrap"><div class="prose narrow reveal">{''.join(out[1:])}</div></div></section>'''
    write('loosi-tingimused.html', shell(0, L[0] + ' — Placent Active', L[1], main, ''))


# ---------- blog ----------
def clean_body(b, depth):
    P = '../' * depth
    b = re.sub(r'<!--.*?-->', '', b, flags=re.S)
    b = re.sub(r'\s(class|style|lang|dir|data-[a-z-]+)="[^"]*"', '', b)
    b = re.sub(r'</?span[^>]*>', '', b)
    b = re.sub(r'<(p|h\d)[^>]*>(\s|&nbsp;|\xa0|<br\s*/?>)*</\1>', '', b)
    b = re.sub(r'<h1', '<h2', b); b = re.sub(r'</h1>', '</h2>', b)
    def img(m):
        l = local(m.group(1))
        return f'src="{P}{l}" loading="lazy"' if l else m.group(0)
    b = re.sub(r'src="([^"]+)"', img, b)
    b = re.sub(r'href="https?://placentactive\.ee/products/([^"?#]+)[^"]*"', lambda m: f'href="{P}tooted/{m.group(1)}.html"', b)
    b = re.sub(r'href="https?://placentactive\.ee/collections/[^"]*"', f'href="{P}pood.html"', b)
    b = re.sub(r'href="https?://placentactive\.ee/pages/([^"?#]+)[^"]*"', lambda m: f'href="{P}{m.group(1).replace("contact","kontakt").replace("kkk","kkk").replace("edasimuujad","edasimuujad")}.html"', b)
    b = re.sub(r'href="/products/([^"?#]+)[^"]*"', lambda m: f'href="{P}tooted/{m.group(1)}.html"', b)
    b = re.sub(r'href="/pages/([^"?#]+)[^"]*"', lambda m: f'href="{P}{m.group(1).replace("contact","kontakt")}.html"', b)
    b = re.sub(r'href="/(?:collections|blogs)/[^"]*"', f'href="{P}pood.html"', b)
    b = re.sub(r'<h2>[^<]*</h2>', lambda m: m.group(0), b, count=0)
    return b


ET_MONTHS = ['jaanuar', 'veebruar', 'märts', 'aprill', 'mai', 'juuni', 'juuli', 'august', 'september', 'oktoober', 'november', 'detsember']


def edate(d):
    y, m, dd = d.split('-')
    return f'{int(dd)}. {ET_MONTHS[int(m) - 1]} {y}'


def blog_pages():
    cards = []
    for p in POSTS:
        img = local(CARDS.get(p['slug'], '')) if CARDS.get(p['slug']) else None
        cards.append((p, img))
    grid = ''.join(f'''<article class="post reveal"><a href="blogi/{p['slug']}.html">{f'<div class="pic"><img src="{img}" alt="" loading="lazy"></div>' if img else ''}</a><time>{edate(p['pub'])}</time><h3><a href="blogi/{p['slug']}.html">{esc(p['title'])}</a></h3><p>{esc((p['summ'] or '')[:170])}{'…' if len(p['summ']) > 170 else ''}</p><a class="more" href="blogi/{p['slug']}.html">Loe edasi →</a></article>''' for p, img in cards)
    main = f'''{subhero('', [('index.html', 'Pealeht'), (None, 'Blogi')], 'Blogi', 'Juuksehooldus, juuksekasv ja nipid — Placent Active kogemusest.')}
<section class="section"><div class="wrap"><div class="posts">{grid}</div></div></section>
{inbank('')}'''
    write('blogi.html', shell(0, 'Blogi — Placent Active', 'Juuksehooldus, juuksekasv ja nipid.', main, 'blogi.html'))
    for k, (p, img) in enumerate(cards):
        nxt = cards[(k + 1) % len(cards)][0]
        rel = ''.join(f'<a href="{c["slug"]}.html">{esc(c["title"])}</a>' for c, _ in cards if c['slug'] != p['slug'])[:0]
        more = ''.join(f'<article class="post"><a href="{c["slug"]}.html">{f'<div class="pic"><img src="../{im}" alt="" loading="lazy"></div>' if im else ""}</a><h3><a href="{c["slug"]}.html">{esc(c["title"])}</a></h3></article>' for c, im in cards if c['slug'] != p['slug'])
        more = ''.join(re.findall(r'<article.*?</article>', more, re.S)[:3])
        body = clean_body(p['body'], 1)
        body = re.sub(r'^\s*<h2>.*?</h2>', '', body, count=1, flags=re.S)  # title is in hero
        main = f'''{subhero('../', [('index.html', 'Pealeht'), ('blogi.html', 'Blogi'), (None, 'Artikkel')], esc(p['title']), f'{edate(p["pub"])} · Aljona Gorbatškova')}
<section class="section"><div class="wrap"><article class="prose narrow article">{f'<img class="article-hero" src="../{img}" alt="" width="1000" height="1000">' if img else ''}{body}
<div class="notice"><p>Kosmeetiline hooldus ei asenda juuste väljalangemise põhjuse hindamist. Märkimisväärse väljalangemise korral pöördu arsti poole.</p></div></article></div></section>
<section class="section shop"><div class="wrap"><p class="eyebrow dark">Tooted</p><h2 class="display">Placent Active <em>juuksehooldus</em></h2><div class="products">{''.join(card('../', BY[h]) for h in ['juuksekasvu-enimmuudud', 'juuksekasvu-seerum', 'juuksekasvu-stardikomplekt', 'vaike-sampooni-palsami-komplekt'])}</div></div></section>
<section class="section"><div class="wrap"><p class="eyebrow dark">Veel blogis</p><div class="posts three">{more.replace('href="', 'href="')}</div></div></section>
{inbank('../')}'''
        write(f'blogi/{p["slug"]}.html', shell(1, p['title'] + ' — Placent Active', p['summ'][:155] or p['title'], main, 'blogi.html', og=None))


# ---------- shop ----------
def shop_page():
    sets = [p for p in PRODS if p['product_type'] == 'Set']
    singles = [p for p in PRODS if p['product_type'] != 'Set']
    sets.sort(key=lambda p: float(p['variants'][0]['price']))
    main = f'''{subhero('', [('index.html', 'Pealeht'), (None, 'E-pood')], 'Kõik <em>tooted</em>', 'Laos olevate toodete tarneaeg kuni 3 tööpäeva.')}
{ship_ad()}
<section class="section shop"><div class="wrap">
<p class="eyebrow dark">Komplektid</p><h2 class="display">Leia oma <em>hooldusrutiin</em></h2>
<div class="products">{''.join(card('', p) for p in sets)}</div></div></section>
{inbank('')}
<section class="section"><div class="wrap">
<p class="eyebrow dark">Üksiktooted</p><h2 class="display">Šampoon, palsam <em>ja seerum</em></h2>
<div class="products">{''.join(card('', p) for p in singles)}</div></div></section>'''
    write('pood.html', shell(0, 'E-pood — Placent Active', 'Placent Active juuksekasvu šampoon, palsam, seerum ja komplektid.', main, 'pood.html'))


# ---------- home ----------
def home():
    m = open(SRC + '/home_main.html').read()
    # relink
    m = re.sub(r'https://placentactive\.ee/products/([a-z0-9-]+)', r'tooted/\1.html', m)
    m = m.replace('https://placentactive.ee/collections/koik-tooted', 'pood.html')
    m = m.replace('https://placentactive.ee/pages/platsenta-ekstrakt', 'platsenta-ekstrakt.html')
    m = m.replace('href="#poed"', 'href="pood.html"')
    # extra sections
    vids = f'''<section class="section videos" id="video">
  <div class="wrap"><p class="eyebrow reveal">Näe ise</p><h2 class="display reveal">Placent Active <em>liikumises</em></h2></div>
  <div class="vid-row">{video('', 'serum-pour', 'Seerumikarp ja ampullid')}{video('', 'growth-5-weeks', '')}{video('', 'hair-flow', 'Pehmed, terved juuksed')}{video('', 'box-black', 'Hair care vials')}</div>
</section>'''
    gallery = f'''<section class="section gal">
  <div class="wrap"><p class="eyebrow dark reveal">Tulemused</p><h2 class="display reveal">Enne ja <em>pärast</em></h2></div>
  <div class="gal-row">{''.join(f'<figure class="reveal"><img src="img/l/{n}.jpg" alt="{a}" loading="lazy"></figure>' for n, a in [('blonde-before-after', 'Enne ja pärast — heledad juuksed'), ('red-before-after', 'Enne ja pärast — punased juuksed'), ('men-before-after', 'Enne ja pärast — peanahk'), ('wash', 'Šampooni kasutamine'), ('serum-girl', 'Seerumi pealekandmine'), ('comb', 'Siidised juuksed')])}</div>
  <div class="wrap"><p class="fine">Tulemused on individuaalsed.</p></div>
</section>'''
    blog = f'''<section class="section"><div class="wrap"><p class="eyebrow dark reveal">Blogi</p><h2 class="display reveal">Juuksehoolduse <em>nipid</em></h2>
  <div class="posts three">{''.join(f'<article class="post reveal"><a href="blogi/{p["slug"]}.html"><div class="pic"><img src="{local(CARDS[p["slug"]])}" alt="" loading="lazy"></div></a><time>{edate(p["pub"])}</time><h3><a href="blogi/{p["slug"]}.html">{esc(p["title"])}</a></h3></article>' for p in POSTS[:3])}</div>
  <p style="margin-top:2rem"><a class="link-dark" href="blogi.html">Kõik artiklid →</a></p></div></section>'''
    m = m.replace('<!-- JOURNEY + POND RIPPLE -->', inbank('') + '\n<!-- JOURNEY + POND RIPPLE -->')
    m = m.replace('<!-- REVIEWS -->', vids + gallery + '<!-- REVIEWS -->')
    m = m.replace('<!-- PROMISES -->', blog + '<!-- PROMISES -->')
    m = m.replace('href="#rutiin"', 'href="#rutiin"')
    write('index.html', shell(0, 'Placent Active — Kolm sammu tervemate juusteni', 'Juuksehooldus platsentaekstraktiga. Šampoon, palsam ja seerum — valmistatud Itaalias, soovitatud apteekrite poolt aastast 2008.', m, '', hero_home=True))


# ---------- luxury landing page ----------
def luxe_page():
    words = "Platsentaekstrakt, keratiin, siidiproteiin ja glütseriin — hoolikalt valitud koostisosad, mis toidavad juukseid seestpoolt. Šampoon, palsam ja seerum: kolm sammu tervemate juusteni."
    gold = {"Platsentaekstrakt,", "keratiin,", "siidiproteiin", "glütseriin", "kolm", "sammu", "tervemate", "juusteni."}
    wspans = ''.join(f'<span class="w{" g" if w in gold else ""}">{esc(w)}</span> ' for w in words.split())
    steps = [
        ('I', 'Šampoon', 'Puhasta', 'Tee juuksed märjaks. Kanna väike kogus šampooni peanahale, masseeri õrnalt ja loputa hoolikalt.', 'sampoon-250-uus-silt-75d8d.jpg', 'placent-active-juuksekasvu-sampoon', 'Šampoon 250 ml'),
        ('II', 'Palsam', 'Toida', 'Pärast šampooni kanna palsam juuste keskpikkusele ja otstesse. Lase paar minutit mõjuda ning loputa hoolikalt.', 'Placent_Active0169-60013.jpg', 'juuksekasvu-palsam', 'Palsam 250 ml'),
        ('III', 'Seerum', 'Elusta', 'Kanna ühe ampulli sisu niiskele peanahale ja juuksejuurtele, masseeri õrnalt. Seerumit ei pea loputama.', 'seerum-3kuud-ilma-margita-ec56e.jpg', 'juuksekasvu-seerum', 'Seerum 15 × 5 ml'),
    ]
    panels = ''.join(f'''<article class="lx-panel" data-i="{n}">
      <div class="lx-pic"><img src="img/p/{img}" alt="{esc(t)}" loading="lazy" width="700" height="700"></div>
      <div class="lx-copy"><span class="lx-num">{n}</span><p class="lx-kicker">{k}</p><h3>{t}</h3><p>{esc(d)}</p><a class="lx-link" href="tooted/{h}.html">{esc(pn)} →</a></div>
    </article>''' for n, t, k, d, img, h, pn in steps)
    ings = [('P', 'Platsentaekstrakt', 'Looduslikud kasvufaktorid, aminohapped, valgud ja vitamiinid.'), ('K', 'Keratiin', 'Tugevdab juukseid ning muudab need siledamaks ja elastsemaks.'), ('S', 'Siidiproteiin', 'Niisutab, ennetab kuivust ja taltsutab kahu.'), ('G', 'Glütseriin', 'Hoiab juuste niiskustasakaalu ja vähendab murdumist.')]
    ing_html = ''.join(f'<li><span>{a}</span><div><h4>{b}</h4><p>{c}</p></div></li>' for a, b, c in ings)
    quotes = [("Mu juuksed on elus esimest korda nii pikad, kui nad hetkel on.", "K."), ("Juuksed kasvavad mühinal ja on nii pehmed ja terved.", "Kersti"), ("Pani juuksed särama ja kasvama ning andis elujõu.", "Kaia")]
    qh = ''.join(f'<figure class="lx-q{" on" if i == 0 else ""}"><blockquote>{q}</blockquote><figcaption>— {w}</figcaption></figure>' for i, (q, w) in enumerate(quotes))
    body = f'''
<section class="lx-hero" id="top">
  <video class="lx-bg" muted loop playsinline preload="none" poster="vid/hair-flow.jpg" data-src="vid/hair-flow.mp4" aria-hidden="true"></video>
  <div class="lx-veil"></div><canvas class="lx-dust" aria-hidden="true"></canvas>
  <p class="lx-corner l">Aastast 2008</p><p class="lx-corner r">Valmistatud Itaalias</p>
  <div class="lx-hero-in">
    <span class="lx-mark" aria-hidden="true">PA</span>
    <p class="lx-eyebrow">Placent Active</p>
    <h1>Juuste <em>taastumise</em> kunst</h1>
    <p class="lx-sub">Kolm sammu. Üks rituaal.</p>
    <div class="lx-cta"><a class="btn btn-light" href="#rituaal">ALUSTA RITUAALI</a><a class="lx-ghost" href="pood.html">Vaata tooteid</a></div>
  </div>
  <span class="lx-line" aria-hidden="true"></span>
</section>

<section class="lx-manifesto"><div class="lx-wrap"><p class="lx-eyebrow">Manifest</p><p class="lx-words" id="words">{wspans}</p></div></section>

<section class="lx-ritual" id="rituaal">
  <div class="lx-ritual-grid">
    <div class="lx-sticky"><p class="lx-eyebrow dark">Rituaal</p><h2>Kolm <em>sammu</em></h2><p class="lx-lead">Šampoon puhastab, palsam toidab pikkusi, seerum hoolitseb peanaha eest.</p><ol class="lx-prog"><li data-i="I">I</li><li data-i="II">II</li><li data-i="III">III</li></ol></div>
    <div class="lx-panels">{panels}</div>
  </div>
</section>

<section class="lx-ings"><div class="lx-wrap"><p class="lx-eyebrow">Koostis</p><h2>Looduse jõud, <em>teaduse täpsus</em></h2><ul class="lx-ing-list">{ing_html}</ul></div></section>

<section class="lx-numbers"><div class="lx-wrap lx-num-grid">
  <div><b data-n="50000" data-suffix="+">50 000+</b><span>rahulolevat klienti</span></div>
  <div><b data-n="2008">2008</b><span>apteekrid soovitavad</span></div>
  <div><b data-n="4.8" data-dec="1">4,8</b><span>enimmüüdud komplekti hinnang (292 arvustust)</span></div>
  <div><b data-n="60">60</b><span>päeva tasuta tagastusõigus</span></div>
</div></section>

<section class="lx-films"><div class="lx-wrap lx-films-grid">
  <figure class="lx-film a">{video('', 'serum-pour', '')}</figure>
  <div class="lx-films-copy"><p class="lx-eyebrow">Kogemus</p><h2>Näe, kuidas <em>kasv algab</em></h2><p>Kanna seerum niiskele peanahale ja juuksejuurtele ning masseeri õrnalt. Tulemused on individuaalsed.</p></div>
  <figure class="lx-film b">{video('', 'growth-5-weeks', '')}</figure>
</div></section>

<section class="lx-quotes"><div class="lx-wrap"><p class="lx-eyebrow">Klientide sõnad</p><div class="lx-qs">{qh}</div></div></section>

<section class="lx-final">
  <canvas class="lx-dust" aria-hidden="true"></canvas>
  <div class="lx-wrap"><p class="lx-eyebrow">Placent Active</p><h2>Sinu rituaal <em>algab siin</em></h2>
  <p class="lx-sub">Šampoon, palsam ja seerum meie enimmüüdud komplektis.</p>
  <a class="btn btn-light" href="tooted/juuksekasvu-enimmuudud.html">VAATA KOMPLEKTI</a>
  <ul class="lx-perks"><li>TASUTA tarne pakiautomaati alates 45 €</li><li>60 päeva tasuta tagastusõigus</li><li>Osta kohe, maksa hiljem</li></ul></div>
</section>'''
    return shell(0, 'Rituaal — Placent Active', 'Juuste taastumise kunst: kolm sammu, üks rituaal. Placent Active šampoon, palsam ja seerum.', body, 'rituaal.html', extra_css='luxe.css', extra_js='luxe.js', body_class='luxe')


# ---------- language pipeline ----------
def finalize_languages():
    import sys
    sys.path.insert(0, SRC)
    import i18n
    pages = sorted(f for f in glob.glob(ROOT + '/**/*.html', recursive=True)
                   if '/_src/' not in f and '/en/' not in f)
    rel = [os.path.relpath(f, ROOT) for f in pages]
    EN = json.load(open(SRC + '/en.json')) if os.path.exists(SRC + '/en.json') else {}
    allkeys, missing = [], set()
    for r in rel:
        src = open(os.path.join(ROOT, r)).read()
        depth = r.count('/')
        for k in i18n.page_keys(src):
            if i18n.auto(k) is None and k not in allkeys: allkeys.append(k)
        # Estonian: wire the language switch
        write(r, src.replace('__LANG__', '../' * depth + 'en/' + r))
        if EN:
            en = i18n.to_en(src, EN, missing)
            en = i18n.fix_paths(en, '../' * (depth + 1) + r)
            write('en/' + r, en)
    json.dump(allkeys, open(SRC + '/keys.json', 'w'), ensure_ascii=False, indent=0)
    print('segments:', len(allkeys), '| missing translations:', len(missing))
    if missing: json.dump(sorted(missing), open(SRC + '/missing.json', 'w'), ensure_ascii=False, indent=0)


if __name__ == '__main__':
    # favicon
    from PIL import Image
    try:
        Image.open(ROOT + '/img/P-A_logo.png').convert('RGBA')
    except Exception: pass
    write('rituaal.html', luxe_page()); home(); shop_page(); blog_pages(); simple_pages(); write('kkk.html', kkk_page())
    for slug, kw in [('juuksehooldusrutiin', dict(aside_img='wash')), ('seerumi-juhend', dict(aside_img='ampoules')), ('ampullide-kasutamine', dict(aside_video='serum-pour')), ('sampooni-valimine', dict(aside_img='pump-shampoo')), ('palsami-valimine', dict(aside_img='pump-conditioner'))]:
        write(slug + '.html', guide_page(slug, **kw))
    for p in PRODS: write(f'tooted/{p["handle"]}.html', product_page(p))
    finalize_languages()
    print('built', len(glob.glob(ROOT + '/**/*.html', recursive=True)), 'pages')
