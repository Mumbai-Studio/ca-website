/* Resources and Collaborative Methods: header, menu, and the page's own movement. No other page of the site loads this file. */
(function () {
'use strict';
var d = document, hdr = d.getElementById('hdr'), menu = d.getElementById('menu'), mob = window.matchMedia('(max-width:860px)');
if (!hdr || !menu) return;

/* header: the colors follow the section under it; it slides away on the way down and comes back on the way up, as on the rest of the site */
function tone(l, r) {
  hdr.style.setProperty('--hl', l === 'white' ? '#fff' : 'var(--ink)'); hdr.style.setProperty('--hr', r === 'white' ? '#fff' : 'var(--ink)');
  hdr.setAttribute('data-l', l); hdr.setAttribute('data-r', r);
}
var lastY = 0, ticking = false;
function onScroll() {
  ticking = false;
  var y = window.pageYOffset, ss = d.querySelectorAll('[data-tone]'), i, b, t;
  for (i = 0; i < ss.length; i++) {
    b = ss[i].getBoundingClientRect();
    if (b.top <= 42 && b.bottom > 42) { t = ((mob.matches && ss[i].getAttribute('data-tonem')) || ss[i].getAttribute('data-tone')).split(','); tone(t[0], t[1]); break; }
  }
  hdr.classList.toggle('solid', y > 10);
  if (!menu.hidden) return;
  hdr.classList.toggle('hide', y > 240 && y > lastY + 4);
  if (y < lastY - 4 || y < 240) hdr.classList.remove('hide');
  lastY = y;
}
function queue() { if (!ticking) { ticking = true; window.requestAnimationFrame(onScroll); } }
window.addEventListener('scroll', queue, { passive: true });
window.addEventListener('resize', queue);
onScroll();

/* menu */
var opener = d.getElementById('menu-open'), back = null;
function setMenu(on) {
  if (on) { back = d.activeElement; menu.hidden = false; window.requestAnimationFrame(function () { menu.classList.add('open'); var x = menu.querySelector('.menu-x'); if (x) x.focus(); }); }
  else if (!menu.hidden) { menu.classList.remove('open'); window.setTimeout(function () { menu.hidden = true; }, 500); if (back && back.focus) back.focus(); }
  opener.setAttribute('aria-expanded', on ? 'true' : 'false');
}
d.addEventListener('click', function (ev) {
  var t = ev.target;
  if (t.closest('#menu-open')) { setMenu(true); return; }
  if (t.closest('[data-mx]')) { setMenu(false); return; }
});
d.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') setMenu(false); });

/* cover: the rings start turning one by one, from the inner ring outwards, 2 seconds apart; the brief at the center stays still.
   After the outermost ring has started, they turn back one by one from the outer ring inwards. Looped. */
var svg = d.querySelector('.cm-anim');
if (svg) {
  var RSPEED = 5, rings = [], marks = [], rA = [], rT0 = Date.now(), rLast = rT0, k;
  for (k = 1; k <= 9; k++) { rings[k] = svg.querySelector('[data-ring="' + k + '"]'); marks[k] = rings[k] ? rings[k].querySelector('[data-rm]') : null; rA[k] = 0; }
  window.setInterval(function () {
    var now = Date.now(), dt = Math.min(0.25, (now - rLast) / 1000), t = (now - rT0) / 1000, c = t % 36, i, s, r, dir;
    rLast = now;
    if (d.hidden) return;
    for (i = 1; i <= 9; i++) {
      if (!rings[i]) continue;
      s = 2 * (i - 1); r = 36 - 2 * i;
      dir = (c >= s && c < r) ? 1 : (t < 36 && c < s ? 0 : -1);
      if (!dir) continue;
      rA[i] += dir * RSPEED * dt;
      rings[i].setAttribute('transform', 'rotate(' + rA[i].toFixed(2) + ' 300 300)');
      if (marks[i]) marks[i].setAttribute('transform', 'rotate(' + (-rA[i]).toFixed(2) + ')');
    }
  }, 40);
}

/* the four principles: arrows, a swipe, a new one every 15 seconds, looped; it waits while the pointer or a finger is on it */
var car = d.querySelector('.cm-car');
if (car) {
  var EVERY = 15000, next = Date.now() + EVERY, slides = car.querySelectorAll('.cm-sls > article'), count = car.querySelector('[data-carn]');
  var go = function (step) {
    var i = ((parseInt(car.getAttribute('data-i'), 10) || 0) + step + slides.length) % slides.length, j;
    car.setAttribute('data-i', i);
    for (j = 0; j < slides.length; j++) { slides[j].classList.toggle('on', j === i); slides[j].setAttribute('aria-hidden', j === i ? 'false' : 'true'); }
    if (count) count.textContent = '0' + (i + 1) + ' / 0' + slides.length;
  };
  car.addEventListener('click', function (ev) { var b = ev.target.closest('[data-car]'); if (!b) return; next = Date.now() + EVERY; go(parseInt(b.getAttribute('data-car'), 10)); });
  d.addEventListener('touchstart', function (ev) { car.classList.toggle('big', !!ev.target.closest('.cm-car')); }, { passive: true });
  /* swipe: a finger or pen moved sideways across the slides, or a sideways two-finger swipe on a touchpad; up and down still scroll the page */
  var sw = function (dx) { next = Date.now() + EVERY; go(dx < 0 ? 1 : -1); }, sp = null, wx = 0, wl = 0, wt = 0, sls = car.querySelector('.cm-sls');
  sls.addEventListener('pointerdown', function (ev) { sp = ev.pointerType === 'mouse' || !ev.isPrimary ? null : { x: ev.clientX, y: ev.clientY, id: ev.pointerId }; });
  sls.addEventListener('pointerup', function (ev) { if (!sp || ev.pointerId !== sp.id) return; var dx = ev.clientX - sp.x, dy = ev.clientY - sp.y; sp = null; if (Math.abs(dx) > 40 && Math.abs(dx) > 1.5 * Math.abs(dy)) sw(dx); });
  sls.addEventListener('pointercancel', function () { sp = null; });
  car.addEventListener('wheel', function (ev) {
    if (Math.abs(ev.deltaX) <= Math.abs(ev.deltaY)) return;
    ev.preventDefault(); var t = Date.now(); if (t - wl > 250) wx = 0; wl = t; if (t < wt) return;
    wx += ev.deltaX; if (Math.abs(wx) > 50) { sw(-wx); wx = 0; wt = t + 700; }
  }, { passive: false });
  window.setInterval(function () {
    if (d.hidden || car.matches(':hover') || car.classList.contains('big') || Date.now() < next) return;
    next = Date.now() + EVERY; go(1);
  }, 500);
}

/* path diagram on phones: the arrow at its top right shows there is more to the right, and goes when the diagram is scrolled to its end */
var fsc = d.querySelector('#cm-figure .cm-fig'), fcue = d.querySelector('#cm-figure .cm-cue');
if (fsc && fcue) {
  var fchk = function () { fcue.classList.toggle('on', fsc.scrollWidth - fsc.clientWidth - fsc.scrollLeft > 8); };
  fsc.addEventListener('scroll', fchk, { passive: true }); window.addEventListener('resize', fchk); window.addEventListener('load', fchk); fchk();
}

/* mapping diagram: touch or hover a path's name and the other path goes light grey */
var fig = d.querySelector('.cm-fig svg');
if (fig) {
  var pin = '';
  var hl = function (key) { fig.classList.remove('hl-pv', 'hl-cp'); if (key) fig.classList.add('hl-' + key); };
  fig.addEventListener('mouseover', function (ev) { var g = ev.target.closest('[data-hl]'); if (g) hl(g.getAttribute('data-hl')); });
  fig.addEventListener('mouseout', function (ev) { var g = ev.target.closest('[data-hl]'); if (g) hl(pin); });
  d.addEventListener('click', function (ev) { var g = ev.target.closest('.cm-fig [data-hl]'); pin = g ? (pin === g.getAttribute('data-hl') ? '' : g.getAttribute('data-hl')) : ''; hl(pin); });
  fig.addEventListener('keydown', function (ev) { var g = ev.target.closest('[data-hl]'); if (g && (ev.key === 'Enter' || ev.key === ' ')) { ev.preventDefault(); pin = pin === g.getAttribute('data-hl') ? '' : g.getAttribute('data-hl'); hl(pin); } });
}

var yr = d.getElementById('yr'); if (yr) yr.textContent = String(new Date().getFullYear());
/* pathways: each has three pictures; one is drawn on each visit, never the one shown last time (the home page rule) */
var SETS = /*SETS*/{}/*END*/;
Array.prototype.forEach.call(d.querySelectorAll('img[data-pw]'), function (img) {
  var key = img.getAttribute('data-pw'), set = SETS[key], last = -1, i, cap;
  if (!set || set.length < 2) return;
  try { last = parseInt(window.localStorage.getItem('ca-cm-' + key), 10); } catch (e) {}
  do { i = Math.floor(Math.random() * set.length); } while (i === last);
  try { window.localStorage.setItem('ca-cm-' + key, String(i)); } catch (e) {}
  if (img.getAttribute('src') !== set[i][0]) {
    var so = img.parentNode.querySelector('source'); if (so && set[i][2]) so.setAttribute('srcset', set[i][2]);   /* phones: the upright crop approved for the website */
    img.setAttribute('src', set[i][0]); img.setAttribute('alt', set[i][1]); cap = img.closest('figure'); cap = cap && cap.querySelector('figcaption'); if (cap) cap.textContent = set[i][1];
  }
});
})();
