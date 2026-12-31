/* Перевод строк скрипта: словарь window.SBG_T подставляет сборка tools/build_i18n.mjs */
function SBG_L(s) { return (window.SBG_T || {})[s] || s; }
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
      var v = Math.round(from + (to - from) * e); el.textContent = el.dataset.fmt === 'sp' ? String(v).replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0') : v;
      if (p < 1) requestAnimationFrame(step);
    }
    el.textContent = from; requestAnimationFrame(step);
  }
  // карусель новостей: карточки за краем экрана появляются вместе со всем блоком
  var scrollers = [].slice.call(document.querySelectorAll('.news, .hscroll'));
  var mqS = window.matchMedia('(max-width: 1100px)');
  if (mqS.matches) scrollers.forEach(function (sc) { sc.querySelectorAll('.rv').forEach(function (el) { el.classList.remove('rv'); }); sc.classList.add('rv'); });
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
  } else {
    targets.forEach(function (el) { el.classList.add('is-in'); });
  }

  // Портфолио: стрелки меняют главный объект
  var projs = document.querySelector('.projs');
  if (projs) document.querySelectorAll('.arr').forEach(function (b) {
    b.addEventListener('click', function () {
      var items = projs.children;
      if (+b.dataset.dir > 0) projs.appendChild(items[0]); else projs.insertBefore(items[items.length - 1], items[0]);
      projs.classList.remove('is-swap'); void projs.offsetWidth; projs.classList.add('is-swap');
    });
  });

  // Выпадающий список: цвет текста после выбора
  document.querySelectorAll('.form__sel select').forEach(function (sel) {
    sel.addEventListener('change', function () { sel.classList.toggle('has-val', !!sel.value); });
  });

  // Формы заявки: проверка обязательных полей, затем страница «Спасибо»
  document.querySelectorAll('form.form').forEach(function (form) {
    var note = form.querySelector('.form__note');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var ok = true;
      [].forEach.call(form.querySelectorAll('[required]:not([type=checkbox])'), function (f) {
        var bad = !f.value.trim() || (f.name === 'phone' && f.value.replace(/\D/g, '').length < 9);
        f.classList.toggle('is-err', bad); if (bad) ok = false;
      });
      var agree = form.querySelector('.form__agree input');
      if (agree && !agree.checked) ok = false;
      if (!ok) { note.textContent = SBG_L('Заполните обязательные поля и отметьте согласие'); note.className = 'form__note is-bad'; return; }
      if (form.dataset.thanks) { window.location.href = form.dataset.thanks; return; }
      note.textContent = SBG_L('Спасибо! Перезвоним в течение рабочего дня.'); note.className = 'form__note is-ok'; form.reset();
    });
    form.addEventListener('input', function (e) { if (e.target.classList.contains('is-err') && e.target.value.trim()) e.target.classList.remove('is-err'); });
  });

  var mqM = window.matchMedia('(max-width: 1100px)');

  // Карусели (новости и др.): перетаскивание мышью (на телефоне листается пальцем само)
  scrollers.forEach(function (newsEl) {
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
  });

  // Фильтры (портфолио, новости): чипы с data-f, карточки с data-cat
  document.querySelectorAll('[data-filter]').forEach(function (bar) {
    var scope = document.querySelector(bar.dataset.filter);
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('[data-f]'); if (!b || !scope) return;
      bar.querySelectorAll('[data-f]').forEach(function (x) { x.classList.toggle('is-on', x === b); x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      var f = b.dataset.f;
      scope.querySelectorAll('[data-cat]').forEach(function (c) {
        var show = f === 'all' || (' ' + c.dataset.cat + ' ').indexOf(' ' + f + ' ') > -1;
        c.hidden = !show;
        if (show) { c.classList.remove('is-pop'); void c.offsetWidth; c.classList.add('is-pop'); }
      });
      scope.classList.toggle('is-filtered', f !== 'all');
      scope.classList.toggle('is-empty', ![].some.call(scope.querySelectorAll('[data-cat]'), function (c) { return !c.hidden; }));
    });
  });

  // Продукты: навигация-чипы подсвечивают видимый продукт
  var pnav = document.querySelector('.pnav');
  if (pnav) {
    var links = [].slice.call(pnav.querySelectorAll('a')), cur = null;
    var tg = links.map(function (a) { return document.querySelector(a.getAttribute('href')); }).filter(Boolean);
    var setOn = function (id) { if (id === cur) return; cur = id; links.forEach(function (a) { var on = a.getAttribute('href') === '#' + id; a.classList.toggle('is-on', on); if (on && mqM.matches) pnav.scrollTo({ left: a.offsetLeft - 20, behavior: 'smooth' }); }); };
    var pick = function () {
      var lim = innerHeight * 0.4, best = null, row = [];
      tg.forEach(function (t) { var y = t.getBoundingClientRect().top; if (y > lim) return; if (best === null || y > best + 4) { best = y; row = [t]; } else if (Math.abs(y - best) <= 4) row.push(t); });
      if (!row.length) row = [tg[0]];
      var h = location.hash.slice(1), hit = row.filter(function (t) { return t.id === h; })[0];
      setOn((hit || row[0]).id);
    };
    var tk = false;
    addEventListener('scroll', function () { if (!tk) { tk = true; requestAnimationFrame(function () { tk = false; pick(); }); } }, { passive: true });
    addEventListener('hashchange', pick); pick();
  }

  // Поле «Прикрепить файл»: показываем имя выбранного файла
  document.querySelectorAll('.attach input[type=file]').forEach(function (inp) {
    var lab = inp.closest('.attach').querySelector('.attach__s'), def = lab.textContent;
    inp.addEventListener('change', function () { lab.textContent = inp.files.length ? [].map.call(inp.files, function (f) { return f.name; }).join(', ') : def; });
  });

  // Карта: контур — SVG (зум через viewBox, всегда чёткий), соты и города — HTML-слой постоянного экранного размера
  var box = document.querySelector('.geo__mapbox'), map = box && box.querySelector('.geo__map');
  if (box && map) {
    var VB = map.viewBox.baseVal, W0 = VB.width, H0 = VB.height, S = 1, X = 0, Y = 0, MAX = 3, pts = {}, start = null, moved = 0;
    var btnIn = box.querySelector('[data-z="1"]'), btnOut = box.querySelector('[data-z="-1"]');
    var DIRS = { '#fd5c01': 'Очистные сооружения и вода', '#21577b': 'Строительство и проектирование', '#326b50': 'Энергетика и дороги' };
    var REG = { 'Бишкек': 'Чуйская область', 'Талас': 'Таласская область', 'Каракол': 'Иссык-Кульская область', 'Нарын': 'Нарынская область', 'Джалал-Абад': 'Джалал-Абадская область', 'Ош': 'Ошская область', 'Баткен': 'Баткенская область' };
    Object.keys(REG).forEach(function (k) { REG[SBG_L(k)] = SBG_L(REG[k]); });
    var layer = document.createElement('div'); layer.className = 'geo__layer'; box.appendChild(layer);
    var marks = [];
    var cities = [].map.call(map.querySelectorAll('.geo__city'), function (g, i) {
      var hb = g.querySelector('polygon').getBBox(), rb = g.querySelector('rect').getBBox();
      var c = { n: g.querySelector('text').textContent, x: hb.x + hb.width / 2, y: hb.y + hb.height / 2 };
      var el = document.createElement('span'); el.className = 'geo__ct' + (rb.x + rb.width / 2 < c.x ? ' is-l' : '') + (rb.y + rb.height / 2 < c.y ? ' is-t' : ' is-b');
      el.style.setProperty('--i', i);
      var em = document.createElement('em'); em.textContent = c.n; el.appendChild(document.createElement('i')); el.appendChild(em);
      layer.appendChild(el); marks.push({ el: el, x: c.x, y: c.y }); return c;
    });
    map.querySelectorAll('.geo__pts polygon').forEach(function (p, i) {
      var bb = p.getBBox(), x = bb.x + bb.width / 2, y = bb.y + bb.height / 2, col = (p.getAttribute('fill') || '').toLowerCase(), best = cities[0], bd = 1e9;
      cities.forEach(function (c) { var d = Math.hypot(c.x - x, c.y - y); if (d < bd) { bd = d; best = c; } });
      var reg = REG[best.n] || best.n, dir = SBG_L(DIRS[col] || 'Объект SBG');
      var el = document.createElement('button'); el.type = 'button'; el.className = 'geo__pt';
      el.style.setProperty('--c', col); el.style.setProperty('--i', i);
      el.setAttribute('aria-label', reg + ', ' + dir);
      el.dataset.reg = reg; el.dataset.dir = dir;
      layer.insertBefore(el, layer.firstChild); marks.push({ el: el, x: x, y: y });
    });
    map.querySelector('.geo__pts').style.display = 'none'; map.querySelector('.geo__cities').style.display = 'none';
    var tip = document.createElement('div'); tip.className = 'geo__tip'; tip.hidden = true; tip.setAttribute('role', 'status'); box.appendChild(tip);
    var cur = null;
    var scr = function (x, y) {
      var r = map.getBoundingClientRect(), br = box.getBoundingClientRect();
      return [r.left - br.left + (x - X) / (W0 / S) * r.width, r.top - br.top + (y - Y) / (H0 / S) * r.height];
    };
    var layout = function () {
      var r = map.getBoundingClientRect(), br = box.getBoundingClientRect();
      var L = r.left - br.left, T = r.top - br.top, Rr = L + r.width, B = T + r.height, zoomed = S > 1.01;
      marks.forEach(function (m) {
        var p = scr(m.x, m.y), out = zoomed && (p[0] < L - 2 || p[0] > Rr + 2 || p[1] < T - 2 || p[1] > B + 2);
        m.el.style.transform = 'translate(' + p[0].toFixed(1) + 'px,' + p[1].toFixed(1) + 'px)';
        m.el.classList.toggle('is-out', out);
      });
      if (zoomed) layer.style.clipPath = 'inset(' + T + 'px ' + (box.clientWidth - Rr) + 'px ' + (box.clientHeight - B) + 'px ' + L + 'px)';
      else layer.style.clipPath = '';
      placeTip();
    };
    var apply = function () {
      var w = W0 / S, h = H0 / S;
      X = Math.min(W0 - w, Math.max(0, X)); Y = Math.min(H0 - h, Math.max(0, Y));
      map.setAttribute('viewBox', X + ' ' + Y + ' ' + w + ' ' + h);
      box.classList.toggle('is-zoomed', S > 1.01);
      if (btnIn) btnIn.disabled = S >= MAX - 0.01; if (btnOut) btnOut.disabled = S <= 1.01;
      layout();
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
      b.addEventListener('click', function () { anim(Math.max(1, Math.min(MAX, S * (b.dataset.z === '1' ? 1.45 : 1 / 1.45)))); });
      b.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    });
    function placeTip() {
      if (!cur || tip.hidden) return;
      var m = cur.getBoundingClientRect(), br = box.getBoundingClientRect();
      var px = m.left + m.width / 2 - br.left, py = m.top + m.height / 2 - br.top - 8;
      var half = tip.offsetWidth / 2, lim = box.clientWidth;
      tip.style.left = Math.max(half, Math.min(lim - half, px)) + 'px'; tip.style.top = py + 'px';
      tip.style.visibility = cur.classList.contains('is-out') ? 'hidden' : '';
    }
    var show = function (el) {
      if (cur) cur.classList.remove('is-on');
      cur = el; el.classList.add('is-on');
      tip.innerHTML = '';
      var b = document.createElement('b'); b.textContent = el.dataset.reg;
      var sp = document.createElement('span'), i = document.createElement('i'); i.style.background = el.style.getPropertyValue('--c');
      sp.appendChild(i); sp.appendChild(document.createTextNode(el.dataset.dir));
      tip.appendChild(b); tip.appendChild(sp); tip.hidden = false; placeTip();
    };
    var hide = function () { tip.hidden = true; if (cur) cur.classList.remove('is-on'); cur = null; };
    layer.addEventListener('click', function (e) { var t = e.target.closest('.geo__pt'); if (t && moved < 6) show(t); });
    box.addEventListener('pointerdown', function (e) {
      if (e.target.closest('.geo__tip')) return;
      pts[e.pointerId] = [e.clientX, e.clientY]; moved = 0;
      var ids = Object.keys(pts);
      if (ids.length === 2) { var a = pts[ids[0]], c = pts[ids[1]]; start = { d: Math.hypot(a[0] - c[0], a[1] - c[1]), s: S }; }
      else start = { p: [e.clientX, e.clientY], x: X, y: Y };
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
        if (S > 1.01 && moved > 5) { var r = map.getBoundingClientRect(); X = start.x - dx / r.width * W0 / S; Y = start.y - dy / r.height * H0 / S; apply(); }
      }
    });
    var end = function (e) {
      var wasTap = moved < 6;
      delete pts[e.pointerId];
      var ids = Object.keys(pts);
      start = ids.length === 1 ? { p: pts[ids[0]], x: X, y: Y } : null;
      if (e.type === 'pointerup' && wasTap && !e.target.closest('.geo__pt, .geo__tip, .geo__zoom')) hide();
    };
    box.addEventListener('pointerup', end); box.addEventListener('pointercancel', end);
    document.addEventListener('pointerdown', function (e) { if (!box.contains(e.target)) hide(); });
    box.addEventListener('wheel', function (e) {
      if (!e.ctrlKey) return;
      e.preventDefault(); zoomAt(S * Math.exp(-e.deltaY * 0.01), e.clientX, e.clientY);
    }, { passive: false });
    window.addEventListener('resize', layout);
    apply();
  }
})();

/* Брендбук: слайдер (стрелки, клавиатура, свайп, содержание, весь экран, ссылка на слайд #sN) */
(function () {
  var box = document.querySelector('.bb'); if (!box) return;
  var main = box.querySelector('.bb__main'), track = box.querySelector('.bb__track'), toc = box.querySelector('.bb__toc');
  var slides = track.children, links = toc.querySelectorAll('[data-bb]'), full = box.querySelector('[data-bb-full]');
  var prev = box.querySelector('[data-bb-prev]'), next = box.querySelector('[data-bb-next]');
  var cur = -1, reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function mark(i) {
    if (i === cur || !slides[i]) return;
    if (links[cur]) { links[cur].classList.remove('is-on'); links[cur].removeAttribute('aria-current'); }
    cur = i;
    var a = links[i]; a.classList.add('is-on'); a.setAttribute('aria-current', 'true');
    box.querySelector('[data-bb-n]').textContent = i + 1;
    box.querySelector('[data-bb-t]').textContent = a.querySelector('b').textContent;
    full.href = slides[i].firstElementChild.src;
    prev.disabled = i === 0; next.disabled = i === slides.length - 1;
    [i + 1, i - 1].forEach(function (j) { if (slides[j]) slides[j].firstElementChild.loading = 'eager'; });
    if (toc.scrollHeight > toc.clientHeight + 4) toc.scrollTop = a.getBoundingClientRect().top - toc.getBoundingClientRect().top + toc.scrollTop - toc.clientHeight / 2;
  }
  function go(i, jump) {
    i = Math.max(0, Math.min(slides.length - 1, i));
    slides[i].firstElementChild.loading = 'eager';
    track.scrollTo({ left: i * track.clientWidth, behavior: jump || reduce || Math.abs(i - cur) > 1 ? 'instant' : 'smooth' });
    mark(i); history.replaceState(null, '', '#s' + (i + 1));
  }
  var tm, w = track.clientWidth;
  track.addEventListener('scroll', function () {
    clearTimeout(tm);
    tm = setTimeout(function () { if (track.clientWidth === w) mark(Math.round(track.scrollLeft / w)); }, 120);
  }, { passive: true });
  new ResizeObserver(function () { if (track.clientWidth !== w) { w = track.clientWidth; track.scrollTo({ left: cur * w, behavior: 'instant' }); } }).observe(track);
  prev.addEventListener('click', function () { go(cur - 1); });
  next.addEventListener('click', function () { go(cur + 1); });
  toc.addEventListener('click', function (e) {
    var a = e.target.closest('[data-bb]'); if (!a) return;
    e.preventDefault(); go(a.dataset.bb - 1);
    if (innerWidth <= 1100) box.scrollIntoView({ behavior: reduce ? 'instant' : 'smooth' });
  });
  document.addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey || e.target.closest('input, textarea, select')) return;
    var d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return;
    e.preventDefault(); go(cur + d);
  });
  /* На телефоне и планшете ссылка открывает слайд отдельно — его можно увеличить пальцами */
  if (main.requestFullscreen && innerWidth > 1100) {
    full.addEventListener('click', function (e) { e.preventDefault(); document.fullscreenElement ? document.exitFullscreen() : main.requestFullscreen(); });
    document.addEventListener('fullscreenchange', function () { full.textContent = document.fullscreenElement ? SBG_L('Закрыть') : SBG_L('Во весь экран'); });
  } else full.textContent = SBG_L('Увеличить');
  var m = /^#s(\d+)$/.exec(location.hash);
  go(m ? m[1] - 1 : 0, true); if (!m) history.replaceState(null, '', location.pathname + location.search);
})();
