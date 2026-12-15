{
  // Header turns solid once the page scrolls past the top
  const header = document.querySelector('.site-header');
  const onScroll = () => header.classList.toggle('scrolled', window.scrollY > 40);
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile menu
  const toggle = document.querySelector('.menu-toggle');
  toggle.addEventListener('click', () => {
    const open = header.classList.toggle('open');
    toggle.setAttribute('aria-expanded', open);
  });

  // Image carousels: arrows, dots, swipe
  for (const c of document.querySelectorAll('.carousel')) {
    const track = c.querySelector('.track');
    const dots = [...c.querySelectorAll('.dot')];
    const count = track.children.length;
    const index = () => Math.round(track.scrollLeft / track.clientWidth);
    const go = i => track.scrollTo({ left: ((i + count) % count) * track.clientWidth });
    c.querySelector('.prev')?.addEventListener('click', () => go(index() - 1));
    c.querySelector('.next')?.addEventListener('click', () => go(index() + 1));
    dots.forEach((d, i) => d.addEventListener('click', () => go(i)));
    track.addEventListener('scroll', () => {
      const i = index();
      dots.forEach((d, n) => d.classList.toggle('on', n === i));
    }, { passive: true });
  }

  // Fade rows in as they scroll into view
  const items = document.querySelectorAll('.section-row, .post-row, .prose > h2');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => {
      for (const e of entries) if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }, { threshold: 0.12 });
    items.forEach(el => { el.classList.add('reveal'); io.observe(el); });
  }
}
