/* Вариант 4: стрелки у «рядов салона» листают карточки вбок. */
(function () {
  document.querySelectorAll('.v4-aisle').forEach(aisle => {
    const row = aisle.querySelector('.v4-row');
    const [prev, next] = aisle.querySelectorAll('.v4-arrow');
    const upd = () => {
      prev.disabled = row.scrollLeft < 4;
      next.disabled = row.scrollLeft + row.clientWidth >= row.scrollWidth - 4;
    };
    aisle.querySelectorAll('.v4-arrow').forEach(b => b.addEventListener('click', () => {
      row.scrollBy({ left: +b.dataset.dir * row.clientWidth * 0.9 });
    }));
    row.addEventListener('scroll', upd, { passive: true });
    window.addEventListener('resize', upd);
    upd();
  });
})();
