(function () {
  // Стрелки в кнопках: две копии, чтобы при наведении стрелка «проезжала» насквозь
  document.querySelectorAll('.btn__c > svg, .arr > svg, .proj__go > svg').forEach(function (svg) {
    var box = document.createElement('span');
    var href = (svg.querySelector('use') || {}).getAttribute ? svg.querySelector('use').getAttribute('href') : '';
    box.className = 'ax' + (href === '#i-al' ? ' ax--l' : href === '#i-atr' ? ' ax--d' : '');
    box.setAttribute('aria-hidden', 'true');
    svg.parentNode.insertBefore(box, svg);
    box.appendChild(svg);
    box.appendChild(svg.cloneNode(true));
  });
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Фоновое видео первого экрана
  var video = document.querySelector('.hero__video');
  if (video) {
    if (reduce) {
      video.removeAttribute('autoplay'); video.pause();
    } else {
      video.muted = true;
      var play = function () { var p = video.play(); if (p && p.catch) p.catch(function () {}); };
      play();
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (es) { es.forEach(function (e) { e.isIntersecting ? play() : video.pause(); }); }, { threshold: 0.05 }).observe(video);
      }
      document.addEventListener('visibilitychange', function () { if (!document.hidden) play(); });
    }
  }

  // Тень шапки при прокрутке
  var hdr = document.querySelector('.hdr');
  var onScroll = function () { hdr.classList.toggle('is-scrolled', window.scrollY > 10); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // Мобильное меню
  var menu = document.getElementById('menu');
  var openBtn = document.querySelector('.hdr .ic--menu');
  var closeBtn = menu.querySelector('.menu__close');
  function setMenu(open) {
    menu.classList.toggle('is-open', open);
    menu.setAttribute('aria-hidden', open ? 'false' : 'true');
    openBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    document.body.classList.toggle('menu-open', open);
    if (open) closeBtn.focus(); else openBtn.focus({ preventScroll: true });
  }
  openBtn.addEventListener('click', function () { setMenu(true); });
  closeBtn.addEventListener('click', function () { setMenu(false); });
  menu.addEventListener('click', function (e) {
    if (e.target === menu || e.target.closest('.menu__nav a, .menu__cta')) setMenu(false);
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.classList.contains('is-open')) setMenu(false); });

  // Появление блоков при прокрутке
  var counters = [].slice.call(document.querySelectorAll('[data-count]'));
  function countUp(el) {
    var to = +el.dataset.count, from = +(el.dataset.from || 0), t0 = null, dur = 1400;
    if (reduce) return;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min((t - t0) / dur, 1), e = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(from + (to - from) * e);
      if (p < 1) requestAnimationFrame(step);
    }
    el.textContent = from; requestAnimationFrame(step);
  }
  // карусель новостей: карточки за краем экрана появляются вместе со всем блоком
  var newsEl = document.querySelector('.news');
  if (newsEl) { newsEl.querySelectorAll('.rv').forEach(function (el) { el.classList.remove('rv'); }); newsEl.classList.add('rv'); }
  // метки городов на мобилке увеличиваются вокруг своей соты
  document.querySelectorAll('.geo__city').forEach(function (g) {
    var b = g.querySelector('polygon').getBBox();
    g.style.transformBox = 'view-box'; g.style.transformOrigin = (b.x + b.width / 2) + 'px ' + (b.y + b.height / 2) + 'px';
  });
  var targets = [].slice.call(document.querySelectorAll('.rv, .stages'));
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        var el = e.target;
        el.classList.add('is-in');
        el.querySelectorAll('[data-count]').forEach(countUp);
        io.unobserve(el);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    targets.forEach(function (el) { io.observe(el); });
    // соты на карте — по очереди
    document.querySelectorAll('.geo__pts polygon').forEach(function (p, i) { p.style.transitionDelay = (0.5 + i * 0.05) + 's'; });
    document.querySelectorAll('.geo__city').forEach(function (p, i) { p.style.transitionDelay = (0.9 + i * 0.09) + 's'; });
  } else {
    targets.forEach(function (el) { el.classList.add('is-in'); });
  }

  // Портфолио: стрелки меняют главный объект
  var projs = document.querySelector('.projs');
  document.querySelectorAll('.arr').forEach(function (b) {
    b.addEventListener('click', function () {
      var items = projs.children;
      if (+b.dataset.dir > 0) projs.appendChild(items[0]); else projs.insertBefore(items[items.length - 1], items[0]);
      projs.classList.remove('is-swap'); void projs.offsetWidth; projs.classList.add('is-swap');
    });
  });

  // Выпадающий список: цвет текста после выбора
  var sel = document.querySelector('.form__sel select');
  if (sel) sel.addEventListener('change', function () { sel.classList.toggle('has-val', !!sel.value); });

  // Форма заявки: проверка обязательных полей
  var form = document.querySelector('.form');
  if (form) {
    var note = form.querySelector('.form__note');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var ok = true;
      ['name', 'phone'].forEach(function (n) {
        var f = form.elements[n], bad = !f.value.trim() || (n === 'phone' && f.value.replace(/\D/g, '').length < 9);
        f.classList.toggle('is-err', bad); if (bad) ok = false;
      });
      var agree = form.querySelector('.form__agree input');
      if (!agree.checked) ok = false;
      if (!ok) { note.textContent = 'Заполните имя, телефон и отметьте согласие'; note.className = 'form__note is-bad'; return; }
      note.textContent = 'Спасибо! Перезвоним в течение рабочего дня.'; note.className = 'form__note is-ok'; form.reset();
      if (sel) sel.classList.remove('has-val');
    });
  }

  var mqM = window.matchMedia('(max-width: 1100px)');

  // Новости: перетаскивание мышью (на телефоне листается пальцем само)
  if (newsEl) {
    var dx0 = 0, sl0 = 0, dragging = false, moved = false;
    newsEl.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || !mqM.matches) return;
      dragging = true; moved = false; dx0 = e.clientX; sl0 = newsEl.scrollLeft;
    });
    window.addEventListener('pointermove', function (e) {
      if (!dragging) return;
      var d = e.clientX - dx0;
      if (Math.abs(d) > 4) { moved = true; newsEl.classList.add('is-drag'); }
      newsEl.scrollLeft = sl0 - d;
    });
    window.addEventListener('pointerup', function () {
      if (!dragging) return; dragging = false;
      if (moved) {
        var cards = newsEl.children, best = 0, bd = 1e9, base = newsEl.getBoundingClientRect().left;
        var pad = parseFloat(getComputedStyle(newsEl).paddingLeft) || 0;
        for (var i = 0; i < cards.length; i++) { var dd = Math.abs(cards[i].getBoundingClientRect().left - base - pad); if (dd < bd) { bd = dd; best = i; } }
        newsEl.classList.remove('is-drag');
        newsEl.scrollTo({ left: cards[best].offsetLeft - pad, behavior: 'smooth' });
      }
    });
    newsEl.addEventListener('dragstart', function (e) { e.preventDefault(); });
  }

  // Карта на мобилке: зум щипком, колёсиком и кнопками, перетаскивание
  var box = document.querySelector('.geo__mapbox'), map = box && box.querySelector('.geo__map');
  if (box && map) {
    var S = 1, X = 0, Y = 0, MAX = 4, pts = {}, start = null;
    var btnIn = box.querySelector('[data-z="1"]'), btnOut = box.querySelector('[data-z="-1"]');
    var clamp = function () {
      var w = map.clientWidth, h = map.clientHeight;
      X = Math.min(0, Math.max(w - w * S, X)); Y = Math.min(0, Math.max(h - h * S, Y));
    };
    var apply = function (anim) {
      clamp();
      box.classList.toggle('is-anim', !!anim);
      map.style.transform = S === 1 ? '' : 'translate(' + X + 'px,' + Y + 'px) scale(' + S + ')';
      box.classList.toggle('is-zoomed', S > 1.01);
      if (btnIn) btnIn.disabled = S >= MAX - 0.01; if (btnOut) btnOut.disabled = S <= 1.01;
    };
    var zoomAt = function (ns, cx, cy, anim) {
      ns = Math.max(1, Math.min(MAX, ns));
      X = cx - (cx - X) * ns / S; Y = cy - (cy - Y) * ns / S; S = ns; apply(anim);
    };
    var local = function (e) { var r = box.getBoundingClientRect(), cs = getComputedStyle(box); return [e.clientX - r.left - parseFloat(cs.paddingLeft), e.clientY - r.top - parseFloat(cs.paddingTop)]; };
    box.querySelectorAll('.geo__zoom button').forEach(function (b) {
      b.addEventListener('click', function () { zoomAt(S * (b.dataset.z === '1' ? 1.6 : 1 / 1.6), map.clientWidth / 2, map.clientHeight / 2, true); });
      b.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    });
    box.addEventListener('pointerdown', function (e) {
      if (!mqM.matches) return;
      pts[e.pointerId] = local(e);
      var ids = Object.keys(pts);
      if (ids.length === 2) {
        var a = pts[ids[0]], c = pts[ids[1]];
        start = { d: Math.hypot(a[0] - c[0], a[1] - c[1]), s: S };
      } else start = { p: pts[e.pointerId], x: X, y: Y };
      if (S > 1.01 || ids.length === 2) box.setPointerCapture(e.pointerId);
    });
    box.addEventListener('pointermove', function (e) {
      if (!(e.pointerId in pts) || !start) return;
      pts[e.pointerId] = local(e);
      var ids = Object.keys(pts);
      if (ids.length === 2 && start.d) {
        var a = pts[ids[0]], c = pts[ids[1]], d = Math.hypot(a[0] - c[0], a[1] - c[1]);
        zoomAt(start.s * d / start.d, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, false);
      } else if (ids.length === 1 && start.p && S > 1.01) {
        X = start.x + pts[e.pointerId][0] - start.p[0]; Y = start.y + pts[e.pointerId][1] - start.p[1]; apply(false);
      }
    });
    var end = function (e) {
      delete pts[e.pointerId];
      var ids = Object.keys(pts);
      start = ids.length === 1 ? { p: pts[ids[0]], x: X, y: Y } : null;
    };
    box.addEventListener('pointerup', end); box.addEventListener('pointercancel', end);
    box.addEventListener('wheel', function (e) {
      if (!mqM.matches || (!e.ctrlKey && S <= 1.01 && e.deltaY > 0)) return;
      if (!e.ctrlKey && S <= 1.01) return;
      e.preventDefault(); var p = local(e); zoomAt(S * Math.exp(-e.deltaY * 0.01), p[0], p[1], false);
    }, { passive: false });
    mqM.addEventListener && mqM.addEventListener('change', function () { S = 1; X = Y = 0; apply(false); });
    apply(false);
  }
})();