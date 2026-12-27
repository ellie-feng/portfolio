const STEP = 65, PLOP = 660, HOLD = 900, SHRINK = 520, RELEASE = HOLD + 90;
async function intro() {
  const html = document.documentElement, h1 = app.querySelector('h1');
  const letters = [...h1.querySelectorAll('.bead')], frame = () => new Promise(r => requestAnimationFrame(r));
  // never wait long for a slow connection
  await Promise.race([Promise.all(letters.map(i => i.decode().catch(() => 0))), new Promise(r => setTimeout(r, 1500))]);
  await frame(); await frame();
  try { localStorage.setItem('ef-intro', '1'); } catch (_) {}
  // from its own spot to the middle of the window, about twice the size
  const q = h1.getBoundingClientRect(), f = q.width / h1.offsetWidth;
  const w = letters[letters.length - 1].getBoundingClientRect().right - letters[0].getBoundingClientRect().left;
  const S = Math.max(1.2, Math.min(2.1, innerWidth * 0.84 / w));
  const big = (innerWidth / 2 - (q.left + q.width / 2)) / f + 'px ' + (innerHeight * 0.47 - (q.top + q.height / 2)) / f + 'px';
  const up = -(innerHeight * 0.5 + q.height * S) / f / S;
  const anims = letters.map((b, i) => b.animate([
    { translate: '0 ' + up + 'px', scale: '.92 1.12', easing: 'cubic-bezier(.5,0,.9,.6)' },
    { translate: '0 0', scale: '.92 1.14', offset: 0.44, easing: 'ease-out' },
    { translate: '0 12%', scale: '1.22 .76', offset: 0.56, easing: 'ease-in-out' },
    { translate: '0 -8%', scale: '.92 1.12', offset: 0.73, easing: 'ease-in-out' },
    { translate: '0 2%', scale: '1.05 .95', offset: 0.88, easing: 'ease-in-out' },
    { translate: '0 0', scale: '1 1' }], { duration: PLOP, delay: i * STEP, fill: 'backwards' }));
  const all = HOLD + SHRINK;
  anims.push(h1.animate([
    { translate: big, scale: S },
    { translate: big, scale: S, offset: HOLD / all, easing: 'cubic-bezier(.55,0,.2,1)' },
    { translate: '0 0', scale: 0.95, offset: (HOLD + SHRINK * 0.78) / all, easing: 'ease-in-out' },
    { translate: '0 0', scale: 1 }], { duration: all }));
  html.classList.add('go');
  // the stickers start popping in while the title shrinks, a little ahead of their usual timing
  let out = false;
  const release = () => {
    if (out) return;
    out = true;
    html.classList.remove('intro');
    for (const a of document.getAnimations()) {
      const el = a.animationName && a.effect.target;
      if (el && el.closest('.hero,.navin,.beadline,.sub,.cord')) a.currentTime = el.matches('.inforow') ? 800 : 300;
    }
  };
  const timer = setTimeout(release, RELEASE);
  // any click, key, scroll or resize skips straight to the page
  const skip = () => { clearTimeout(timer); anims.forEach(a => a.finish()); release(); };
  const ways = ['pointerdown', 'keydown', 'wheel', 'touchmove', 'resize'];
  ways.forEach(e => addEventListener(e, skip, { passive: true }));
  await Promise.all(anims.map(a => a.finished.catch(() => 0)));
  ways.forEach(e => removeEventListener(e, skip));
}
if (document.documentElement.classList.contains('intro')) intro().catch(() => document.documentElement.classList.remove('intro'));
