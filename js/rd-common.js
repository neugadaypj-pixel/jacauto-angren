/* Общий код вариантов редизайна (preview/1, 2, 3): шапка, меню, появление блоков,
   анимация текста, фильтр каталога, форма заявки (тот же бот, что и на основном сайте). */
(function () {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Шапка и меню ---------- */
  const header = document.querySelector('.rd-header');
  const onScroll = () => header && header.classList.toggle('is-scrolled', window.scrollY > 40);
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });

  const toggle = document.querySelector('[data-menu-toggle]');
  if (toggle) {
    const close = () => { document.body.classList.remove('menu-open'); toggle.setAttribute('aria-expanded', 'false'); };
    toggle.addEventListener('click', () => {
      const open = document.body.classList.toggle('menu-open');
      toggle.setAttribute('aria-expanded', String(open));
    });
    document.querySelectorAll('.rd-menu a').forEach(a => a.addEventListener('click', close));
    document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  }

  /* ---------- Разбивка текста на буквы/слова для анимации ---------- */
  // data-split="chars" | "words": каждое слово/буква оборачивается в span с --i (порядковый номер)
  document.querySelectorAll('[data-split]').forEach(el => {
    const mode = el.dataset.split;
    let i = 0;
    const walk = node => {
      [...node.childNodes].forEach(ch => {
        if (ch.nodeType === 3) {
          const frag = document.createDocumentFragment();
          ch.textContent.split(/(\s+)/).forEach(part => {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            const w = document.createElement('span'); w.className = 'w';
            if (mode === 'chars') {
              [...part].forEach(c => { const s = document.createElement('span'); s.className = 'c'; s.textContent = c; s.style.setProperty('--i', i++); w.appendChild(s); });
            } else { const s = document.createElement('span'); s.className = 'wi'; s.textContent = part; s.style.setProperty('--i', i++); w.appendChild(s); }
            frag.appendChild(w);
          });
          ch.replaceWith(frag);
        } else if (ch.nodeType === 1 && ch.tagName !== 'BR') walk(ch);
      });
    };
    el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim());
    walk(el);
    el.querySelectorAll('.w').forEach(w => w.setAttribute('aria-hidden', 'true'));
  });

  /* ---------- Появление при прокрутке ---------- */
  const revealEls = document.querySelectorAll('[data-reveal], [data-split]');
  if (reduce || !('IntersectionObserver' in window)) {
    revealEls.forEach(el => el.classList.add('is-in'));
  } else {
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
    }), { rootMargin: '0px 0px -12% 0px', threshold: 0.05 });
    revealEls.forEach(el => io.observe(el));
  }

  /* ---------- Счётчики: data-count="209000000" ---------- */
  const fmt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  document.querySelectorAll('[data-count]').forEach(el => {
    const to = +el.dataset.count;
    if (reduce) { el.textContent = fmt(to); return; }
    const run = () => {
      const from = to * 0.55, dur = 1500, t0 = performance.now();
      const step = now => {
        const p = Math.min((now - t0) / dur, 1);
        el.textContent = fmt(from + (to - from) * (1 - Math.pow(1 - p, 4)));
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    const io = new IntersectionObserver(en => { if (en[0].isIntersecting) { run(); io.disconnect(); } });
    io.observe(el);
  });

  /* ---------- Фильтр каталога с плавной перестановкой (FLIP) ---------- */
  document.querySelectorAll('[data-filter-group]').forEach(group => {
    const list = document.querySelector(group.dataset.filterGroup);
    if (!list) return;
    const items = [...list.children];
    group.addEventListener('click', e => {
      const btn = e.target.closest('[data-filter]');
      if (!btn) return;
      group.querySelectorAll('[data-filter]').forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
      const f = btn.dataset.filter;
      const first = new Map(items.map(it => [it, it.getBoundingClientRect()]));
      items.forEach(it => { it.hidden = !(f === 'all' || it.dataset.cat === f); });
      if (reduce) return;
      items.forEach(it => {
        if (it.hidden) return;
        const a = first.get(it), b = it.getBoundingClientRect();
        const wasHidden = a.width === 0;
        const dx = a.left - b.left, dy = a.top - b.top;
        it.animate(wasHidden
          ? [{ opacity: 0, transform: 'scale(.94) translateY(16px)' }, { opacity: 1, transform: 'none' }]
          : [{ transform: `translate(${dx}px, ${dy}px)` }, { transform: 'none' }],
          { duration: 520, easing: 'cubic-bezier(.22,1,.36,1)' });
      });
    });
  });

  /* ---------- Форма заявки ---------- */
  const API_BASE = 'https://jacauto-angren-bot.onrender.com';
  const T = {
    fill: 'Укажите имя и номер телефона.',
    consent: 'Подтвердите согласие на обработку персональных данных.',
    sending: 'Отправляем…',
    waking: 'Сервер просыпается, это может занять до минуты. Не закрывайте страницу…',
    fail: 'Не получилось отправить заявку. Позвоните нам: 71 200 77 11',
    okTitle: 'Заявка отправлена',
    okText: 'Мы перезвоним вам в ближайшее время.'
  };
  const form = document.getElementById('contactForm');
  if (form) {
    fetch(API_BASE + '/health', { mode: 'cors', cache: 'no-store' }).catch(() => {});
    const status = form.querySelector('.rd-form-status');
    const say = (t, err) => { status.textContent = t; status.classList.toggle('is-error', !!err); };
    form.addEventListener('input', e => e.target.removeAttribute('aria-invalid'));
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const v = n => (form.elements[n] ? form.elements[n].value.trim() : '');
      const name = v('name'), phone = v('phone'), model = v('model'), comment = v('comment');
      if (!name) form.elements.name.setAttribute('aria-invalid', 'true');
      if (!phone) form.elements.phone.setAttribute('aria-invalid', 'true');
      if (!name || !phone) return say(T.fill, true);
      if (!form.elements.consent.checked) { form.elements.consent.setAttribute('aria-invalid', 'true'); return say(T.consent, true); }
      const btn = form.querySelector('button[type="submit"]'), label = btn.textContent;
      btn.disabled = true; btn.textContent = T.sending; say('');
      const ctrl = new AbortController();
      const abort = setTimeout(() => ctrl.abort(), 60000), slow = setTimeout(() => say(T.waking), 5000);
      try {
        const res = await fetch(API_BASE + '/api/submit', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name, phone, model, comment }), signal: ctrl.signal
        });
        let data = {}; try { data = await res.json(); } catch (_) {}
        if (res.ok && data.ok) {
          form.classList.add('is-sent');
          form.innerHTML = `<div class="rd-form-ok" role="status"><strong>${T.okTitle}</strong><p>${T.okText}</p></div>`;
          return;
        }
        say(data.error || T.fail, true);
      } catch (_) { say(T.fail, true); }
      finally { clearTimeout(abort); clearTimeout(slow); if (document.body.contains(btn)) { btn.disabled = false; btn.textContent = label; } }
    });
    // кнопки «Хочу эту модель» подставляют модель в форму
    document.querySelectorAll('[data-pick-model]').forEach(b => b.addEventListener('click', () => {
      if (form.elements.model) form.elements.model.value = b.dataset.pickModel;
    }));
  }
})();
