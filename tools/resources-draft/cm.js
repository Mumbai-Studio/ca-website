/* Collaborative Methods: public page of the Resources section */
(function () {
'use strict';
var K = '#A7182C', M = '#F2B705', G = '#2B2B30', E = '#E35B1E', I = '#16161A', C6 = '#66666C';
var setTone = null;

/* cover: the brief at the center, widened ring by ring */
function cover(anim) {
  var s = '<svg viewBox="0 0 600 600"' + (anim ? ' class="cm-anim"' : '') + ' role="img" aria-label="The brief at the center, widened ring by ring by each mapping tool, until the design reaches beyond the brief">', i, t, a, r, d;
  function R(i, a) { return (52 + i * 24) * (1 + 0.0062 * i * Math.sin(2 * a + i * 0.9) + 0.0046 * i * Math.sin(3 * a + i * 1.7) + 0.003 * i * Math.sin(5 * a + i * 0.5)); }
  for (t = 0; t < 360; t += 6) { a = t * Math.PI / 180; s += '<path d="M' + (300 + 20 * Math.cos(a)).toFixed(1) + ' ' + (300 + 20 * Math.sin(a)).toFixed(1) + 'L' + (300 + 292 * Math.cos(a)).toFixed(1) + ' ' + (300 + 292 * Math.sin(a)).toFixed(1) + '" stroke="#fff" stroke-width=".5" opacity="' + (t % 30 ? 0.14 : 0.32) + '"/>'; }
  for (i = 9; i >= 1; i--) {
    d = '';
    for (t = 0; t < 360; t += 4) { a = t * Math.PI / 180; r = R(i, a); d += (t ? 'L' : 'M') + (300 + r * Math.cos(a)).toFixed(1) + ' ' + (300 + r * Math.sin(a)).toFixed(1); }
    a = (-128 + i * 9) * Math.PI / 180; r = R(i, a);
    s += '<g data-ring="' + i + '"><path d="' + d + 'Z" fill="' + (i === 9 ? 'rgba(255,255,255,.06)' : 'none') + '" stroke="#fff" stroke-width="' + (i === 9 ? 3.5 : 1.3) + '"' + (i % 2 || i === 9 ? '' : ' stroke-dasharray="1 4"') + '/>' +
      '<g transform="translate(' + (300 + r * Math.cos(a)).toFixed(1) + ' ' + (300 + r * Math.sin(a)).toFixed(1) + ')"><g data-rm><rect x="-8" y="-8" width="16" height="16" fill="#fff"/><text y="3.6" text-anchor="middle" font-size="10" font-weight="700" fill="' + K + '">' + i + '</text></g></g></g>';
  }
  s += '<circle cx="300" cy="300" r="40" fill="' + M + '"/><text x="300" y="296" text-anchor="middle" font-size="10" font-weight="700" letter-spacing="1" fill="' + I + '">THE</text><text x="300" y="310" text-anchor="middle" font-size="10" font-weight="700" letter-spacing="1" fill="' + I + '">BRIEF</text>';
  return s + '</svg>';
}

/* option A: the line */
function figA() {
  var s = '<svg viewBox="0 0 1880 860" role="img" aria-label="One engagement path from enquiry to delivery. For the mapping stage it divides into a private commissions path and a corporate and public path, which share two interchanges and meet again at the evidence-based brief.">';
  function st(x, y, t, dn, big) {
    return '<circle cx="' + x + '" cy="' + y + '" r="' + (big ? 13 : 9) + '" fill="#fff" stroke="' + I + '" stroke-width="' + (big ? 5 : 4) + '"/>' +
      (t ? '<text class="d" font-size="21" fill="' + I + '" transform="translate(' + (x + (dn ? 0 : 6)) + ' ' + (y + (dn ? 36 : -22)) + ') rotate(' + (dn ? 40 : -40) + ')">' + t + '</text>' : '');
  }
  s += '<g fill="none" stroke-width="16" stroke-linejoin="round" stroke-linecap="round"><path class="ln-pv" d="M380 410L520 270H1180L1320 410" stroke="' + M + '"/><path class="ln-cp" d="M380 410L520 550H1180L1320 410" stroke="' + G + '"/><path d="M60 410H380M1320 410H1736" stroke="' + K + '"/><circle cx="1770" cy="410" r="34" stroke="' + K + '"/></g>';
  s += '<path d="M600 270V550M1130 270V550" stroke="' + I + '" stroke-width="6"/>';
  s += '<g class="ln-pv"><path d="M700 298H940M700 292v6M940 292v6" stroke="' + I + '" stroke-width="1.5"/><text x="820" y="318" text-anchor="middle" font-size="12" letter-spacing="1" fill="' + I + '">WORKSHOPS</text></g>';
  s += '<g class="ln-cp"><path d="M690 522H960M690 528v-6M960 528v-6" stroke="' + I + '" stroke-width="1.5"/><text x="825" y="512" text-anchor="middle" font-size="12" letter-spacing="1" fill="' + I + '">ORGANIZATIONAL + BEHAVIORAL MAPPING</text></g>';
  s += '<text class="d" x="622" y="388" font-size="23" fill="' + I + '">Context mapping</text><text class="b" x="622" y="410" font-size="14.5" fill="' + C6 + '">Site · Climate · Culture · Ecology · Economics</text>';
  s += '<text class="d" x="1108" y="442" text-anchor="end" font-size="23" fill="' + I + '">Focused audits</text><text class="b" x="1108" y="464" text-anchor="end" font-size="14.5" fill="' + C6 + '">Space · Materials · Conflicts</text>';
  s += '<g class="lg ln-pv" data-hl="pv" tabindex="0" role="button" aria-label="Show the private commissions path only"><rect x="48" y="122" width="420" height="72" fill="transparent"/><rect x="60" y="136" width="26" height="26" fill="' + M + '"/><text class="d" x="98" y="158" font-size="26" fill="' + I + '">Private commissions path</text><text class="b" x="98" y="180" font-size="14.5" fill="' + C6 + '">Homes and families</text></g>';
  s += '<g class="lg ln-cp" data-hl="cp" tabindex="0" role="button" aria-label="Show the corporate and public path only"><rect x="48" y="612" width="470" height="72" fill="transparent"/><rect x="60" y="626" width="26" height="26" fill="' + G + '"/><text class="d" x="98" y="648" font-size="26" fill="' + I + '">Corporate and public path</text><text class="b" x="98" y="670" font-size="14.5" fill="' + C6 + '">Organizations, institutions and communities</text></g>';
  s += st(90, 410, 'Enquiry') + st(250, 410, 'First conversation') + st(1320, 410, 'Evidence-based brief', 0, 1) + st(1440, 410, 'Design beyond the brief') + st(1560, 410, 'Co-authored design') + st(1680, 410, 'Delivery');
  s += '<g class="ln-pv">' + st(700, 270, 'Spatial recall mapping') + st(820, 270, 'Spatial affinity') + st(940, 270, 'Material affinity') + st(1040, 270, 'Behavioral mapping') + '</g>';
  s += '<g class="ln-cp">' + st(690, 550, 'People', 1) + st(780, 550, 'Process', 1) + st(870, 550, 'Culture', 1) + st(960, 550, 'Hidden patterns', 1) + st(1050, 550, 'Participatory workshops', 1) + '</g>';
  s += st(600, 270, '', 0, 1) + st(600, 550, '', 0, 1) + st(1130, 270, '', 0, 1) + st(1130, 550, '', 0, 1);
  s += '<text class="d" x="1770" y="476" text-anchor="middle" font-size="18" fill="' + I + '">Design Life Cycle</text>';
  s += '<text x="60" y="798" font-size="11" letter-spacing="1" fill="' + C6 + '">THE FOUR PRINCIPLES ALONG THE PATH</text>';
  [[60, 1250, E, 'RESPONSIVE', '#fff'], [1250, 1500, G, 'COLLABORATIVE', '#fff'], [1500, 1640, K, 'INNOVATIVE', '#fff'], [1640, 1840, M, 'PERFORMATIVE', I]].forEach(function (z) {
    s += '<rect x="' + z[0] + '" y="808" width="' + (z[1] - z[0] - 3) + '" height="34" fill="' + z[2] + '"/><text x="' + (z[0] + 12) + '" y="830" font-size="12" letter-spacing="1" font-weight="500" fill="' + z[4] + '">' + z[3] + '</text>';
  });
  return s + '</svg>';
}

function fig() { return '<div class="cm-fig" style="--mw:1100px" tabindex="0">' + figA() + '</div>'; }

function ethos(n, c, key, name, credit, text) { return '<article' + (n === '01' ? ' class="on"' : ' aria-hidden="true"') + ' style="--c:' + c + '"><figure class="cm-ti"><img src="img/cm/' + key + '.webp" alt="' + credit + '"><figcaption class="mono">' + credit + '</figcaption></figure><h3 class="dsp"><span class="num">' + n + '</span>' + name + '</h3><p>' + text + '</p></article>'; }
/* pathway tiles: each has three pictures; one is drawn on each visit, never the one shown last time (the home page rule) */
var PV = [['pv-cantilevers', 'House of Cantilevers'], ['pv-parallel', 'Parallel House'], ['pv-bay', 'Apartment by the Bay']];
var CP = [['cp-bgrt', 'Reflected Topography, BGRT Bengaluru'], ['cp-millerknoll', 'MillerKnoll Experience Center'], ['cp-stacked', 'Stacked Tectonics']];
function draw(key, n) {
  var last = -1, i;
  try { last = parseInt(window.localStorage.getItem('ca-cm-' + key), 10); } catch (e) {}
  do { i = Math.floor(Math.random() * n); } while (n > 1 && i === last);
  try { window.localStorage.setItem('ca-cm-' + key, String(i)); } catch (e) {}
  return i;
}
function pathway(c, key, set, name, line, text) {
  var p = set[typeof window === 'undefined' ? 0 : draw(key, set.length)];
  return '<article style="--c:' + c + '"><figure class="cm-ti"><img src="img/cm/' + p[0] + '.webp" alt="' + p[1] + '"><figcaption class="mono">' + p[1] + '</figcaption></figure><h3 class="dsp">' + name + '</h3><p><b>' + line + '</b></p><p>' + text + '</p></article>';
}
/* The public page: red cover, introduction, Collaborative Ethos, Mapping and the closing page. */
function page(tone) {
  setTone = tone; tone('ink', 'ink'); setTimeout(onScroll, 0);
  var S = [], T = [];
  function sec(cls, toneAttr, eyebrow, toc, body) { var n = S.length + 1, k = (n < 10 ? '0' : '') + n; T.push(toc); S.push('<section class="cm-s' + (cls ? ' ' + cls : '') + '" id="cm-' + n + '" data-tone="' + toneAttr + '"><span class="mono cm-n">' + k + ' · ' + eyebrow + '</span>' + body + '</section>'); }

  sec('cm-e', 'ink,ink', 'Total Design', 'Collaborative Ethos', '<h2 class="dsp cm-h">Collaborative Ethos</h2><div class="cm-eth"><div class="cm-el"><p class="cm-p">Four connected principles shape how we investigate, collaborate and deliver distinctive architectural outcomes. They guide our relationships with clients and collaborators and inform every stage of the design process.</p>' +
    '<p class="cm-cap">Our work is informed<br>by a global outlook and<br>a collaborative design culture.</p>' +
    '<p class="cm-p cm-af">These principles are not separate stages or fixed criteria. They operate together throughout the life of a project, from the first conversations and mapping exercises to design development, realization and ongoing evaluation.</p></div>' +
    /* the four principles: one at a time, arrows, a new one every 15 seconds, looped; the box grows while the pointer or a finger is on it */
    '<div class="cm-er"><h3 class="dsp cm-4p">4 Principles</h3><div class="cm-car" data-i="0" role="group" aria-roledescription="carousel" aria-label="The four principles"><div class="cm-sls">' +
    ethos('01', K, 'innovative', 'Innovative', 'The Souk, Dubai Design Week', 'We look beyond established conventions to identify possibilities that may not be immediately apparent in the brief. Research, experimentation and critical inquiry are central to this approach. We combine the studio’s own design research with global expertise, emerging ideas, material intelligence and knowledge from other disciplines to develop original architectural propositions. Innovation is not novelty for its own sake; it is the pursuit of ideas that are relevant, purposeful and capable of creating lasting value.') +
    ethos('02', E, 'responsive', 'Responsive', 'Urnes Stave Heritage Center', 'We listen, observe and interpret before we propose. Each commission is shaped by the aspirations of the client, the character of its place, its cultural and environmental context, and its practical and commercial realities. We bring international experience to this process without imposing generic solutions, adapting our knowledge to local conditions, project priorities and changing needs. Our response is specific to the people and circumstances it is intended to serve. Our mapping tools are how we capture these particulars and personalize each design.') +
    ethos('03', M, 'performative', 'Performative', 'BGRT Mumbai', 'We believe architecture must work as well as it inspires. Design decisions are considered through the quality of human experience, spatial and operational performance, environmental response, material behavior, durability and long-term value. We engage relevant technical specialists and consultants early, testing ideas against measurable requirements as well as experiential ambitions. Form, function, material and performance are developed as connected considerations. We achieve this by collaborating with some of the world’s leading building scientists and material specialists.') +
    ethos('04', G, 'collaborative', 'Collaborative', 'Cascadia, with J. MAYER H. und Partner', 'We see architecture as a shared endeavor and the design process as an exchange of knowledge. Clients, consultants, specialists, makers, craftspeople and our wider network of international collaborators contribute perspectives that strengthen the work. We build teams around the needs of each commission, connecting local understanding with global expertise and bringing different disciplines into dialogue. Through open communication, shared inquiry and collective decision-making, projects become more than the execution of a brief: they become co-authored outcomes.') +
    '</div><div class="cm-cc"><button type="button" data-car="-1" aria-label="Previous principle">←</button><span class="mono" data-carn>01 / 04</span><button type="button" data-car="1" aria-label="Next principle">→</button></div></div></div></div>');

  sec('', 'ink,ink', 'Mapping beyond the brief', 'Mapping beyond the brief', '<h2 class="dsp cm-h">Mapping takes the<br>project beyond<br>the brief</h2><div class="cm-mp"><p class="cm-q">The most meaningful design opportunities often lie beyond the parameters of the initial brief.</p>' +
    '<p class="cm-p l">Rather than immediately translating a brief into spaces, forms or aesthetic directions, we map the conditions that influence the project and identify opportunities that may not have been explicitly articulated. This process helps distinguish stated requirements from underlying needs, reveals relationships and tensions, and gives the team a more complete basis for design decisions.</p>' +
    '</div>' +
    '<figure id="cm-figure">' + fig() + '<span class="cm-cue" aria-hidden="true"><i>→</i></span></figure>' +
    '<div class="cm-mp cm-mp2"><p class="cm-p r">Behavioral mapping, organizational analysis, workshops and focused audits turn these patterns of use into an evidence-based brief. The scope and depth of the mapping are calibrated to the scale, type, stakeholders, location, ambitions and constraints of each commission. The methods may overlap, run in parallel or be revisited as the project develops.</p></div>' +
    '<div class="cm-pwb"><span class="mono cm-n cm-pl">Two principal engagement pathways</span><div class="cm-pw">' +
    pathway(M, 'pv', PV, 'Private commissions', 'Understanding the individual. Designing around the life.', 'A personal and often nuanced inquiry into the client’s aspirations, family, lifestyle, rituals, preferences, collections, privacy, comfort and future needs. We interpret both articulated expectations and needs that may emerge through conversation and observation.') +
    pathway(G, 'cp', CP, 'Corporate / public commissions', 'Understanding the ecosystem. Designing for collective experience.', 'A broader investigation of stakeholders, users, governance, institutional objectives, operations, communities, urban context, commercial considerations, infrastructure and the cultural and environmental setting.') +
    '</div></div>');

  /* the button goes to the Mumbai studio's contact page on the site; no email addresses on this page */
  sec('cm-l', 'white,white', 'Designed to perform', 'Design beyond the brief', '<h2 class="dsp cm-h">Design beyond <br class="cm-mb">the brief</h2><div class="cm-2" style="align-items:start"><div class="cm-p"><p>By combining client insight, the studio’s research-led approach, global expertise and specialist collaboration, we work to create architecture with its own identity, intelligence and enduring value.</p><p>We design for a long Design Life Cycle, so that our buildings remain useful, efficient and valued as technology and society change. Our association with our collaborators follows the same logic.</p></div>' +
    '<div class="cm-p"><p class="cm-q" style="margin-top:0">Every project holds possibilities that are not always immediately visible. Our role is to discover them, along with our clients and collaborators.</p></div></div>' +
    '<div class="cm-end"><a class="sbtn" href="#home" data-off>Contact the studio</a><a class="back" href="#resources">← Resources</a></div>');

  return '<div class="cm">' +
  '<section class="cm-cov" data-tone="white,white"><div class="ct"><p class="mono">Resources · Public</p><h1 class="dsp ttl"><span class="ln"><span>Collaborative</span></span><span class="ln"><span>Methods</span></span></h1><p class="cm-tag">Architecture,<br>Collaborated and<br>Co-Authored</p></div><div class="cd">' + cover(1) + '</div></section>' +
  '<section class="cm-cv" data-tone="ink,white" data-tonem="ink,ink"><div class="ca">' +
    '<div class="intro"><p>A research-led approach to understanding people, place and purpose; expanding the brief through inquiry; and bringing clients, global expertise and specialist knowledge together to create distinctive, enduring architecture.</p><p><b>Collaborative Methods</b> introduces the principles and investigative tools through which we build meaningful relationships, establish shared ambitions and deliver projects with a distinct identity and enduring value.</p></div><a class="back" href="#resources">← Resources</a></div>' +
    '<div class="cb">' + cover() + '<p class="mono cm-key"><span><b>1</b>People</span><span><b>2</b>Process</span><span><b>3</b>Culture</span><span><b>4</b>Hidden patterns</span><span><b>5</b>Spatial affinity</span><span><b>6</b>Material affinity</span><span><b>7</b>Spatial recall mapping</span><span><b>8</b>Space, materials, conflicts</span><span><b>9</b>Design beyond the brief</span></p>' +
    '<ol class="cm-toc">' + T.map(function (x, i) { return '<li><button type="button" data-mj="cm-' + (i + 1) + '"><i>0' + (i + 1) + '</i>' + x + '</button></li>'; }).join('') + '</ol></div></section>' +
  S.join('') + '</div>';
}

function onScroll() {
  if (!setTone) return;
  var ss = document.querySelectorAll('.cm [data-tone]'), m = window.matchMedia('(max-width:860px)').matches, i, b, t;
  for (i = 0; i < ss.length; i++) { b = ss[i].getBoundingClientRect(); if (b.top <= 42 && b.bottom > 42) { t = ((m && ss[i].getAttribute('data-tonem')) || ss[i].getAttribute('data-tone')).split(','); setTone(t[0], t[1]); return; } }
}
if (typeof window !== 'undefined') {
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  document.addEventListener('click', function (ev) {
    var a, e;
    a = ev.target.closest('[data-mj]');
    if (a) { e = document.getElementById(a.getAttribute('data-mj')); if (e) e.scrollIntoView({ behavior: 'smooth' }); }
  });
  /* the four principles: arrows, and a new one every 15 seconds, looped; it waits while the pointer is on it or an arrow was just pressed */
  var carGo = function (c, d) {
    var sl = c.querySelectorAll('.cm-sls > article'), i = ((parseInt(c.getAttribute('data-i'), 10) || 0) + d + sl.length) % sl.length, j, n = c.querySelector('[data-carn]');
    c.setAttribute('data-i', i);
    for (j = 0; j < sl.length; j++) { sl[j].classList.toggle('on', j === i); sl[j].setAttribute('aria-hidden', j === i ? 'false' : 'true'); }
    if (n) n.textContent = '0' + (i + 1) + ' / 0' + sl.length;
  };
  var EVERY = 15000, next = Date.now() + EVERY, still = false;
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-car]'); if (!b) return;
    next = Date.now() + EVERY; carGo(b.closest('.cm-car'), parseInt(b.getAttribute('data-car'), 10));
  });
  setInterval(function () {
    var c = document.querySelector('.cm-car');
    if (!c) { next = Date.now() + EVERY; return; }
    if (still || window.CM.still || document.hidden || c.matches(':hover') || c.classList.contains('big') || Date.now() < next) return;
    next = Date.now() + EVERY; carGo(c, 1);
  }, 500);
  /* cover: the rings start turning one by one, from the inner ring outwards, 2 seconds apart; the brief at the center stays still.
     After the outermost ring has started, they turn back one by one from the outer ring inwards. Looped. */
  var RSPEED = 5, rEl = null, rT0 = 0, rLast = 0, rA = [];
  var ringTick = function () {
    var now = Date.now(), svg = document.querySelector('.cm-anim'), i, t, c, s, r, dir, g, m, dt;
    if (!svg || window.CM.still) { rLast = now; if (!svg) rEl = null; return; }
    if (svg !== rEl) { rEl = svg; rT0 = now; rLast = now; rA = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; }
    dt = Math.min(0.25, (now - rLast) / 1000); rLast = now; t = (now - rT0) / 1000; c = t % 36;
    for (i = 1; i <= 9; i++) {
      s = 2 * (i - 1); r = 36 - 2 * i;
      dir = (c >= s && c < r) ? 1 : (t < 36 && c < s ? 0 : -1);
      rA[i] += dir * RSPEED * dt;
      g = svg.querySelector('[data-ring="' + i + '"]'); if (!g) continue;
      g.setAttribute('transform', 'rotate(' + rA[i].toFixed(2) + ' 300 300)');
      m = g.querySelector('[data-rm]'); if (m) m.setAttribute('transform', 'rotate(' + (-rA[i]).toFixed(2) + ')');
    }
  };
  setInterval(ringTick, 40);

  /* mapping diagram: touch or hover a path's name and the other path goes light grey */
  var pin = '';
  var hl = function (svg, k) { svg.classList.remove('hl-pv', 'hl-cp'); if (k) svg.classList.add('hl-' + k); };
  document.addEventListener('mouseover', function (ev) { var g = ev.target.closest && ev.target.closest('.cm-fig [data-hl]'); if (g) hl(g.closest('svg'), g.getAttribute('data-hl')); });
  document.addEventListener('mouseout', function (ev) { var g = ev.target.closest && ev.target.closest('.cm-fig [data-hl]'); if (g) hl(g.closest('svg'), pin); });
  document.addEventListener('click', function (ev) {
    var svg = document.querySelector('.cm-fig svg'), g = ev.target.closest('.cm-fig [data-hl]'); if (!svg) return;
    pin = g ? (pin === g.getAttribute('data-hl') ? '' : g.getAttribute('data-hl')) : ''; hl(svg, pin);
  });
  document.addEventListener('keydown', function (ev) { var g = ev.target.closest && ev.target.closest('.cm-fig [data-hl]'); if (g && (ev.key === 'Enter' || ev.key === ' ')) { ev.preventDefault(); g.dispatchEvent(new MouseEvent('click', { bubbles: true })); } });

  /* the principles box grows under a finger as it does under the pointer */
  document.addEventListener('touchstart', function (ev) { var c = document.querySelector('.cm-car'); if (c) c.classList.toggle('big', !!ev.target.closest('.cm-car')); }, { passive: true });
  window.CM = { page: page };
}
if (typeof module !== 'undefined') module.exports = { figA: figA, cover: cover, page: page };
})();
