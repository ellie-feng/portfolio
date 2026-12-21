"""Turn the canvas mockup into plain pages: Main.dc.html -> prototype/index.html,
and, if given, Mobile.dc.html -> prototype/mobile.html. Each page sends phones
(or desktops) to the other one.

usage: python3 prototype/build.py prototype/source/Main.dc.html prototype/source/Mobile.dc.html
Images are expected in prototype/assets/<id>.<ext> (the ids the mockup uses).
"""
import os
import re
import sys

here = os.path.dirname(os.path.abspath(__file__))
src = open(sys.argv[1], encoding="utf-8").read()

helmet = re.search(r"<helmet>(.*?)</helmet>", src, re.S).group(1)
markup = re.search(r"</helmet>(.*?)</x-dc>", src, re.S).group(1)
logic = re.search(r"<script[^>]*data-dc-script[^>]*>(.*?)</script>", src, re.S).group(1)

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
    ("height:2374px;position:relative;", f"height:calc(2374px + {SHIFT});position:relative;"),
    ("left:160px;right:160px;top:900px;padding", f"left:160px;right:160px;top:calc(900px + {SHIFT});padding"),
    ("left:160px;top:1280px", f"left:160px;top:calc(1280px + {SHIFT})"),
    ("top:1180px;width:1440px", f"top:calc(1180px + {SHIFT});width:1440px"),
    ("top:-1180px;height:2374px", f"top:calc(-1180px - {SHIFT});height:calc(2374px + {SHIFT})"),
    ("left:160px;right:160px;top:2120px", f"left:160px;right:160px;top:calc(2120px + {SHIFT})"),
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
<meta name="description" content="designs experiences that make u feel. Selected projects, photos and a shelf of DVDs.">
<meta property="og:type" content="website"><meta property="og:site_name" content="Ellie Feng"><meta property="og:url" content="https://ellie-feng.github.io/portfolio/">
<meta property="og:title" content="Ellie Feng — product designer &amp; photographer"><meta property="og:description" content="designs experiences that make u feel. Selected projects, photos and a shelf of DVDs.">
<meta property="og:image" content="https://ellie-feng.github.io/portfolio/og-image.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="The jelly letters ellie and the words designs experiences that make u feel, among stickers on dotted cream paper">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="Ellie Feng — product designer &amp; photographer"><meta name="twitter:description" content="designs experiences that make u feel. Selected projects, photos and a shelf of DVDs."><meta name="twitter:image" content="https://ellie-feng.github.io/portfolio/og-image.jpg">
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
  const collage = [...lb.children, h1.closest('[style*="top:306px"]')]
    .filter(el => {{ if (!el || !el.style) return false; const t = parseFloat(el.style.top); return t > 40 && t < 800; }});
  const top = Math.min(...collage.map(el => el.offsetTop));
  const bottom = Math.max(...collage.map(el => el.offsetTop + el.offsetHeight));
  const GAP = 34;  // between the nav buttons and the top of the collage
  const avail = bottom + shift + 18 - (top + GAP);
  const k = Math.min(1, avail / (bottom - top));
  const extra = (avail - (bottom - top) * k) / 2;
  for (const el of collage) {{
    const cx = el.offsetLeft + el.offsetWidth / 2, cy = el.offsetTop + el.offsetHeight / 2;
    el.style.translate = `${{((k - 1) * (cx - 720)).toFixed(1)}}px ${{((k - 1) * (cy - top) + GAP + extra).toFixed(1)}}px`;
    el.style.scale = k < 1 ? k.toFixed(3) : '';
  }}
}}
fit();
addEventListener('resize', fit);
// scroll animations: sections rise in, stickers pop on, as they come into view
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
page = page.replace("HAS_MOBILE", "true" if len(sys.argv) > 2 else "false")
open(os.path.join(here, "index.html"), "w", encoding="utf-8").write(page)
print("wrote prototype/index.html")

# ---------- the phone page: drawn at 390px wide, scaled to the phone's width ----------
if len(sys.argv) > 2:
    msrc = open(sys.argv[2], encoding="utf-8").read()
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
<meta name="description" content="designs experiences that make u feel. Selected projects, photos and a shelf of DVDs.">
<meta property="og:type" content="website"><meta property="og:site_name" content="Ellie Feng"><meta property="og:url" content="https://ellie-feng.github.io/portfolio/">
<meta property="og:title" content="Ellie Feng — product designer &amp; photographer"><meta property="og:description" content="designs experiences that make u feel. Selected projects, photos and a shelf of DVDs.">
<meta property="og:image" content="https://ellie-feng.github.io/portfolio/og-image.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="The jelly letters ellie and the words designs experiences that make u feel, among stickers on dotted cream paper">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="Ellie Feng — product designer &amp; photographer"><meta name="twitter:description" content="designs experiences that make u feel. Selected projects, photos and a shelf of DVDs."><meta name="twitter:image" content="https://ellie-feng.github.io/portfolio/og-image.jpg">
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
const app = document.getElementById('app');
mount(Component, document.getElementById('tpl'), app);
function fit() {{ app.style.zoom = document.documentElement.clientWidth / 390; }}
fit();
addEventListener('resize', fit);
if (!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {{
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
    mname = sys.argv[3] if len(sys.argv) > 3 else "mobile.html"
    open(os.path.join(here, mname), "w", encoding="utf-8").write(mpage)
    print("wrote prototype/" + mname)
