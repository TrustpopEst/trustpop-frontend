"""Segment extraction + application for the EN build. Used by build.py."""
import re, json, os, glob
from bs4 import BeautifulSoup, NavigableString, Tag, Comment

INLINE = {'a', 'b', 'strong', 'em', 'i', 'span', 'br', 'small', 'sup', 'sub', 'u', 'time', 'mark'}
SKIP = {'script', 'style', 'canvas', 'svg', 'video', 'picture', 'source', 'img', 'noscript'}
ATTRS = ('alt', 'aria-label', 'placeholder', 'title')


def auto(k):
    """Return an automatic translation, or None when a human translation is needed."""
    text = re.sub(r'<[^>]+>', '', k).strip()
    if re.fullmatch(r'\d+,\d{2} €', text): return price_fix(k)
    d = date_fix(text)
    if d: return d
    if re.fullmatch(r'[\d\s.,+×x/%€−-]+', k): return k.replace(',', '.') if re.fullmatch(r'\d+,\d+', k) else k
    if re.fullmatch(r'[\w.+-]+@[\w.-]+', k): return k
    if k in ('PA', '✦', '→', '/', '·', 'Placent Active'): return k
    return None


MONTHS = {'jaanuar': 'January', 'veebruar': 'February', 'märts': 'March', 'aprill': 'April', 'mai': 'May', 'juuni': 'June', 'juuli': 'July', 'august': 'August', 'september': 'September', 'oktoober': 'October', 'november': 'November', 'detsember': 'December'}


def price_fix(s):
    return re.sub(r'(\d+),(\d{2}) €', r'€\1.\2', s)


def date_fix(t):
    m = re.fullmatch(r'(\d{1,2})\. (' + '|'.join(MONTHS) + r') (\d{4})( · .+)?', t)
    if m: return f'{MONTHS[m.group(2)]} {int(m.group(1))}, {m.group(3)}' + (m.group(4) or '')
    return None


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def container_like(el):
    if 'crumbs' in (el.get('class') or []): return True
    kids = [c for c in el.children if not (isinstance(c, NavigableString) and not norm(str(c)))]
    return len(kids) >= 2 and all(isinstance(c, Tag) and c.name == 'a' for c in kids)


def unwrap(el):
    while True:
        kids = [c for c in el.children if not (isinstance(c, NavigableString) and not norm(str(c)))]
        if len(kids) == 1 and isinstance(kids[0], Tag) and kids[0].name == 'a' and el.name != 'a': el = kids[0]
        else: return el


def inline_only(el):
    if container_like(el): return False
    for d in el.descendants:
        if isinstance(d, Tag) and d.name not in INLINE:
            return False
    return True


def inner(el):
    return norm(''.join(str(c) for c in el.children))


def walk(el, out):
    """Yield (element) segments: maximal inline-only elements with text."""
    for c in list(el.children):
        if isinstance(c, Tag):
            if c.name in SKIP: continue
            if inline_only(c):
                c = unwrap(c)
                if norm(c.get_text()): out.append(c)
            else:
                walk(c, out)
        elif isinstance(c, NavigableString) and norm(str(c)) and el.name not in ('script', 'style'):
            if any(isinstance(x, Tag) and x.name not in INLINE for x in el.children):
                out.append(c)  # stray text among blocks


def segments(soup):
    segs = []
    body = soup.body
    walk(body, segs)
    return segs


def attr_targets(soup):
    res = []
    for el in soup.find_all(True):
        for a in ATTRS:
            v = el.get(a)
            if v and re.search(r'[A-Za-zÕÄÖÜõäöü]{3,}', v) and not v.startswith(('http', '/', '..', 'img', 'url(')):
                res.append((el, a, v))
    return res


def page_keys(html):
    return [k for k in _page_keys(html) if not k.endswith(' — Placent Active')] + [k[:-len(' — Placent Active')] for k in _page_keys(html) if k.endswith(' — Placent Active')]


def _page_keys(html):
    soup = BeautifulSoup(html, 'html.parser')
    keys = []
    for s in segments(soup):
        keys.append(inner(s) if isinstance(s, Tag) else norm(str(s)))
    for _, _, v in attr_targets(soup): keys.append(norm(v))
    t = soup.title.string if soup.title else None
    if t: keys.append(norm(t))
    for m in soup.find_all('meta'):
        if m.get('name') == 'description' or m.get('property') in ('og:title', 'og:description'):
            keys.append(norm(m.get('content', '')))
    return keys


def to_en(html, EN, missing, lang_href=None, depth_prefix=None):
    """Translate an ET page HTML into EN. EN: dict. depth_prefix: '../' prepended to asset refs."""
    soup = BeautifulSoup(html, 'html.parser')
    def tr(k):
        a = auto(k)
        if a is not None: return a
        if k.endswith(' — Placent Active') and k != ' — Placent Active':
            return tr(k[:-len(' — Placent Active')]) + ' — Placent Active'
        if k in EN and EN[k]: return price_fix(EN[k])
        missing.add(k); return k
    for s in segments(soup):
        if isinstance(s, Tag):
            k = inner(s); new = tr(k)
            if new != k:
                s.clear(); s.append(BeautifulSoup(new, 'html.parser'))
        else:
            if isinstance(s, Comment): continue
            k = norm(str(s)); s.replace_with(tr(k))
    for el, a, v in attr_targets(soup):
        el[a] = tr(norm(v))
    if soup.title and soup.title.string: soup.title.string = tr(norm(soup.title.string))
    for m in soup.find_all('meta'):
        if m.get('name') == 'description' or m.get('property') in ('og:title', 'og:description'):
            m['content'] = tr(norm(m.get('content', '')))
    soup.html['lang'] = 'en'
    out = str(soup)
    out = out.replace("TÄNAME!", "THANK YOU!").replace("Tänan!", "Thank you!")
    return out


def fix_paths(html, et_rel):
    """Make an EN page (one folder deeper) resolve assets, and point the language switch back to ET."""
    soup = BeautifulSoup(html, 'html.parser')
    def is_page(v): return v.split('#')[0].endswith('.html') or v.startswith('#') or v == ''
    def bump(v):
        if re.match(r'^(https?:|mailto:|tel:|#|/|data:)', v) or is_page(v): return v
        return '../' + v
    for el in soup.find_all(True):
        for a in ('src', 'href', 'poster', 'data-src'):
            v = el.get(a)
            if v is not None and a != 'href': el[a] = bump(v)
            elif v is not None and el.name == 'link': el[a] = bump(v)
        if el.get('srcset'): el['srcset'] = ', '.join(bump(x.strip().split(' ')[0]) + (' ' + ' '.join(x.strip().split(' ')[1:]) if ' ' in x.strip() else '') for x in el['srcset'].split(','))
        st = el.get('style')
        if st and 'url(' in st: el['style'] = re.sub(r'url\((?!https?:|data:|\.\./)([^)]+)\)', r'url(../\1)', st)
    lang = soup.find('a', class_='lang')
    if lang: lang['href'] = et_rel; lang['hreflang'] = 'et'; lang['lang'] = 'et'
    return str(soup)
