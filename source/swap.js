// The phone and desktop versions are separate pages. When the window is resized
// past 700px, go to the other one, at the same section of the page.
function swapAt(other, phone) {
  const fits = () => matchMedia('(min-width:700px)').matches !== phone;
  let at = '', timer;
  addEventListener('scroll', () => {
    if (!fits()) return;  // mid-resize: keep the section from before
    const S = document.scrollingElement;
    at = '';
    for (const id of ['about', 'projects', 'contact']) {
      const el = document.getElementById(id);
      if (el && el.getBoundingClientRect().top < innerHeight * 0.4) at = '#' + id;
    }
    if (at && document.getElementById('contact') && S.scrollTop + innerHeight > S.scrollHeight - 4) at = '#contact';
  }, { passive: true });
  addEventListener('resize', () => {
    clearTimeout(timer);
    timer = setTimeout(() => {
      // a phone turned on its side stays on the phone page
      if (fits() || (phone && Math.min(screen.width, screen.height) < 500)) return;
      location.replace(other + at);
    }, 150);
  });
}
