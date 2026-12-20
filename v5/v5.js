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

  // Карта: векторный зум через viewBox (щипок, ctrl+колесо, кнопки), перетаскивание, карточка объекта по тапу
  var box = document.querySelector('.geo__mapbox'), map = box && box.querySelector('.geo__map');
  if (box && map) {
    var VB = map.viewBox.baseVal, W0 = VB.width, H0 = VB.height, S = 1, X = 0, Y = 0, MAX = 5, pts = {}, start = null, moved = 0;
    var btnIn = box.querySelector('[data-z="1"]'), btnOut = box.querySelector('[data-z="-1"]');
    var DIRS = { '#fd5c01': 'Очистные сооружения и вода', '#21577b': 'Строительство и проектирование', '#326b50': 'Энергетика и дороги' };
    var REG = { 'Бишкек': 'Чуйская область', 'Талас': 'Таласская область', 'Каракол': 'Иссык-Кульская область', 'Нарын': 'Нарынская область', 'Джалал-Абад': 'Джалал-Абадская область', 'Ош': 'Ошская область', 'Баткен': 'Баткенская область' };
    var cities = [].map.call(map.querySelectorAll('.geo__city'), function (g) { var b = g.querySelector('polygon').getBBox(); return { n: g.querySelector('text').textContent, x: b.x + b.width / 2, y: b.y + b.height / 2 }; });
    var tip = document.createElement('div'); tip.className = 'geo__tip'; tip.hidden = true; tip.setAttribute('role', 'status'); box.appendChild(tip);
    var cur = null;
    var apply = function () {
      var w = W0 / S, h = H0 / S;
      X = Math.min(W0 - w, Math.max(0, X)); Y = Math.min(H0 - h, Math.max(0, Y));
      map.setAttribute('viewBox', X + ' ' + Y + ' ' + w + ' ' + h);
      map.style.setProperty('--zs', (1 / S).toFixed(4));
      box.classList.toggle('is-zoomed', S > 1.01);
      if (btnIn) btnIn.disabled = S >= MAX - 0.01; if (btnOut) btnOut.disabled = S <= 1.01;
      placeTip();
    };
    var toSvg = function (px, py) { var r = map.getBoundingClientRect(); return [X + (px - r.left) / r.width * W0 / S, Y + (py - r.top) / r.height * H0 / S]; };
    var zoomAt = function (ns, px, py) {
      ns = Math.max(1, Math.min(MAX, ns));
      var p = toSvg(px, py), r = map.getBoundingClientRect();
      S = ns; X = p[0] - (px - r.left) / r.width * W0 / S; Y = p[1] - (py - r.top) / r.height * H0 / S; apply();
    };
    var anim = function (target) {
      var r = map.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2, s0 = S, t0 = performance.now();
      (function step(t) { var k = Math.min(1, (t - t0) / 280), e = 1 - Math.pow(1 - k, 3); zoomAt(s0 + (target - s0) * e, cx, cy); if (k < 1) requestAnimationFrame(step); })(t0);
    };
    box.querySelectorAll('.geo__zoom button').forEach(function (b) {
      b.addEventListener('click', function () { anim(Math.max(1, Math.min(MAX, S * (b.dataset.z === '1' ? 1.7 : 1 / 1.7)))); });
      b.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    });
    function placeTip() {
      if (!cur || tip.hidden) return;
      var bb = cur.getBBox(), cx = bb.x + bb.width / 2, cy = bb.y;
      var r = map.getBoundingClientRect(), br = box.getBoundingClientRect();
      var px = r.left - br.left + (cx - X) / (W0 / S) * r.width, py = r.top - br.top + (cy - Y) / (H0 / S) * r.height;
      var half = tip.offsetWidth / 2, lim = box.clientWidth;
      tip.style.left = Math.max(half, Math.min(lim - half, px)) + 'px'; tip.style.top = py + 'px';
      tip.style.setProperty('--ax', '0px');
      var vis = px >= 0 && px <= lim && py >= 0 && py <= box.clientHeight;
      tip.style.visibility = vis ? '' : 'hidden';
    }
    var show = function (p) {
      if (cur) cur.classList.remove('is-on');
      cur = p; p.classList.add('is-on');
      var bb = p.getBBox(), cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2, best = cities[0], bd = 1e9;
      cities.forEach(function (c) { var d = Math.hypot(c.x - cx, c.y - cy); if (d < bd) { bd = d; best = c; } });
      var col = (p.getAttribute('fill') || '').toLowerCase();
      tip.innerHTML = '';
      var b = document.createElement('b'); b.textContent = REG[best.n] || best.n;
      var sp = document.createElement('span'), i = document.createElement('i'); i.style.background = col;
      sp.appendChild(i); sp.appendChild(document.createTextNode(DIRS[col] || 'Объект SBG'));
      tip.appendChild(b); tip.appendChild(sp); tip.hidden = false; placeTip();
    };
    var hide = function () { tip.hidden = true; if (cur) cur.classList.remove('is-on'); cur = null; };
    map.querySelectorAll('.geo__pts polygon').forEach(function (p) { p.setAttribute('tabindex', '0'); p.setAttribute('role', 'button'); p.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); show(p); } }); });
    box.addEventListener('pointerdown', function (e) {
      pts[e.pointerId] = [e.clientX, e.clientY]; moved = 0;
      var ids = Object.keys(pts);
      if (ids.length === 2) { var a = pts[ids[0]], c = pts[ids[1]]; start = { d: Math.hypot(a[0] - c[0], a[1] - c[1]), s: S }; }
      else start = { p: [e.clientX, e.clientY], x: X, y: Y };
      if (S > 1.01 || ids.length === 2) { try { box.setPointerCapture(e.pointerId); } catch (er) {} }
    });
    box.addEventListener('pointermove', function (e) {
      if (!(e.pointerId in pts) || !start) return;
      pts[e.pointerId] = [e.clientX, e.clientY];
      var ids = Object.keys(pts);
      if (ids.length === 2 && start.d) {
        var a = pts[ids[0]], c = pts[ids[1]], d = Math.hypot(a[0] - c[0], a[1] - c[1]); moved = 99;
        zoomAt(start.s * d / start.d, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2);
      } else if (ids.length === 1 && start.p) {
        var dx = e.clientX - start.p[0], dy = e.clientY - start.p[1]; moved = Math.max(moved, Math.abs(dx) + Math.abs(dy));
        if (S > 1.01) { var r = map.getBoundingClientRect(); X = start.x - dx / r.width * W0 / S; Y = start.y - dy / r.height * H0 / S; apply(); }
      }
    });
    var end = function (e) {
      var wasTap = moved < 6 && Object.keys(pts).length === 1;
      delete pts[e.pointerId];
      var ids = Object.keys(pts);
      start = ids.length === 1 ? { p: pts[ids[0]], x: X, y: Y } : null;
      if (e.type === 'pointerup' && wasTap) {
        var t = e.target.closest ? e.target.closest('.geo__pts polygon') : null;
        if (t) show(t); else if (!tip.contains(e.target)) hide();
      }
    };
    box.addEventListener('pointerup', end); box.addEventListener('pointercancel', end);
    document.addEventListener('pointerdown', function (e) { if (!box.contains(e.target)) hide(); });
    box.addEventListener('wheel', function (e) {
      if (!e.ctrlKey) return;
      e.preventDefault(); zoomAt(S * Math.exp(-e.deltaY * 0.01), e.clientX, e.clientY);
    }, { passive: false });
    window.addEventListener('resize', placeTip);
    apply();
  }
})();
