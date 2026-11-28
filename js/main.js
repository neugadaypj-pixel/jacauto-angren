/* ============================================
   JAC MOTORS ANGREN — Premium JavaScript
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {
    initPreloader();
    initHeader();
    initRevealAnimations();
    initModelTabs();
    initModelCarousel();
    initModelCardClicks();
    initMobileMenu();
    initSmoothScroll();
    initForm();
    initNavHighlight();
    initScrollToTop();
});

/* --- Preloader --- */
function initPreloader() {
    const p = document.getElementById('preloader');
    if (!p) return;

    let done = false;
    const hide = () => {
        if (done) return;
        done = true;
        p.classList.add('hidden');
        setTimeout(() => { if (p) p.remove(); }, 1000);
    };

    // Если страница уже загружена (кэш) — убираем сразу
    if (document.readyState === 'complete') {
        setTimeout(hide, 400);
    } else {
        window.addEventListener('load', () => setTimeout(hide, 500), { once: true });
    }
    // Страховка: внешние CDN могут грузиться долго, экран не должен «застрять»
    setTimeout(hide, 4000);
}

/* --- Header scroll --- */
function initHeader() {
    const header = document.getElementById('header');
    if (!header) return;
    window.addEventListener('scroll', () => {
        header.classList.toggle('scrolled', window.scrollY > 60);
    }, { passive: true });
}

/* --- Reveal animations --- */
function initRevealAnimations() {
    const reveals = document.querySelectorAll('.reveal-up, .reveal-left, .reveal-right');
    if (!reveals.length) return;
    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry, i) => {
            if (entry.isIntersecting) {
                setTimeout(() => entry.target.classList.add('revealed'), Math.min(i * 80, 400));
                observer.unobserve(entry.target);
            }
        });
    }, { rootMargin: '0px 0px -40px 0px', threshold: 0.1 });
    reveals.forEach(el => observer.observe(el));
}

/* --- Model filter tabs --- */
function initModelTabs() {
    const tabs = document.querySelectorAll('.tab-btn');
    const cards = document.querySelectorAll('.model-card');
    if (!tabs.length || !cards.length) return;
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            const filter = tab.dataset.filter;
            cards.forEach((card, i) => {
                if (filter === 'all' || card.dataset.cat === filter) {
                    card.classList.remove('hidden-card');
                    card.style.animation = `fadeIn 0.4s ease ${i * 0.06}s both`;
                } else {
                    card.classList.add('hidden-card');
                    card.style.animation = '';
                }
            });
            // Rebuild carousel dots after filtering
            if (window.rebuildCarouselDots) window.rebuildCarouselDots();
        });
    });
}

/* --- Model carousel (mobile swipe) --- */
function initModelCarousel() {
    const grid = document.getElementById('modelsGrid');
    const prevBtn = document.getElementById('carouselPrev');
    const nextBtn = document.getElementById('carouselNext');
    const dotsContainer = document.getElementById('carouselDots');
    if (!grid || !prevBtn || !nextBtn || !dotsContainer) return;

    const isCarouselActive = () => window.innerWidth <= 768;

    function getVisibleCards() {
        return Array.from(grid.querySelectorAll('.model-card')).filter(c => !c.classList.contains('hidden-card'));
    }

    function scrollToCard(index) {
        const cards = getVisibleCards();
        if (index < 0 || index >= cards.length) return;
        const card = cards[index];
        const gridRect = grid.getBoundingClientRect();
        const cardRect = card.getBoundingClientRect();
        const scrollOffset = grid.scrollLeft + cardRect.left - gridRect.left - (grid.clientWidth - card.offsetWidth) / 2;
        grid.scrollTo({ left: scrollOffset, behavior: 'smooth' });
    }

    function getCurrentIndex() {
        const cards = getVisibleCards();
        if (!cards.length) return 0;
        const gridCenter = grid.scrollLeft + grid.clientWidth / 2;
        let closest = 0;
        let closestDist = Infinity;
        cards.forEach((card, i) => {
            const cardCenter = card.offsetLeft + card.offsetWidth / 2;
            const dist = Math.abs(gridCenter - cardCenter);
            if (dist < closestDist) { closest = i; closestDist = dist; }
        });
        return closest;
    }

    function updateDots() {
        const cards = getVisibleCards();
        const dots = dotsContainer.querySelectorAll('.carousel-dot');
        const current = getCurrentIndex();
        dots.forEach((dot, i) => {
            dot.classList.toggle('active', i === current);
        });
        prevBtn.disabled = current === 0;
        nextBtn.disabled = current >= cards.length - 1;
    }

    var _rebuildLock = false;
    function rebuildCarouselDots() {
        if (!isCarouselActive()) return;
        if (_rebuildLock) return;
        _rebuildLock = true;
        // Triple-clear to guarantee no ghost nodes survive
        dotsContainer.innerHTML = '';
        dotsContainer.textContent = '';
        var child;
        while ((child = dotsContainer.firstChild)) { child.remove(); }
        
        const cards = getVisibleCards();
        cards.forEach(function(_, i) {
            var dot = document.createElement('button');
            dot.className = 'carousel-dot';
            dot.setAttribute('aria-label', 'Модель ' + (i + 1));
            dot.addEventListener('click', (function(idx) { return function(e) { e.preventDefault(); scrollToCard(idx); }; })(i));
            dotsContainer.appendChild(dot);
        });
        updateDots();
        _rebuildLock = false;
    }

    // Expose to global scope so model tabs can call it
    window.rebuildCarouselDots = rebuildCarouselDots;

    // Arrow buttons
    prevBtn.addEventListener('click', function() {
        var idx = getCurrentIndex();
        if (idx > 0) scrollToCard(idx - 1);
    });
    nextBtn.addEventListener('click', function() {
        var idx = getCurrentIndex();
        var cards = getVisibleCards();
        if (idx < cards.length - 1) scrollToCard(idx + 1);
    });

    // Scroll listener to update dots
    grid.addEventListener('scroll', updateDots, { passive: true });

    // Only show/hide dots on resize — don't rebuild
    window.addEventListener('resize', function() {
        if (isCarouselActive()) {
            dotsContainer.style.display = 'flex';
        } else {
            dotsContainer.style.display = 'none';
        }
    });

    // Initial build if mobile
    if (isCarouselActive()) {
        rebuildCarouselDots();
    }
}

/* --- Clickable model cards — entire card navigates to car page --- */
function initModelCardClicks() {
    const grid = document.getElementById('modelsGrid');
    if (!grid) return;

    grid.addEventListener('click', function(e) {
        // Find the closest .model-card ancestor
        const card = e.target.closest('.model-card');
        if (!card) return;

        // If user clicked the explicit link, let it handle natively
        if (e.target.closest('.model-link')) return;

        // Otherwise navigate via the card's inner link href
        const link = card.querySelector('.model-link');
        if (link) {
            window.location.href = link.getAttribute('href');
        }
    });
}

/* --- Mobile menu --- */
function initMobileMenu() {
    const hamburger = document.getElementById('hamburger');
    const nav = document.getElementById('nav');
    if (!hamburger || !nav) return;

    const overlay = document.createElement('div');
    overlay.className = 'nav-overlay';
    document.body.appendChild(overlay);

    // Prevent scroll-through on the underlay while menu is open
    function preventScroll(e) {
        e.preventDefault();
    }

    const closeMenu = () => {
        hamburger.classList.remove('active');
        nav.classList.remove('active');
        overlay.classList.remove('active');
        document.documentElement.classList.remove('menu-open');
        document.removeEventListener('touchmove', preventScroll, { passive: false });
    };

    const openMenu = () => {
        hamburger.classList.add('active');
        nav.classList.add('active');
        overlay.classList.add('active');
        document.documentElement.classList.add('menu-open');
        document.addEventListener('touchmove', preventScroll, { passive: false });
    };

    hamburger.addEventListener('click', (e) => {
        e.preventDefault();
        nav.classList.contains('active') ? closeMenu() : openMenu();
    });

    overlay.addEventListener('click', closeMenu);
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', closeMenu);
    });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && nav.classList.contains('active')) closeMenu();
    });
    window.addEventListener('resize', () => {
        if (window.innerWidth > 1024 && nav.classList.contains('active')) closeMenu();
    });
}

/* --- Smooth scroll --- */
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const id = this.getAttribute('href');
            if (id === '#') return;
            const target = document.querySelector(id);
            if (!target) return;
            e.preventDefault();
            window.scrollTo({ top: target.offsetTop - 80, behavior: 'smooth' });
        });
    });
}

/* --- Contact form --- */
const API_BASE = 'https://jacauto-angren-bot.onrender.com';
const FALLBACK_PHONE_MSG = 'Позвоните нам: 71 200 77 11';

function initForm() {
    const form = document.getElementById('contactForm');
    if (!form) return;

    // Бесплатный Render засыпает при простое: будим сервер заранее,
    // чтобы к моменту отправки заявки он уже отвечал.
    fetch(API_BASE + '/health', { mode: 'cors', cache: 'no-store' }).catch(() => {});

    const status = document.createElement('p');
    status.className = 'form-status';
    status.setAttribute('role', 'status');
    status.setAttribute('aria-live', 'polite');
    status.style.cssText = 'margin-top:12px;font-size:14px;line-height:1.4;display:none';
    form.appendChild(status);

    const showStatus = (text, isError) => {
        status.textContent = text;
        status.style.color = isError ? '#E0311A' : '#8A8A8A';
        status.style.display = text ? 'block' : 'none';
    };

    form.querySelectorAll('input, textarea').forEach(el => {
        el.addEventListener('input', () => { el.style.borderColor = ''; });
    });

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        const nameInput = form.querySelector('input[type="text"]');
        const phoneInput = form.querySelector('input[type="tel"]');
        const modelSelect = form.querySelector('select');
        // На странице модели выпадающего списка нет — модель приходит из скрытого поля
        const modelHidden = form.querySelector('input[name="model"]');
        const commentInput = form.querySelector('textarea');

        const name = nameInput ? nameInput.value.trim() : '';
        const phone = phoneInput ? phoneInput.value.trim() : '';
        const model = modelSelect ? modelSelect.value : (modelHidden ? modelHidden.value : '');
        const comment = commentInput ? commentInput.value.trim() : '';

        // Validate
        let valid = true;
        if (!name && nameInput) { nameInput.style.borderColor = '#E0311A'; valid = false; }
        if (!phone && phoneInput) { phoneInput.style.borderColor = '#E0311A'; valid = false; }
        if (!valid) { showStatus('Укажите имя и номер телефона.', true); return; }

        const btn = form.querySelector('button[type="submit"]');
        const origText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Отправка...';
        btn.disabled = true;
        showStatus('', false);

        const controller = new AbortController();
        const abortTimer = setTimeout(() => controller.abort(), 60000);
        const slowTimer = setTimeout(() => {
            showStatus('Сервер просыпается, это может занять до минуты. Не закрывайте страницу…', false);
        }, 5000);

        try {
            const res = await fetch(API_BASE + '/api/submit', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, phone, model, comment }),
                signal: controller.signal
            });

            let data = {};
            try { data = await res.json(); } catch (_) { /* не JSON — обработаем ниже */ }

            if (res.ok && data.ok) {
                form.innerHTML = '<div style="text-align:center;padding:40px 0"><i class="fas fa-check-circle" style="font-size:48px;color:#E0311A;margin-bottom:16px"></i><h3>Заявка отправлена!</h3><p style="color:#8A8A8A;margin-top:8px">Мы свяжемся с вами в ближайшее время</p></div>';
                return;
            }
            showStatus(data.error || ('Ошибка отправки. ' + FALLBACK_PHONE_MSG), true);
        } catch (err) {
            showStatus('Сервер временно недоступен. ' + FALLBACK_PHONE_MSG, true);
        } finally {
            clearTimeout(abortTimer);
            clearTimeout(slowTimer);
            if (document.body.contains(btn)) {
                btn.innerHTML = origText;
                btn.disabled = false;
            }
        }
    });
}

/* --- Nav highlight --- */
function initNavHighlight() {
    const sections = document.querySelectorAll('section[id]');
    const links = document.querySelectorAll('.nav-link');
    window.addEventListener('scroll', () => {
        let current = '';
        sections.forEach(s => { if (window.scrollY + 150 >= s.offsetTop && window.scrollY + 150 < s.offsetTop + s.offsetHeight) current = s.id; });
        links.forEach(l => l.classList.toggle('active', l.getAttribute('href') === '#' + current));
    }, { passive: true });
}

/* --- Scroll to top --- */
function initScrollToTop() {
    var btn = document.createElement('button');
    btn.className = 'scroll-top';
    btn.setAttribute('aria-label', 'Наверх');
    btn.innerHTML = '<i class="fas fa-chevron-up"></i>';
    document.body.appendChild(btn);
    
    window.addEventListener('scroll', function() {
        btn.classList.toggle('visible', window.scrollY > 500);
    }, { passive: true });
    
    btn.addEventListener('click', function() {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

/* --- Inject card animation --- */
const style = document.createElement('style');
style.textContent = '@keyframes fadeIn{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}';
document.head.appendChild(style);
