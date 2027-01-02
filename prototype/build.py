"""Turn the canvas mockups into plain pages: Main.dc.html -> prototype/index.html
and Mobile.dc.html -> prototype/mobile.html. Each page sends phones (or desktops)
to the other one. The dvds, the ipod and the case studies become folders, so
they get short addresses: /dvds/, /ipod/, /uqlit/ and so on.

usage: python3 prototype/build.py                       (everything)
       python3 prototype/build.py Main.dc.html Mobile.dc.html [ipod.html]
Images are expected in prototype/assets/<id>.<ext> (the ids the mockup uses).
"""
import os
import re
import sys

here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:] or [os.path.join(here, "source", f) for f in ("Main.dc.html", "Mobile.dc.html")]
src = open(args[0], encoding="utf-8").read()

helmet = re.search(r"<helmet>(.*?)</helmet>", src, re.S).group(1)
markup = re.search(r"</helmet>(.*?)</x-dc>", src, re.S).group(1)
logic = re.search(r"<script[^>]*data-dc-script[^>]*>(.*?)</script>", src, re.S).group(1)

def part(name):
    return open(os.path.join(here, "source", name), encoding="utf-8").read()
ext = {f.split(".")[0]: f for f in os.listdir(os.path.join(here, "assets"))}
def blob(m):
    i = m.group(1)
    if i not in ext:
        sys.exit(f"missing asset {i}")
    return "assets/" + ext[i]
markup = re.sub(r"/_blob/([0-9a-f]{32})", blob, markup)
helmet = re.sub(r"/_blob/([0-9a-f]{32})", blob, helmet)
logic = re.sub(r"/_blob/([0-9a-f]{32})", blob, logic)

# The mockup's first screen is 900px tall. In a browser it fills the visitor's
# actual window: the info row sits on its bottom edge, and everything below
# moves by however much taller (or shorter) than 900px the window is.
SHIFT = "var(--shift, 0px)"
for old, new in [
    ("top:886px;transform:translateY(-100%);",
     f"top:calc(886px + {SHIFT});transform:translateY(-100%);"),
    ("<div style=\"height:1236px\"", f"<div style=\"height:calc(1236px + {SHIFT})\""),
    ("left:160px;right:160px;top:900px;padding", f"left:160px;right:160px;top:calc(900px + {SHIFT});padding"),
    ("data-stickers style=\"position:absolute;left:0;top:0;", f"data-stickers style=\"position:absolute;left:0;top:{SHIFT};"),
]:
    if markup.count(old) != 1:
        sys.exit(f"layout anchor not found once: {old}")
    markup = markup.replace(old, new)

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ellie Feng</title>
{helmet}
<meta name="description" content="Ellie Feng">
<meta property="og:type" content="website"><meta property="og:site_name" content="Ellie Feng"><meta property="og:url" content="https://elliefeng.xyz/">
<meta property="og:title" content="Ellie Feng"><meta property="og:description" content="Ellie Feng">
<meta property="og:image" content="https://elliefeng.xyz/og-image.jpg?v=2"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="The jelly letters ellie and hello world in letter beads, among stickers on dotted cream paper">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="Ellie Feng"><meta name="twitter:description" content="Ellie Feng"><meta name="twitter:image" content="https://elliefeng.xyz/og-image.jpg?v=2">
<link rel="icon" type="image/png" sizes="16x16" href="favicon-16.png"><link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png"><link rel="icon" type="image/png" sizes="64x64" href="favicon-64.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<style>html,body{{margin:0;background:#F6F2EA;overflow-x:clip}}#app{{width:1440px;transform-origin:0 0}}</style>
</head>
<body>
<div id="app"></div>
<template id="tpl">{markup}</template>
<script type="module">
import {{ DCLogic, mount }} from './runtime.js';
{logic}
if (HAS_MOBILE && innerWidth < 700) location.replace('mobile.html' + location.hash);
{part('swap.js')}if (HAS_MOBILE) swapAt('mobile.html', false);
const app = document.getElementById('app');
mount(Component, document.getElementById('tpl'), app);
// the mockup is drawn at 1440px wide: scale it to the window
function fit() {{
  // clientWidth leaves out a classic scrollbar, so both margins stay equal
  const z = document.documentElement.clientWidth / 1440;
  app.style.zoom = z;
  const room = app.querySelector('[data-room]');
  if (!room) return;
  // never shorter than 640px of design, so the collage can't collapse
  const shift = Math.max(640, window.innerHeight / z) - 900;
  room.style.setProperty('--shift', shift + 'px');
  // the collage fills the band between the nav (plus a gap) and the info row.
  // taller window: it stays its own size, centred in that band. shorter window
  // (a 14" laptop): it shrinks so nothing covers the info row's text.
  const lb = room.querySelector('.Lb'), h1 = room.querySelector('h1');
  if (!lb || !h1) return;
  const collage = [...lb.children, h1.parentElement]
    .filter(el => {{ if (!el || !el.style) return false; const t = parseFloat(el.style.top); return t > 40 && t < 800; }});
  const top = Math.min(...collage.map(el => el.offsetTop));
  const bottom = Math.max(...collage.map(el => el.offsetTop + el.offsetHeight));
  const GAP = 34;  // between the nav buttons and the top of the collage
  const avail = bottom + shift + 18 - (top + GAP);
  const k = Math.min(1, avail / (bottom - top));
  const extra = (avail - (bottom - top) * k) / 2;
  const y = v => (v - top) * k + top + GAP + extra;  // where a height in the drawing ends up
  // the title keeps its full size when the rest shrinks. what sits right above
  // and below it moves over a little to make room, and it only gives up size
  // when there's none left.
  const title = h1.parentElement, H = title.offsetHeight, MT = 6, MB = 20, UP = 24, DOWN = 16;  // MB is bigger: the tilted scooter pokes up
  const mid = el => el.offsetLeft + el.offsetWidth / 2;
  const over = collage.filter(el => el !== title && el.offsetTop + el.offsetHeight < 300 && mid(el) > 500 && mid(el) < 990);
  const under = collage.filter(el => el !== title && el.offsetTop > 470 && el.offsetTop < 620 && mid(el) > 640 && mid(el) < 960);
  const near = els => els.filter(el => Math.abs(mid(el) - 720) < 200);
  const roof = y(Math.max(...near(over).map(el => el.offsetTop + el.offsetHeight))), floor = y(Math.min(...near(under).map(el => el.offsetTop)));
  const kt = Math.max(k, Math.min(Math.max(k, 1 / z), (floor - roof + UP + DOWN - MT - MB) / H));
  const need = kt > k ? Math.max(0, H * kt + MT + MB - (floor - roof)) : 0;
  const up = need * UP / (UP + DOWN), down = need - up;
  for (const el of collage) {{
    const cx = mid(el), cy = el.offsetTop + el.offsetHeight / 2;
    const s = el === title ? kt : k;
    let ty = (k - 1) * (cy - top) + GAP + extra;
    if (el === title && kt > k) {{ const half = H * kt / 2; ty = Math.max(roof - up + MT + half, Math.min(floor + down - MB - half, y(cy))) - cy; }}
    if (over.includes(el)) ty -= up; else if (under.includes(el)) ty += down;
    // the small things beside the title slide outwards if it would reach them
    let tx = (k - 1) * (cx - 720);
    const reach = Math.abs(cx - 720) * k - el.offsetWidth * k / 2, b = el.offsetTop + el.offsetHeight;
    if (kt > k && el !== title && b > 285 && el.offsetTop < 480 && Math.abs(cx - 720) > 180 && Math.abs(cx - 720) < 330)
      tx += Math.sign(cx - 720) * Math.max(0, (el.offsetTop > 420 ? 165 : 172) * kt + 14 - reach);
    el.style.translate = `${{tx.toFixed(1)}}px ${{ty.toFixed(1)}}px`;
    // the scale goes through --fk so the jelly wobble can multiply it
    if (s !== 1) el.style.setProperty('--fk', s.toFixed(3)); else el.style.removeProperty('--fk');
    if (!el.__wob) el.style.scale = s !== 1 ? 'var(--fk)' : '';
  }}
}}
fit();
addEventListener('resize', fit);
// links like /#projects: go there once the page exists
function toHash() {{
  const el = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
  if (el) el.scrollIntoView();
}}
toHash();
addEventListener('load', toHash, {{ once: true }});
{part('glide.js')}// scroll animations: sections rise in, stickers pop on, as they come into view
if (!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {{
  const room = app.querySelector('[data-room]');
  room.querySelectorAll('[data-stickers] > img').forEach((el, i) => {{ el.classList.add('rvp'); el.style.setProperty('--rd', (i % 4) * 0.08 + 's'); }});
  room.classList.add('rv-on');
  const io = new IntersectionObserver(es => es.forEach(e => {{ if (e.isIntersecting) {{ e.target.classList.add('in'); io.unobserve(e.target); }} }}), {{ threshold: 0.12 }});
  room.querySelectorAll('.rv, .rvp').forEach(el => io.observe(el));
}}
</script>
</body>
</html>
"""
# the page lays the title page out before its pictures have arrived, so each one
# says how big it is: otherwise a first visit measures them as 0px tall
def dims(path):
    d = open(path, "rb").read()
    if d[:4] == b"\x89PNG":
        return int.from_bytes(d[16:20], "big"), int.from_bytes(d[20:24], "big")
    if d[:4] == b"RIFF":
        if d[12:16] == b"VP8X":
            return 1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little")
        if d[12:16] == b"VP8L":
            b = int.from_bytes(d[21:25], "little")
            return (b & 0x3FFF) + 1, (b >> 14 & 0x3FFF) + 1
        return int.from_bytes(d[26:28], "little") & 0x3FFF, int.from_bytes(d[28:30], "little") & 0x3FFF
    i = 2
    while d[:2] == b"\xff\xd8" and i < len(d):
        if 0xC0 <= d[i + 1] <= 0xCF and d[i + 1] not in (0xC4, 0xC8, 0xCC):
            return int.from_bytes(d[i + 7:i + 9], "big"), int.from_bytes(d[i + 5:i + 7], "big")
        i += 2 + int.from_bytes(d[i + 2:i + 4], "big")
def sized(m):
    tag = m.group(0)
    src = re.search(r'src="(assets/[^"]+)"', tag)
    if not src or not re.search(r"width:[\d.]+(px|%);height:auto", tag) or re.search(r'\s(width|height)="', tag):
        return tag
    wh = dims(os.path.join(here, src.group(1)))
    return tag.replace("<img", f'<img width="{wh[0]}" height="{wh[1]}"', 1) if wh else tag
page = re.sub(r"<img\b[^>]*>", sized, page)
# ---------- the jelly intro (first visit only) ----------
RESUME = "ellie-feng-resume.pdf"
def nav(p):
    """The last nav button downloads the resume once the PDF is in this folder. Until then it stays as contact."""
    if not os.path.exists(os.path.join(here, RESUME)):
        return p
    p, n = re.subn(r'<a class="(jelly j-mint(?: sm)?)" href="/?#contact"><span>contact</span></a>',
                   rf'<a class="\1" href="/{RESUME}" download="Ellie Feng resume.pdf"><span>resumé</span></a>', p)
    assert n == 1, "expected one contact button in the nav"
    return p
def with_intro(p, sizes, extra=""):
    """Add the intro to a title page. sizes: the window widths this page keeps for itself."""
    # the letters are shown twice their size, so they use the bigger, smoother files
    a, b = p.index("<h1"), p.index("</h1>")
    title = re.sub(r"assets/([0-9a-f]{32})\.\w+", lambda m: "assets/" + ext.get(m.group(1) + "-3x", ext[m.group(1)]), p[a:b])
    p = p[:a] + title + p[b:]
    load = "".join(f'<link rel="preload" as="image" href="{u}">' for u in dict.fromkeys(re.findall(r'src="([^"]+)"', title)))
    head = f"""{load}
<script>try{{if({sizes}&&!location.hash&&!localStorage.getItem('ef-intro')&&!matchMedia('(prefers-reduced-motion: reduce)').matches)document.documentElement.classList.add('intro','introd')}}catch(_){{}}</script>
<style>
{part("intro.css")}{extra}</style>
</head>"""
    p = p.replace("</head>", head, 1)
    k = p.rindex("</script>")
    return p[:k] + part("intro.js") + p[k:]
page = with_intro(page, "innerWidth>=700")
page = page.replace("HAS_MOBILE", "true" if len(args) > 1 else "false")
open(os.path.join(here, "index.html"), "w", encoding="utf-8").write(nav(page))
print("wrote prototype/index.html")

# ---------- the phone page: drawn at 390px wide, scaled to the phone's width ----------
if len(args) > 1:
    msrc = open(args[1], encoding="utf-8").read()
    mhelmet = re.sub(r"/_blob/([0-9a-f]{32})", blob, re.search(r"<helmet>(.*?)</helmet>", msrc, re.S).group(1))
    mmarkup = re.sub(r"/_blob/([0-9a-f]{32})", blob, re.search(r"</helmet>(.*?)</x-dc>", msrc, re.S).group(1))
    mlogic = re.search(r"<script[^>]*data-dc-script[^>]*>(.*?)</script>", msrc, re.S).group(1)
    mlogic = re.sub(r"/_blob/([0-9a-f]{32})", blob, mlogic)
    mpage = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ellie Feng</title>
{mhelmet}
<meta name="description" content="Ellie Feng">
<meta property="og:type" content="website"><meta property="og:site_name" content="Ellie Feng"><meta property="og:url" content="https://elliefeng.xyz/">
<meta property="og:title" content="Ellie Feng"><meta property="og:description" content="Ellie Feng">
<meta property="og:image" content="https://elliefeng.xyz/og-image.jpg?v=2"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="The jelly letters ellie and hello world in letter beads, among stickers on dotted cream paper">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="Ellie Feng"><meta name="twitter:description" content="Ellie Feng"><meta name="twitter:image" content="https://elliefeng.xyz/og-image.jpg?v=2">
<link rel="icon" type="image/png" sizes="16x16" href="favicon-16.png"><link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png"><link rel="icon" type="image/png" sizes="64x64" href="favicon-64.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<style>html,body{{margin:0;background:#F6F2EA;overflow-x:clip}}#app{{width:390px}}</style>
</head>
<body>
<div id="app"></div>
<template id="tpl">{mmarkup}</template>
<script type="module">
import {{ DCLogic, mount }} from './runtime.js';
{mlogic}
if (innerWidth >= 700) location.replace('./' + location.hash);
{part('swap.js')}swapAt('./', true);
const app = document.getElementById('app');
mount(Component, document.getElementById('tpl'), app);
function fit() {{ app.style.zoom = document.documentElement.clientWidth / 390; }}
fit();
addEventListener('resize', fit);
// links like /#projects: go there once the page exists
function toHash() {{
  const el = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
  if (el) el.scrollIntoView();
}}
toHash();
addEventListener('load', toHash, {{ once: true }});
{part('glide.js')}if (!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {{
  const room = app.querySelector('[data-room]');
  room.classList.add('rv-on');
  const io = new IntersectionObserver(es => es.forEach(e => {{ if (e.isIntersecting) {{ e.target.classList.add('in'); io.unobserve(e.target); }} }}), {{ threshold: 0.12 }});
  room.querySelectorAll('.rv').forEach(el => io.observe(el));
}}
</script>
</body>
</html>
"""
    # an optional third argument names the phone page (for prototypes like ipod.html)
    mname = args[2] if len(args) > 2 else "mobile.html"
    # the info list sits below the collage on a phone, so it waits for the intro too
    mpage = with_intro(mpage, "innerWidth<700", ".introd .hero~*{transition:opacity .5s ease .45s}\n.intro .hero~*{opacity:0;transition:none}\n")
    open(os.path.join(here, mname), "w", encoding="utf-8").write(nav(mpage))
    print("wrote prototype/" + mname)

# ---------- the other pages, each in its own folder ----------
# fit: "case" is a fluid page that scales up with the window like the main page,
# "dvds" is a 1440x900 room that always fits the window, "ipod" is a phone page.
PAGES = [
    ("CaseUqlit", "uqlit", "uqlit", "the website for uq ladies in technology, designed and built by ellie feng", "case"),
    ("CaseHyphae", "hyphae", "hyphae", "a rebrand for a founder community in queensland, by ellie feng", "case"),
    ("CaseHope", "hope-by-hand", "hope by hand", "a website for a charity that makes flowers by hand for children with cancer, by ellie feng", "case"),
    ("CaseSite", "my-portfolio", "my portfolio", "how ellie feng made this portfolio", "case"),
    ("Dvds", "dvds", "the dvds", "ellie feng's projects, on dvd", "dvds"),
    ("Ipod", "ipod", "the ipod", "ellie feng's projects, on an ipod", "ipod"),
]
FITS = {
    "case": """function fit() {
  const w = document.documentElement.clientWidth;
  app.style.zoom = w >= 1200 ? w / 1440 : 1;
}""",
    "dvds": part("swap.js") + """swapAt('/ipod/', false);
if (innerWidth < 700) location.replace('/ipod/');
function fit() {
  // the whole shelf, screen and player stay in view, however short the window
  const w = document.documentElement.clientWidth;
  const z = Math.min(w / 1440, Math.max(560, innerHeight) / 900);
  app.style.zoom = z;
  app.style.marginLeft = Math.max(0, (w / z - 1440) / 2) + 'px';
  document.body.style.backgroundSize = 22 * z + 'px ' + 22 * z + 'px';
}""",
    "ipod": part("swap.js") + """swapAt('/dvds/', true);
if (innerWidth >= 700) location.replace('/dvds/');
function fit() { app.style.zoom = document.documentElement.clientWidth / 390; }""",
}
# ---------- the case studies' scroll animations ----------
def typed(m):
    """One span per letter, numbered, so a heading can type itself out."""
    n = [0]
    def word(w):
        out = "".join(f'<span class="lt" style="--i:{n[0] + i}">{c}</span>' for i, c in enumerate(w.group(1)))
        n[0] += len(w.group(1)) + 1
        return f'<span class="jw">{out}</span>'
    h = re.sub(r'<span class="jw">([^<]*)</span>', word, m.group(0))
    a, b = h.rsplit('class="lt"', 1)
    return a + 'class="lt last"' + b
def inked(m):
    """Number the six colours, so the ink can land on them one by one."""
    n = iter(range(99))
    chips = re.sub(r'<span style="background:', lambda _: f'<span class="chip" style="--n:{next(n)};background:', m.group(0))
    return chips.replace("<div role", '<div class="sw" role', 1)
def with_motion(p):
    p, heads = re.subn(r'<h2 aria-label="[^"]*" class="jhd".*?</h2>', typed, p, flags=re.S)
    p, swatches = re.subn(r'<div role="img" aria-label="the [^"]* colours: [^"]*"[^>]*>(?:<span style="background:#\w+;[^>]*>(?:<span[^>]*>[^<]*</span>){2}</span>)+</div>', inked, p)
    if not heads or swatches != 1:
        sys.exit(f"case study: {heads} headings and {swatches} swatches found")
    return p
SIZES = {"case": "", "dvds": "#app{width:1440px}", "ipod": "#app{width:390px}"}
DOTS = "background-image:radial-gradient(rgba(70,60,50,.13) 1px,transparent 1.4px);background-size:22px 22px;"
if not sys.argv[1:]:
    for name, folder, title, desc, kind in PAGES:
        psrc = open(os.path.join(here, "source", name + ".dc.html"), encoding="utf-8").read()
        absolute = lambda t: re.sub(r"/_blob/([0-9a-f]{32})", lambda m: "/" + blob(m), t)
        phelmet = absolute(re.search(r"<helmet>(.*?)</helmet>", psrc, re.S).group(1))
        pmarkup = absolute(re.search(r"</helmet>(.*?)</x-dc>", psrc, re.S).group(1))
        if kind == "case":
            pmarkup = with_motion(pmarkup)
        plogic = absolute(re.search(r"<script[^>]*data-dc-script[^>]*>(.*?)</script>", psrc, re.S).group(1))
        out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Ellie Feng</title>
{phelmet}
<meta name="description" content="{desc}">
<link rel="canonical" href="https://elliefeng.xyz/{folder}/">
<meta property="og:type" content="website"><meta property="og:site_name" content="Ellie Feng"><meta property="og:url" content="https://elliefeng.xyz/{folder}/">
<meta property="og:title" content="{title} | Ellie Feng"><meta property="og:description" content="{desc}">
<meta property="og:image" content="https://elliefeng.xyz/og-image.jpg?v=2"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"><link rel="icon" type="image/png" sizes="64x64" href="/favicon-64.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<style>html,body{{margin:0;background-color:#F6F2EA;overflow-x:clip}}{'body{' + DOTS + '}' if kind == 'dvds' else ''}{SIZES[kind]}{part("motion-case.css") if kind == "case" else ""}</style>
</head>
<body>
<div id="app"></div>
<template id="tpl">{pmarkup}</template>
<script type="module">
import {{ DCLogic, mount }} from '/runtime.js';
{plogic}
const app = document.getElementById('app');
mount(Component, document.getElementById('tpl'), app);
{FITS[kind]}
fit();
addEventListener('resize', fit);
{part("glide.js") + part("motion-case.js") if kind == "case" else ""}</script>
</body>
</html>
"""
        os.makedirs(os.path.join(here, folder), exist_ok=True)
        open(os.path.join(here, folder, "index.html"), "w", encoding="utf-8").write(nav(out))
        print(f"wrote prototype/{folder}/index.html")

# the portfolio's case study used to live at /this-website/, so the old address still works
os.makedirs(os.path.join(here, "this-website"), exist_ok=True)
open(os.path.join(here, "this-website", "index.html"), "w", encoding="utf-8").write("""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>my portfolio · Ellie Feng</title>
<link rel="canonical" href="https://elliefeng.xyz/my-portfolio/">
<script>location.replace('/my-portfolio/' + location.hash)</script>
<meta http-equiv="refresh" content="0; url=/my-portfolio/">
</head>
<body><a href="/my-portfolio/">my portfolio</a></body>
</html>
""")
