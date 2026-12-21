/* Campamentos de verano en el extranjero (rediseño del 18-12-2026): pestañas de «Seis formas de vivir el verano»
   (con «anterior / siguiente» en escritorio y puntos en móvil) y de «Un día cualquiera», y «Me interesa este programa»,
   que marca ese tipo de programa en el cuestionario (js/recorridos.js, mount.ilPreset).
   Sin JS, todo el contenido queda visible uno debajo de otro.
   Desde el 18-12-2026 también pinta los destinos de «Estudiar en el extranjero» (#ext-destinos), con las mismas fichas;
   allí «Me interesa este destino» marca el país en el cuestionario (window.ilExtQuiz.choose, en js/extranjero.js). */
['view-service-verano-extranjero', 'view-service-extranjero'].forEach(function(id){
  'use strict';
  var root = document.getElementById(id);
  if (!root || !root.querySelector('.vx2-mod-index')) return;
  var EN = /^en/i.test(document.documentElement.lang || '');
  function t(es, en){ return EN ? en : es; }
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ARROW = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';

  function tabs(wrap, tabSel, panelSel){
    if (!wrap) return null;
    var list = Array.prototype.slice.call(wrap.querySelectorAll(tabSel));
    var host = wrap.closest('section') || wrap;
    function panelOf(b){ return document.getElementById(b.getAttribute('aria-controls')); }
    function select(b, focus){
      list.forEach(function(x){
        var on = x === b, p = panelOf(x);
        x.setAttribute('aria-selected', on ? 'true' : 'false');
        x.tabIndex = on ? 0 : -1;
        if (p) p.classList.toggle('is-on', on);
      });
      if (focus) b.focus();
    }
    list.forEach(function(b, i){
      b.addEventListener('click', function(){ select(b, false); });
      b.addEventListener('keydown', function(e){
        var n = null, k = e.key;
        if (k === 'ArrowRight' || k === 'ArrowDown') n = (i + 1) % list.length;
        else if (k === 'ArrowLeft' || k === 'ArrowUp') n = (i - 1 + list.length) % list.length;
        else if (k === 'Home') n = 0;
        else if (k === 'End') n = list.length - 1;
        if (n === null) return;
        e.preventDefault(); select(list[n], true);
      });
    });
    var first = host.querySelector(panelSel);
    if (first && first.parentElement) first.parentElement.setAttribute('data-ready', '');
    return { list: list, select: select, panelOf: panelOf };
  }

  var mods = tabs(root.querySelector('.vx2-mod-index'), '.vx2-mod-tab', '.vx2-mod');
  tabs(root.querySelector('.vx2-day-tabs'), '.vx2-day-tab', '.vx2-day');
  var mw = root.querySelector('.vx2-mods-wrap'); if (mw) mw.setAttribute('data-ready', '');

  /* «Anterior / Siguiente» al pie de cada tipo (escritorio y tableta) */
  if (mods && mw) {
    var L = mods.list, N = L.length;
    var name = function(i){ var s = L[i].querySelector('strong'); return s ? s.textContent : ''; };
    L.forEach(function(b, i){
      var p = mods.panelOf(b); if (!p) return;
      var nav = document.createElement('div');
      nav.className = 'vx2-mod-nav';
      nav.innerHTML =
        (i > 0 ? '<button type="button" data-vx-move="-1">' + ARROW + t('Anterior', 'Previous') + ' <span>· ' + name(i - 1) + '</span></button>' : '<span></span>') +
        '<span class="vx2-mod-nav-n">' + (i + 1) + ' / ' + N + '</span>' +
        '<button type="button" data-vx-move="1">' + (i < N - 1 ? t('Siguiente', 'Next') + ' <span>· ' + name(i + 1) + '</span>' : t('Volver al primero', 'Back to the first') + ' <span>· ' + name(0) + '</span>') + ARROW + '</button>';
      p.appendChild(nav);
      nav.addEventListener('click', function(e){
        var m = e.target.closest('[data-vx-move]'); if (!m) return;
        var j = (i + (+m.getAttribute('data-vx-move')) + N) % N;
        mods.select(L[j], false);
        var top = mw.getBoundingClientRect().top;
        if (top < 0) window.scrollTo({ top: window.pageYOffset + top - 110, behavior: reduce ? 'auto' : 'smooth' });
        L[j].focus({ preventScroll: true });
      });
    });

    /* puntos bajo las tarjetas que se deslizan (móvil) */
    var track = mw.querySelector('.vx2-mod-panels');
    if (track) {
      var cards = Array.prototype.slice.call(track.querySelectorAll('.vx2-mod'));
      var dots = document.createElement('div');
      dots.className = 'vx2-dots';
      dots.innerHTML = cards.map(function(c, i){ return '<button type="button" aria-label="' + t('Ver ', 'See ') + name(i) + '"' + (i ? '' : ' aria-current="true"') + '></button>'; }).join('');
      track.parentNode.insertBefore(dots, track.nextSibling);
      var db = Array.prototype.slice.call(dots.children);
      dots.addEventListener('click', function(e){
        var i = db.indexOf(e.target.closest('button')); if (i < 0) return;
        track.scrollTo({ left: cards[i].offsetLeft - cards[0].offsetLeft, behavior: reduce ? 'auto' : 'smooth' });
      });
      var raf = 0;
      track.addEventListener('scroll', function(){
        if (raf) return;
        raf = requestAnimationFrame(function(){
          raf = 0;
          var x = track.scrollLeft, best = 0, d = Infinity;
          cards.forEach(function(c, i){ var dd = Math.abs(c.offsetLeft - cards[0].offsetLeft - x); if (dd < d) { d = dd; best = i; } });
          db.forEach(function(b, i){ if (i === best) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
        });
      }, { passive: true });
    }
  }

  /* «Me interesa este programa»: deja marcado ese tipo de programa en el cuestionario (sin saltar pasos) */
  root.addEventListener('click', function(e){
    var a = e.target.closest('[data-vx-prog]'); if (!a) return;
    var q = root.querySelector('[data-rx="verano"]');
    if (q && typeof q.ilPreset === 'function') q.ilPreset('programa', a.getAttribute('data-vx-prog'));
  });
  /* «Me interesa este destino» (Estudiar en el extranjero): deja ese país marcado en el cuestionario */
  root.addEventListener('click', function(e){
    var a = e.target.closest('[data-xd-dest]'); if (!a) return;
    if (window.ilExtQuiz && typeof window.ilExtQuiz.choose === 'function') window.ilExtQuiz.choose(a.getAttribute('data-xd-dest'));
  });
});
