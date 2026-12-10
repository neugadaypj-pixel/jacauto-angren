/* Вариант 3: галерея «Хиты салона» едет вбок, пока страницу прокручивают вниз (только широкий экран). */
(function () {
  const pin = document.querySelector('.v3-pin');
  if (!pin) return;
  const track = pin.querySelector('.v3-track'), bar = pin.querySelector('.v3-progress'), count = pin.querySelector('.v3-pin-count b');
  const slides = track.children.length;
  pin.style.setProperty('--slides', slides);
  const wide = window.matchMedia('(min-width: 1001px)');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let ticking = false;
  const upd = () => {
    ticking = false;
    if (!wide.matches) { track.style.transform = ''; return; }
    const r = pin.getBoundingClientRect();
    const total = pin.offsetHeight - window.innerHeight;
    const p = Math.min(Math.max(-r.top / total, 0), 1);
    const dist = track.scrollWidth - window.innerWidth;
    track.style.transform = `translate3d(${-dist * p}px,0,0)`;
    bar.style.setProperty('--p', p.toFixed(3));
    count.textContent = String(Math.min(slides, Math.floor(p * slides) + 1)).padStart(2, '0');
  };
  const req = () => { if (!ticking) { ticking = true; requestAnimationFrame(upd); } };
  window.addEventListener('scroll', req, { passive: true });
  window.addEventListener('resize', req);
  upd();

  // Короткая «перетасовка» букв у названия модели, когда слайд въезжает в кадр
  if (reduce) return;
  const glyphs = 'JACTXRSM0123456789';
  const io = new IntersectionObserver(ens => ens.forEach(en => {
    if (!en.isIntersecting) return;
    const el = en.target, final = el.dataset.final || (el.dataset.final = el.textContent);
    let n = 0;
    const t = setInterval(() => {
      el.textContent = [...final].map((c, i) => (i < n / 2 ? c : glyphs[Math.floor(Math.random() * glyphs.length)])).join('');
      if (++n > final.length * 2) { clearInterval(t); el.textContent = final; }
    }, 45);
  }), { threshold: 0.6 });
  pin.querySelectorAll('.v3-slide-code').forEach(el => io.observe(el));
})();
