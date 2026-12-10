/* Вариант 1: картинка машины плывёт за курсором над строкой прайса (только компьютер). */
(function () {
  if (!window.matchMedia('(hover: hover) and (pointer: fine) and (min-width: 1001px)').matches) return;
  const box = document.querySelector('.v1-cursor-img'), img = box && box.querySelector('img');
  if (!box) return;
  let x = 0, y = 0, cx = 0, cy = 0, raf = 0;
  const loop = () => {
    cx += (x - cx) * 0.18; cy += (y - cy) * 0.18;
    box.style.left = cx + 24 + 'px'; box.style.top = cy - 90 + 'px';
    raf = requestAnimationFrame(loop);
  };
  document.querySelectorAll('.v1-row').forEach(row => {
    const src = row.querySelector('.v1-row-img img').getAttribute('src');
    row.addEventListener('mouseenter', ev => {
      img.src = src; box.classList.add('is-on');
      if (!raf) { cx = x = ev.clientX; cy = y = ev.clientY; loop(); }
    });
    row.addEventListener('mouseleave', () => { box.classList.remove('is-on'); cancelAnimationFrame(raf); raf = 0; });
    row.addEventListener('mousemove', ev => { x = ev.clientX; y = ev.clientY; });
  });
})();
