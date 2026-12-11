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

  /* ---------- Кнопки: цвет растекается кругом от точки, где зашла мышка или палец ---------- */
  document.querySelectorAll('.btn, .header-phone, .tab-btn, .social-btn').forEach(btn => {
    const fill = document.createElement('span'); fill.className = 'btn-fill'; fill.setAttribute('aria-hidden', 'true');
    btn.prepend(fill);
    const at = e => {
      const r = btn.getBoundingClientRect();
      btn.style.setProperty('--fx', (e.clientX - r.left) + 'px');
      btn.style.setProperty('--fy', (e.clientY - r.top) + 'px');
      btn.style.setProperty('--fsize', Math.hypot(r.width, r.height) * 2.2 + 'px');
    };
    btn.addEventListener('mouseenter', at);
    btn.addEventListener('mouseleave', at);
    // на телефоне наведения нет — заливка от места касания
    btn.addEventListener('pointerdown', e => {
      if (e.pointerType === 'mouse') return;
      at(e); btn.classList.add('is-pressed');
      setTimeout(() => btn.classList.remove('is-pressed'), 650);
    });
  });

  /* ---------- Первый экран ---------- */
  const hero = document.querySelector('.hero');
  if (hero && !reduce) {
    const line = hero.querySelector('.hero-line');
    if (line) { split(line, 'chars'); line.classList.add('lv-mask'); }
    const txt = hero.querySelector('.hero-text');
    if (txt) { split(txt, 'chars'); txt.classList.add('lv-read', 'is-in'); }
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
    const TIME = 3000; // как часто меняется машина (мс)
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
          // плавная перекрёстная смена: обе машины видны одновременно
          oldImg.classList.remove('lv-in', 'lv-first'); oldImg.classList.add('lv-out');
          img.classList.add('lv-in'); media.appendChild(img);
          card.href = m.url;
          label.classList.add('is-out');
          setTimeout(() => {
            label.classList.remove('is-out'); label.classList.add('is-pre');
            setLabel(m);
            label.offsetWidth; label.classList.remove('is-pre');
          }, reduce ? 0 : 380);
          setTimeout(() => { oldImg.remove(); idx = next; busy = false; }, reduce ? 0 : 1150);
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


  /* ---------- «Сейчас открыто» по времени Ташкента ---------- */
  const btns = document.querySelector('.hero-btns');
  if (btns) {
    const uz = document.documentElement.lang === 'uz';
    const now = new Date(Date.now() + (new Date().getTimezoneOffset() + 300) * 60000); // UTC+5
    const d = now.getDay(), mins = now.getHours() * 60 + now.getMinutes();
    const wk = d >= 1 && d <= 5;
    const open = wk ? [510, 1200] : [540, 1020];
    const isOpen = mins >= open[0] && mins < open[1];
    const hhmm = m => `${Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')}`;
    let text;
    if (isOpen) text = uz ? `Hozir ochiq, ${hhmm(open[1])} gacha` : `Сейчас открыто, до ${hhmm(open[1])}`;
    else {
      const today = mins < open[0];
      const nd = today ? d : (d + 1) % 7;
      const t = hhmm(nd >= 1 && nd <= 5 ? 510 : 540);
      text = uz ? (today ? `Bugun ${t} da ochamiz` : `Ertaga ${t} da ochamiz`) : (today ? `Откроемся сегодня в ${t}` : `Откроемся завтра в ${t}`);
    }
    const st = document.createElement('p');
    st.className = 'lv-status' + (isOpen ? ' is-open' : '');
    st.innerHTML = '<i aria-hidden="true"></i><span></span>';
    st.lastChild.textContent = text;
    btns.after(st);
  }

  /* ---------- Свет за карточкой следует за мышкой ---------- */
  if (hero && !reduce && window.matchMedia('(pointer: fine)').matches) {
    hero.addEventListener('mousemove', e => {
      const r = hero.getBoundingClientRect();
      hero.style.setProperty('--mx', ((e.clientX - r.left) / r.width * 100).toFixed(1) + '%');
      hero.style.setProperty('--my', ((e.clientY - r.top) / r.height * 100).toFixed(1) + '%');
    });
  }

  /* ---------- Бегущая строка ускоряется при прокрутке ---------- */
  const marq = document.querySelector('.lv-marquee > div');
  if (marq && !reduce) {
    let x = 0, speed = 0, lastY = scrollY, w = 0;
    const measure = () => { w = marq.scrollWidth / 2; };
    measure(); addEventListener('resize', measure);
    addEventListener('scroll', () => { speed += Math.abs(scrollY - lastY) * 0.06; lastY = scrollY; }, { passive: true });
    const tick = () => {
      speed *= 0.92;
      x -= 0.45 + Math.min(speed, 14);
      if (w && -x >= w) x += w;
      marq.style.transform = `translate3d(${x}px,0,0)`;
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }


  /* ---------- Услуги: переключение панелей ---------- */
  document.querySelectorAll('.svc').forEach(box => {
    const tabs = [...box.querySelectorAll('.svc-tab')], panels = [...box.querySelectorAll('.svc-panel')];
    const pick = i => {
      tabs.forEach((t, k) => { t.classList.toggle('is-active', k === i); t.setAttribute('aria-selected', k === i); });
      panels.forEach((p, k) => p.classList.toggle('is-active', k === i));
    };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => pick(i));
      if (window.matchMedia('(pointer: fine)').matches) t.addEventListener('mouseenter', () => pick(i));
    });
  });

  /* ---------- Кнопки с готовым текстом заявки ---------- */
  document.querySelectorAll('[data-comment]').forEach(a => a.addEventListener('click', () => {
    const form = document.getElementById('contactForm');
    if (!form) return;
    const ta = form.querySelector('textarea[name="comment"]');
    if (ta) ta.value = a.dataset.comment;
    setTimeout(() => { const n = form.querySelector('input[name="name"]'); n && n.focus({ preventScroll: true }); }, 700);
  }));

  /* ---------- О компании: свет за мышкой на карточках ---------- */
  document.querySelectorAll('.about-card').forEach(c => c.addEventListener('mousemove', e => {
    const r = c.getBoundingClientRect();
    c.style.setProperty('--sx', (e.clientX - r.left) + 'px');
    c.style.setProperty('--sy', (e.clientY - r.top) + 'px');
  }));

  /* ---------- Появление при прокрутке ---------- */
  if (!reduce && 'IntersectionObserver' in window) {
    document.querySelectorAll('.section-title, .cta-banner-text h2').forEach(el => { split(el, 'chars'); el.classList.add('lv-mask', 'lv-scroll'); });
    document.querySelectorAll('.section-desc, .about-text > p, .contact-info > p, .cta-banner-text p').forEach(el => { split(el, 'chars'); el.classList.add('lv-read', 'lv-scroll'); });
    // полоса с типами машин: количество и переход к фильтру
    document.querySelectorAll('.lv-cats a').forEach(a => {
      const n = document.querySelectorAll(`.model-card[data-cat="${a.dataset.cat}"]`).length;
      const b = a.querySelector('b'); if (b) b.textContent = n;
      a.addEventListener('click', () => { const t = document.querySelector(`.model-tabs [data-filter="${a.dataset.cat}"]`); t && t.click(); });
      a.classList.add('lv-item');
    });
    const groups = ['.model-card', '.service-card', '.about-card', '.about-check', '.contact-item', '.footer-col'];
    groups.forEach(sel => {
      const items = [...document.querySelectorAll(sel)];
      items.forEach((el, k) => { el.classList.add('lv-item'); el.style.setProperty('--k', k % 6); });
    });
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (en.isIntersecting) {
        const el = en.target; el.classList.add('is-in'); io.unobserve(el);
        // после появления убираем задержки, чтобы наведение срабатывало сразу
        if (el.classList.contains('lv-item')) setTimeout(() => el.classList.remove('lv-item', 'is-in'), 1700);
      }
    }), { rootMargin: '0px 0px -10% 0px', threshold: 0.05 });
    document.querySelectorAll('.lv-scroll, .lv-item').forEach(el => io.observe(el));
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
