// Анимации вариантов первого экрана (страницы /preview/a/ и /preview/b/).
(function () {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fmt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');

  // ---------- Вариант A ----------
  const heroA = document.querySelector('.hero-a');
  if (heroA) {
    // Цена «от …» набегает от меньшего числа
    const em = heroA.querySelector('[data-count]');
    if (em && !reduce) {
      const to = +em.dataset.count, from = to * 0.6, dur = 1400, t0 = performance.now() + 450;
      em.textContent = fmt(from);
      const step = now => {
        const p = Math.min(Math.max((now - t0) / dur, 0), 1);
        em.textContent = fmt(from + (to - from) * (1 - Math.pow(1 - p, 4)));
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }
    // Карточка слегка поворачивается за мышкой (только компьютер)
    const card = heroA.querySelector('.hero-car');
    if (card && !reduce && window.matchMedia('(pointer: fine)').matches) {
      card.addEventListener('animationend', e => {
        if (e.animationName !== 'haCar') return;
        card.style.animation = 'none';
        card.addEventListener('mousemove', ev => {
          const r = card.getBoundingClientRect();
          const x = (ev.clientX - r.left) / r.width - 0.5, y = (ev.clientY - r.top) / r.height - 0.5;
          card.classList.add('is-tilting');
          card.style.transform = `perspective(1000px) rotateY(${x * 7}deg) rotateX(${-y * 6}deg) translateY(-4px)`;
        });
        card.addEventListener('mouseleave', () => { card.style.transform = ''; });
      });
    }
  }

  // ---------- Вариант B ----------
  const heroB = document.querySelector('.hero-b');
  if (!heroB) return;
  const models = JSON.parse(document.getElementById('hbData').textContent);
  const $ = s => heroB.querySelector(s);
  const car = $('.hb-car'), code = $('.hb-code span'), plate = $('.hb-plate'), specs = $('.hb-specs');
  const tabs = [...heroB.querySelectorAll('.hb-tab')];
  const TIME = 6000;
  let idx = 0, timer = null, auto = !reduce;

  // заранее грузим картинки, чтобы смена была плавной
  models.forEach(m => { const i = new Image(); i.src = m.img; });

  // огромный код модели подгоняем под ширину сцены (X200 длиннее, чем T9)
  const stage = heroB.querySelector('.hb-stage');
  function fitCode() {
    const w = stage.clientWidth, len = code.textContent.length;
    code.style.fontSize = Math.min(w / (len * 0.86), stage.clientHeight * 0.75) + 'px';
  }
  fitCode(); window.addEventListener('resize', fitCode);

  function fill(m) {
    plate.querySelector('.hb-plate-name').textContent = m.name;
    plate.querySelector('.hb-plate-tag').textContent = m.tag;
    plate.querySelector('.hb-plate-price').textContent = m.price;
    plate.querySelector('a').href = m.url;
    specs.innerHTML = m.specs.map(([v, k]) => `<div class="hb-spec"><b>${v}</b><small>${k}</small></div>`).join('');
  }

  car.addEventListener('animationend', () => car.classList.remove('hb-enter'), { once: true });
  code.addEventListener('animationend', () => code.classList.remove('hb-enter-code'), { once: true });

  function play() {
    if (!auto) return;
    clearTimeout(timer); tabs[idx].classList.remove('playing'); void tabs[idx].offsetWidth;
    tabs[idx].classList.add('playing');
    timer = setTimeout(() => show((idx + 1) % models.length), TIME);
  }

  function show(n) {
    if (n === idx) return;
    const m = models[n];
    tabs.forEach((t, i) => { t.setAttribute('aria-selected', i === n); t.tabIndex = i === n ? 0 : -1; t.classList.remove('playing'); });
    idx = n;
    const rail = tabs[n].parentElement;  // на телефоне лента прокручивается к активной модели
    if (rail.scrollWidth > rail.clientWidth) rail.scrollTo({ left: tabs[n].offsetLeft - 16, behavior: reduce ? 'auto' : 'smooth' });
    if (reduce) {
      car.src = m.img; car.alt = m.alt; code.textContent = m.code; fill(m); fitCode();
    } else {
      car.classList.add('out'); code.classList.add('out'); plate.classList.add('swap'); specs.classList.add('swap');
      setTimeout(() => {
        car.src = m.img; car.alt = m.alt; code.textContent = m.code; fill(m); fitCode();
        car.classList.replace('out', 'in'); code.classList.replace('out', 'in');
        requestAnimationFrame(() => requestAnimationFrame(() => {
          car.classList.remove('in'); code.classList.remove('in');
          plate.classList.remove('swap'); specs.classList.remove('swap');
        }));
      }, 480);
    }
    play();
  }

  function stopAuto() { auto = false; clearTimeout(timer); tabs.forEach(t => t.classList.remove('playing')); }

  tabs.forEach((t, i) => {
    t.addEventListener('click', () => { stopAuto(); show(i); });
    t.addEventListener('keydown', e => {
      const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      e.preventDefault(); stopAuto();
      const j = (idx + d + models.length) % models.length; show(j); tabs[j].focus();
    });
  });
  // пауза, пока человек смотрит на экран мышкой
  heroB.addEventListener('mouseenter', () => { if (auto) { clearTimeout(timer); tabs[idx].classList.remove('playing'); } });
  heroB.addEventListener('mouseleave', play);

  heroB.style.setProperty('--hb-time', TIME + 'ms');
  setTimeout(play, 1600);
})();
