/* «Живой» слой основного сайта: появление первого экрана, смена машин в карточке,
   кнопки с прокруткой текста, появление заголовков и карточек при прокрутке, прячущаяся шапка. */
(function () {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement;
  const fmt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');

  /* ---------- Разбивка текста: буквы (chars) или слова (words) ---------- */
  function split(el, mode) {
    let i = 0;
    el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim());
    const walk = node => [...node.childNodes].forEach(ch => {
      if (ch.nodeType === 3) {
        const frag = document.createDocumentFragment();
        ch.textContent.split(/(\s+)/).forEach(part => {
          if (!part) return;
          if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); return; }
          const w = document.createElement('span'); w.className = 'w'; w.setAttribute('aria-hidden', 'true');
          if (mode === 'chars') {
            [...part].forEach(c => { const s = document.createElement('span'); s.className = 'c'; s.textContent = c; s.style.setProperty('--i', i++); w.appendChild(s); });
          } else { const s = document.createElement('span'); s.className = 'wi'; s.textContent = part; s.style.setProperty('--i', i++); w.appendChild(s); }
          frag.appendChild(w);
        });
        ch.replaceWith(frag);
      } else if (ch.nodeType === 1 && ch.tagName !== 'BR') walk(ch);
    });
    walk(el);
  }

  /* ---------- Кнопки: текст уезжает вверх, снизу приходит такой же ---------- */
  document.querySelectorAll('.btn, .header-phone').forEach(btn => {
    [...btn.childNodes].forEach(n => {
      if (n.nodeType !== 3 || !n.textContent.trim()) return;
      const t = n.textContent.trim();
      const roll = document.createElement('span'); roll.className = 'btn-roll';
      roll.innerHTML = '<span></span><span aria-hidden="true"></span>';
      roll.children[0].textContent = t; roll.children[1].textContent = t;
      n.replaceWith(roll);
    });
  });

  /* ---------- Первый экран ---------- */
  const hero = document.querySelector('.hero');
  if (hero && !reduce) {
    const line = hero.querySelector('.hero-line');
    if (line) split(line, 'chars');
    const em = hero.querySelector('.hero-sub em');
    const to = em && +em.textContent.replace(/\D/g, '');
    if (to) {
      const from = to * 0.6, dur = 1500, t0 = performance.now() + 750;
      const step = now => {
        const p = Math.min(Math.max((now - t0) / dur, 0), 1);
        em.firstChild.textContent = em.textContent.replace(/[\d\s]+\d/, fmt(from + (to - from) * (1 - Math.pow(1 - p, 4))));
        if (p < 1) requestAnimationFrame(step);
      };
      em.textContent = em.textContent; // один текстовый узел
      requestAnimationFrame(step);
    }
  }

  /* ---------- Карточка в первом экране: смена машин + наклон за мышкой ---------- */
  const card = document.querySelector('.hero-car');
  if (card) {
    const media = card.querySelector('.hero-car-media');
    const label = card.querySelector('.hero-car-label');
    const SHOW = ['js8', 'x200b', 'js6', 't9', 't8', 'rf8', 'm4'];
    const TIME = 5000;
    const prefix = location.pathname.startsWith('/uz') ? '/uz' : '';
    const models = SHOW.map(slug => {
      const link = document.querySelector(`.model-card a[href="${prefix}/models/${slug}/"]`);
      const c = link && link.closest('.model-card');
      if (!c) return null;
      const alt = c.querySelector('img').alt;
      const tag = alt.includes(' — ') ? alt.split(' — ').slice(1).join(' — ') : '';
      return { slug, url: `${prefix}/models/${slug}/`, img: `/images/cars/${slug}-hero.webp`,
               name: c.querySelector('h3').textContent.trim(), tag, price: c.querySelector('.model-info > p').textContent.trim(), alt };
    }).filter(Boolean);
    card.style.setProperty('--lv-time', TIME + 'ms');

    const setLabel = m => {
      const t = label.children[0]; t.textContent = '';
      const b = document.createElement('b'); b.textContent = m.name; t.appendChild(b);
      if (m.tag) { const i = document.createElement('i'); i.textContent = ' ' + m.tag; t.appendChild(i); }
      label.children[1].textContent = m.price;
    };
    if (models[0] && label) setLabel(models[0]);
    if (models.length > 1 && media && label) {
      // следующую машину грузим заранее, но только одну и после загрузки страницы
      const preload = k => { const i = new Image(); i.decoding = 'async'; i.src = models[k % models.length].img; };
      let idx = 0, timer = null, busy = false, hover = false, visible = true;
      const show = next => {
        if (busy) return; busy = true;
        const m = models[next], oldImg = media.querySelector('img');
        const img = new Image(); img.src = m.img; img.alt = m.alt; img.width = 1440; img.height = 800; img.decoding = 'async';
        const go = () => {
          oldImg.classList.remove('lv-in'); oldImg.classList.add('lv-out');
          label.classList.add('is-out');
          setTimeout(() => {
            img.classList.add('lv-in'); media.appendChild(img); oldImg.remove();
            card.href = m.url;
            label.classList.remove('is-out'); label.classList.add('is-pre');
            setLabel(m);
            label.offsetWidth; label.classList.remove('is-pre');
            idx = next; busy = false;
          }, reduce ? 0 : 520);
        };
        img.decode ? img.decode().then(go, go) : go();
      };
      const restart = () => {
        clearTimeout(timer);
        card.classList.remove('is-playing'); card.offsetWidth;
        if (reduce || hover || !visible || document.hidden) return;
        card.classList.add('is-playing');
        preload(idx + 1);
        timer = setTimeout(() => { show((idx + 1) % models.length); setTimeout(restart, 600); }, TIME);
      };
      card.addEventListener('mouseenter', () => { hover = true; restart(); });
      card.addEventListener('mouseleave', () => { hover = false; restart(); });
      document.addEventListener('visibilitychange', restart);
      new IntersectionObserver(e => { visible = e[0].isIntersecting; restart(); }).observe(card);
      setTimeout(restart, reduce ? 0 : 1600); // после появления карточки
    }

    // наклон за мышкой (только компьютер)
    if (!reduce && window.matchMedia('(pointer: fine)').matches) {
      card.addEventListener('mousemove', ev => {
        const r = card.getBoundingClientRect();
        const x = (ev.clientX - r.left) / r.width - 0.5, y = (ev.clientY - r.top) / r.height - 0.5;
        card.style.animation = 'none';
        card.classList.add('is-tilting');
        card.style.transform = `perspective(1000px) rotateY(${x * 7}deg) rotateX(${-y * 6}deg)`;
      });
      card.addEventListener('mouseleave', () => { card.style.transform = ''; });
    }
  }

  /* ---------- Появление при прокрутке ---------- */
  if (!reduce && 'IntersectionObserver' in window) {
    document.querySelectorAll('.section-title, .cta-banner-text h2').forEach(el => { split(el, 'words'); el.classList.add('lv-words'); });
    const groups = ['.model-card', '.service-card', '.about-card', '.about-check', '.contact-item', '.footer-col'];
    groups.forEach(sel => {
      const items = [...document.querySelectorAll(sel)];
      items.forEach((el, k) => { el.classList.add('lv-item'); el.style.setProperty('--k', k % 6); });
    });
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
    }), { rootMargin: '0px 0px -10% 0px', threshold: 0.05 });
    document.querySelectorAll('.lv-words, .lv-item').forEach(el => io.observe(el));
  }

  /* ---------- Шапка прячется при прокрутке вниз ---------- */
  const header = document.querySelector('.header');
  if (header) {
    let last = scrollY;
    addEventListener('scroll', () => {
      const y = scrollY;
      if (document.documentElement.classList.contains('menu-open')) return;
      header.classList.toggle('lv-hide', y > last && y > 300);
      last = y;
    }, { passive: true });
  }
})();
