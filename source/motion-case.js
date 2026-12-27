// headings and swatches play once, when they're properly in view
if (!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {
  document.documentElement.classList.add('mo');
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: 0.55, rootMargin: '0px 0px -12% 0px' });
  app.querySelectorAll('.jhd, .sw').forEach(el => io.observe(el));
}
