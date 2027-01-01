// Links to a section of the same page scroll there, so you can see it's all one
// page. Touching, scrolling or pressing a key takes over straight away.
addEventListener('click', e => {
  const a = e.target.closest && e.target.closest('a[href^="#"]');
  if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const top = a.hash === '#top';  // my name in the corner
  const el = top ? document.body : document.getElementById(a.hash.slice(1));
  if (!el || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  e.preventDefault();
  const to = top ? '' : a.hash;
  if (location.hash !== to) history.pushState(null, '', to || location.pathname + location.search);
  // the section itself is already in place by the time we get there
  if (el.matches('.rv')) { el.style.transition = 'none'; el.classList.add('in'); }
  // the nav sits at the top already, so the letters hop to show the click landed
  if (top) a.querySelectorAll('img').forEach((l, i) => l.animate(
    [{ translate: '0 0' }, { translate: '0 -9px', offset: 0.35 }, { translate: '0 2px', offset: 0.7 }, { translate: '0 0' }],
    { duration: 480, delay: i * 60, easing: 'ease-out' }));
  const keys = a.matches(':focus-visible');  // reached with the keyboard, not a mouse or a tap
  const S = document.scrollingElement, from = S.scrollTop;
  const goal = () => top ? 0 : Math.max(0, Math.min(S.scrollTop + el.getBoundingClientRect().top, S.scrollHeight - innerHeight));
  const time = Math.max(600, Math.min(1200, 500 + Math.abs(goal() - from) * 0.3));
  const ways = ['wheel', 'touchstart', 'pointerdown', 'keydown'];
  let start, stopped = false;
  const stop = () => { stopped = true; ways.forEach(w => removeEventListener(w, stop)); };
  ways.forEach(w => addEventListener(w, stop, { passive: true }));
  const step = now => {
    if (stopped) return;
    start ??= now;
    const t = Math.min(1, (now - start) / time);
    const k = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(2 - 2 * t, 3) / 2;
    scrollTo(0, from + (goal() - from) * k);
    if (t < 1) return requestAnimationFrame(step);
    stop();
    // keyboard and screen reader users carry on from the section. a mouse click
    // doesn't move the focus: Firefox can draw a text cursor wherever it goes
    if (top || !keys) return;
    if (!el.hasAttribute('tabindex')) { el.tabIndex = -1; el.style.outline = 'none'; }
    el.focus({ preventScroll: true });
  };
  requestAnimationFrame(step);
});
