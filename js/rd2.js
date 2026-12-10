/* Вариант 2: линия шагов заполняется при прокрутке; плитки «Для чего машина» включают нужный фильтр. */
(function () {
  const list = document.querySelector('.v2-steplist'), line = document.querySelector('.v2-steps-line');
  if (list && line) {
    const items = [...list.querySelectorAll('li')];
    const upd = () => {
      const r = list.getBoundingClientRect(), mid = window.innerHeight * 0.6;
      const p = Math.min(Math.max((mid - r.top) / r.height, 0), 1);
      line.style.setProperty('--p', p.toFixed(3));
      items.forEach(li => li.classList.toggle('is-on', li.getBoundingClientRect().top < mid));
    };
    upd(); window.addEventListener('scroll', upd, { passive: true }); window.addEventListener('resize', upd);
  }
  document.querySelectorAll('[data-jump]').forEach(a => a.addEventListener('click', () => {
    const btn = document.querySelector(`.v2-models [data-filter="${a.dataset.jump}"]`);
    if (btn) setTimeout(() => btn.click(), 450);
  }));
})();
