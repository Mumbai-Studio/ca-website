/* Resources, the restricted areas: sign-in, document lists and viewers, and the studio's screens. The server (api/resources.php)
   decides everything: this script only shows what the server allows. */
(function () {
'use strict';
var $ = function (s, r) { return (r || document).querySelector(s); };
var app = $('#app'), hdr = $('#hdr'), API = '/api/resources.php', COORD = 'enquiry@collaborativearchitecture.com';
var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
if (!app || !window.fetch) return;

var S = {}, PAGES = {}, SKIP = {}, LINKS = {}, ready = false, expired = '', IC = null, SD = {}, WANT = '';
try { WANT = sessionStorage.getItem('ca-res-want') || ''; } catch (e) {}
function inside(g) { return !!(S[g] && S[g].until > Date.now()); }
function until(t) { var d = new Date(t); return d.toLocaleString('en-GB', { hour: '2-digit', minute: '2-digit', day: 'numeric', month: 'long', year: 'numeric' }); }
function api(a, data) {
  var o = { credentials: 'same-origin', cache: 'no-store' };
  if (data) { o.method = 'POST'; o.headers = { 'Content-Type': 'application/x-www-form-urlencoded' }; o.body = Object.keys(data).map(function (k) { return encodeURIComponent(k) + '=' + encodeURIComponent(data[k]); }).join('&'); }
  return fetch(API + '?a=' + a, o).then(function (r) { return r.json().then(function (j) { j.status = r.status; return j; }, function () { return { ok: false, status: r.status, error: 'The server did not answer as expected.' }; }); },
    function () { return { ok: false, status: 0, error: 'No connection. Please try again.' }; });
}
function refresh() {
  return api('state').then(function (j) {
    if (!j.ok) return;
    var was = Object.keys(S).filter(inside), now = j.areas || {};
    was.forEach(function (g) { if (!now[g] && g !== 'studio') expired = g; });
    S = now; SD = {}; Object.keys(j.docs || {}).forEach(function (k) { PAGES[k] = j.docs[k].pages; if (j.docs[k].skip) SKIP[k] = j.docs[k].skip; if (j.docs[k].links) LINKS[k] = j.docs[k].links; if (j.docs[k].areas.indexOf('studio') > -1) SD[k] = j.docs[k];
      Object.keys(INNER_OF).forEach(function (ig) {   /* a restricted section's documents: known only once the section is open */
        if (j.docs[k].areas.indexOf(ig) < 0) return;
        var r = G[ig].route + '-restricted-' + k; DOCS[r] = { g: ig, id: k, t: j.docs[k].title, sub: j.docs[k].code };
        ROUTES[r] = function () { return doc(r); }; if (!ROUTES['doc-' + k]) ROUTES['doc-' + k] = function () { return gateway('doc-' + k); };
      });
    }); ready = true;
  });
}

/* ---- content ---- */
var SUBT = 'Responsible Practice | Meaningful Collaboration';
var EF = 'Ethical Framework for Project Engagement & Collaboration';
var G = {
  client: { name: 'Client Resources', route: 'client', gate: 'crimson',
    items: [{ t: 'Capability Statement', view: 'client-capability', dl: 'capability' }, { t: 'Project Enquiry Form', view: 'client-enquiry', dl: 'enquiry' }, { t: EF, view: 'client-ethics', dl: 'ethics' }] },
  aor: { name: 'Architect on Record / Resident Architect', short: 'Architect on Record', route: 'architect-on-record', parent: 'consultant',
    items: [{ t: 'Architects on Record Engagement Framework', view: 'architect-on-record-framework', dl: 'aor' }, { t: EF, view: 'architect-on-record-ethics', dl: 'ethics' }] },
  cons: { name: 'Consultants / Collaborators', short: 'Consultants', route: 'consultants', parent: 'consultant',
    items: [{ t: 'Consultants’ Engagement Framework', view: 'consultants-framework', dl: 'consultants' }, { t: EF, view: 'consultants-ethics', dl: 'ethics' }] },
  studio: { name: 'Studio Resources', route: 'studio', gate: 'crimson',
    items: [{ t: 'Issue access code', view: 'studio-issue' }] }
};
var DOCS = {
  'client-capability': { g: 'client', id: 'capability', t: 'Capability Statement', sub: 'Selected Work 2004–2026', cap: 1 },
  'client-enquiry': { g: 'client', id: 'enquiry', t: 'Project Enquiry Form', sub: 'CA – CR – VOL I' },
  'client-ethics': { g: 'client', id: 'ethics', t: EF, sub: 'CA – ETHICS' },
  'architect-on-record-framework': { g: 'aor', id: 'aor', t: 'Architects on Record Engagement Framework', sub: 'CA – COLLAB – VOL I' },
  'architect-on-record-ethics': { g: 'aor', id: 'ethics', t: EF, sub: 'CA – ETHICS' },
  'consultants-framework': { g: 'cons', id: 'consultants', t: 'Consultants’ Engagement Framework', sub: 'CA – COLLAB – VOL II' },
  'consultants-ethics': { g: 'cons', id: 'ethics', t: EF, sub: 'CA – ETHICS' }
};
/* Project Resources (16 December 2026): four areas, each opened only by an access code issued for that area; a Client or
   Consultant Resources code does not open them, and a code for one of them does not open another */
var PR = 'Project Resources', PARENT = { consultant: 'Consultant Resources', project: PR };
var PDOC = {
  rev: { id: 'dd-revision', t: 'Design Revision & Specification Register', sub: 'CA – DD – VOL I' },
  sa: { id: 'dd-samples-a', t: 'ID Sample, Prototype, Mock-up Submission (Abridged)', sub: 'CA – DD – VOL IIIA' },
  sd: { id: 'dd-samples-d', t: 'ID Sample, Prototype, Mock-up Submission (Expanded)', sub: 'CA – DD – VOL III' },
  vr: { id: 'dd-variation', t: 'Construction Phase Variation & Specification Control', sub: 'CA – DD – VOL II' },
  revf: { id: 'dd-revision-forms', t: 'Design Revision & Specification Register: Forms', sub: 'CA – DD – VOL I · Forms A–H' },
  saf: { id: 'dd-samples-a-forms', t: 'ID Sample, Prototype, Mock-up Submission (Abridged): Forms', sub: 'CA – DD – VOL IIIA · Forms 01–05' },
  sdf: { id: 'dd-samples-d-forms', t: 'ID Sample, Prototype, Mock-up Submission (Expanded): Forms', sub: 'CA – DD – VOL III · Forms 01–07' },
  vrf: { id: 'dd-variation-forms', t: 'Construction Phase Variation & Specification Control: Forms', sub: 'CA – DD – VOL II · Forms A–J' },
  ef: { id: 'ethics', t: EF, sub: 'CA – POL – VOL I' },
  sfs: { id: 'sustain', t: 'Sustainability Framework Statement', sub: 'CA – POL – VOL IIA' },
  scc: { id: 'supplier', t: 'Supplier Code of Conduct / Responsible Procurement Policy', sub: 'CA – POL – VOL IIIA' },
  sff: { id: 'sustain-forms', t: 'Sustainability Framework: Project Forms', sub: 'CA – POL – VOL IIB' },
  rpf: { id: 'supplier-forms', t: 'Responsible Procurement Forms', sub: 'CA – POL – VOL IIIB' }
};
var PROJ = { pclient: ['Client', 'project-client', ['rev', 'sa', 'sd', 'vr']], pcons: ['Consultant', 'project-consultant', ['rev', 'sa', 'sd', 'vr']],
  pcontr: ['Contracting Agency', 'project-contracting-agency', ['sa', 'sd', 'vr']], psupp: ['Supplier / Vendor', 'project-supplier', ['sa', 'sd']] };
Object.keys(PROJ).forEach(function (g) {
  var p = PROJ[g], items = [];
  /* Forms: the forms of the design delivery volumes above, on their own (review 11w, 16 December 2026) */
  [['Design Delivery', p[2]], ['Forms', p[2].map(function (k) { return k + 'f'; })], ['Policy Statements', ['ef', 'sfs', 'scc']], ['Policy Forms', ['sff', 'rpf']]].forEach(function (grp) {
    items.push({ h: grp[0] });
    grp[1].forEach(function (k) { var d = PDOC[k], r = p[1] + '-' + d.id; items.push({ t: d.t, view: r, dl: d.id }); DOCS[r] = { g: g, id: d.id, t: d.t, sub: d.sub }; });
  });
  G[g] = { name: p[0], short: PR + ' · ' + p[0], route: p[1], parent: 'project', sub: PR, items: items, mail: 'Project Resources (' + p[0] + ')' };
});
['client-ethics', 'architect-on-record-ethics', 'consultants-ethics'].forEach(function (k) { DOCS[k].sub = 'CA – POL – VOL I'; });
/* restricted sections (17 December 2026): inside Project Resources · Client and · Consultant, a section that opens with a second key
   from the studio, only together with the part's own access code and for the same email; the key is valid for 7 days. Its documents
   are those the server lists for the section. */
var INNER = { pclient: 'pclient2', pcons: 'pcons2' }, INNER_OF = {};
Object.keys(INNER).forEach(function (g) { var k = INNER[g]; INNER_OF[k] = g; G[k] = { name: 'Restricted', short: G[g].short + ' · Restricted', route: G[g].route, parent: 'project', sub: PR, mail: G[g].mail + ', restricted section' }; });
function span(g) { return PROJ[g] || INNER_OF[g] ? '7 days' : '24 hours'; }   /* Project Resources: 7 days; the other areas: 24 hours (17 December 2026) */
function ttl(t, cls) { return '<h1 class="dsp ttl ' + (cls || '') + '"><span class="ln"><span>' + esc(t) + '</span></span></h1>'; }

/* ---- views ---- */
function form(g, light) {
  var st = g === 'studio';
  return '<form class="si" data-si="' + g + '" novalidate>' + (light ? '<h2 class="dsp si-h">Sign in</h2>' : '') +
    (expired === g ? '<p class="err" role="alert">Your ' + (span(g) === '7 days' ? '7-day' : '24-hour') + ' access has ended. A new authorization from the studio is needed. Request it below.</p>' : '') +
    '<label><span>Email</span><input type="email" name="e" placeholder="' + (st ? 'Enter your collaborativearchitecture.com email' : 'Enter your registered email') + '" autocomplete="email" enterkeyhint="next" required></label>' +
    '<label><span>' + (st ? 'Password' : 'Access code') + '</span><input type="' + (st ? 'password' : 'text') + '" class="code" name="c" placeholder="' + (st ? 'Enter the studio password' : 'Enter your access code') + '" autocomplete="' + (st ? 'current-password' : 'off') + '" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="go" required></label>' +
    '<p class="err" data-err hidden role="alert"></p>' +
    '<button class="sbtn" type="submit">Sign in</button>' +
    (st ? '<p class="note">For the studio’s team, with a collaborativearchitecture.com email address.</p></form>'
        : '<p class="note">Access is valid for ' + span(g) + ' from authorization. <a href="mailto:' + COORD + '?subject=' + encodeURIComponent((G[g].mail || 'Resources') + ': access request') + '">Request access or a new authorization</a></p></form>');
}
function gate(g) {
  var o = G[g];
  if (inside(g)) return list(g);
  if (o.gate === 'crimson') {
    tone('ink', 'white');
    return '<section class="rs gate"><div class="pa wh"><p class="mono sub">' + SUBT + '</p>' + ttl(o.name) + '<a class="back" href="/resources/">← Resources</a></div>' +
      '<div class="pb cr"><span class="mono lab">Public</span><nav class="doors"><a href="/resources/collaborative-methods/">Collaborative Methods</a></nav><hr class="rule"><span class="mono lab">Restricted | Private access</span>' + form(g) + '</div></section>';
  }
  tone('white', 'ink');
  return '<section class="rs gate"><div class="pa cr"><p class="mono sub">' + (o.sub || SUBT) + '</p>' + ttl(o.name, 's') + '<a class="back" href="#' + o.parent + '">← ' + PARENT[o.parent] + '</a></div>' +
    '<div class="pb wh"><span class="mono lab" style="color:var(--concrete)">Restricted | Private access</span>' + form(g, 1) + '</div></section>';
}
function inner(g) {
  var k = INNER[g], h = '<div class="inr"><h2 class="mono inr-h">Restricted · Second key</h2>';
  if (inside(k)) {
    var ds = Object.keys(DOCS).filter(function (r) { return DOCS[r].g === k; });
    h += '<p class="mono who"><span>Second key valid until ' + esc(until(S[k].until)) + '</span><button type="button" data-out="' + k + '">Close section</button></p>' +
      (ds.length ? '<ul class="items">' + ds.map(function (r) { var d = DOCS[r]; return '<li><h3><a href="#' + r + '">' + esc(d.t) + '</a></h3><div class="acts"><button type="button" class="box" data-dl="' + d.id + '" data-g="' + k + '">Download</button></div></li>'; }).join('') + '</ul>'
                 : '<p class="inr-n">No documents in this section yet.</p>');
  } else {
    h += '<p class="inr-n">This section opens with a second key from the studio, issued to ' + esc(S[g].e) + '. The access code for this part does not open it.</p>' +
      '<form class="si" data-si="' + k + '" novalidate><input type="hidden" name="e" value="' + esc(S[g].e) + '">' +
      (expired === k ? '<p class="err" role="alert">Your second key has ended. A new one from the studio is needed.</p>' : '') +
      '<label><span>Second key</span><input type="text" class="code" name="c" placeholder="Enter your second key" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="go" required></label>' +
      '<p class="err" data-err hidden role="alert"></p><button class="sbtn" type="submit">Open</button>' +
      '<p class="note">A second key is valid for 7 days, with this email only. <a href="mailto:' + COORD + '?subject=' + encodeURIComponent(G[k].mail + ': second key request') + '">Request a second key</a></p></form>';
  }
  return h + '</div>';
}
function who(g) { return '<p class="mono who"><span>Signed in · ' + esc(S[g].e) + '</span>' + (g === 'studio' ? '' : '<span>Access valid until ' + esc(until(S[g].until)) + '</span>') + '<button type="button" data-out="' + g + '">Sign out</button></p>'; }
function list(g) {
  var o = G[g], items = o.items; tone('white', 'ink');
  if (g === 'studio') {   /* the team's own documents follow the one task of this area */
    var ks = Object.keys(SD).sort(function (a, b) { return SD[a].title < SD[b].title ? -1 : 1; });
    items = items.concat(ks.length ? ks.map(function (k) { return { t: SD[k].title, view: 'studio-' + k, dl: k }; }) : [{ t: 'Studio documents', tbs: 1 }]);
  }
  return '<section class="rs"><div class="pa cr"><p class="mono sub">' + (o.sub || SUBT) + '</p>' + ttl(o.name, o.parent ? 's' : '') + (o.parent ? '<a class="back" href="#' + o.parent + '">← ' + PARENT[o.parent] + '</a>' : '<a class="back" href="/resources/">← Resources</a>') + '</div>' +
    '<div class="pb wh">' + who(g) + '<ul class="items' + (o.parent === 'project' ? ' grp-l' : '') + '">' + items.map(function (i) {
      if (i.h) return '<li class="grp"><h2>' + esc(i.h) + '</h2></li>';
      var acts = i.tbs ? '<span class="box tbs">To be supplied</span>' : (i.dl ? '<button type="button" class="box" data-dl="' + i.dl + '" data-g="' + g + '">Download</button>' : '');
      return '<li><h3>' + (i.view ? '<a href="#' + i.view + '">' + esc(i.t) + '</a>' : esc(i.t)) + '</h3>' + (acts ? '<div class="acts">' + acts + '</div>' : '') + '</li>';
    }).join('') + '</ul>' + (INNER[g] ? inner(g) : '') + '</div></section>';
}
function consultant() {
  tone('white', 'ink');
  return '<section class="rs"><div class="pa cr"><p class="mono sub">' + SUBT + '</p>' + ttl('Consultant Resources') + '<a class="back" href="/resources/">← Resources</a></div>' +
    '<div class="pb wh halves"><a href="#architect-on-record"><b>Architect on Record /<br>Resident Architect</b><span class="mono">Restricted | Sign in →</span></a>' +
    '<a href="#consultants"><b>Consultants /<br>Research Collaborators</b><span class="mono">Restricted | Sign in →</span></a></div></section>';
}
function project() {
  tone('white', 'ink');
  return '<section class="rs"><div class="pa cr"><p class="mono sub">' + SUBT + '</p>' + ttl(PR) +
    (WANT ? '<p class="mono gwn">Restricted document · Sign in with the access code issued to you to open it.</p>' : '') + '<a class="back" href="/resources/">← Resources</a></div>' +
    '<div class="pb wh halves quads">' + Object.keys(PROJ).map(function (g) { return '<a href="#' + PROJ[g][1] + '"><b>' + esc(PROJ[g][0]) + '</b><span class="mono">' + (inside(g) ? 'Signed in · Open →' : 'Restricted | Sign in →') + '</span></a>'; }).join('') + '</div></section>';
}
/* a link from a document's index (Related document index): through the sign-in, never straight to a file */
function gateway(r) {
  var id = r.slice(4), ks = Object.keys(DOCS).filter(function (k) { return DOCS[k].id === id; }), hit = ks.filter(function (k) { return inside(DOCS[k].g); })[0];
  if (hit) { want(''); go(hit); return ''; }
  want(ks.length ? id : ''); go('project'); return '';
}
function want(id) { WANT = id; try { if (id) sessionStorage.setItem('ca-res-want', id); else sessionStorage.removeItem('ca-res-want'); } catch (e) {} }
function doc(r) {
  var d = DOCS[r] || { g: 'studio', id: r.slice(7), t: (SD[r.slice(7)] || {}).title || '', sub: (SD[r.slice(7)] || {}).code || '', cap: !!(SD[r.slice(7)] || {}).wide }, g = d.g, o = G[g];
  if (g === 'studio' && inside(g) && !SD[d.id]) { go('studio'); return ''; }
  if (!inside(g)) { go(o.route); return ''; }
  tone('white', 'ink');
  var n = PAGES[d.id] || 0, a = [], i, pt;
  for (i = 1; i <= n; i++) {
    if (SKIP[d.id] ? SKIP[d.id].indexOf(i) > -1 : (!d.cap && (i === 2 || (d.id === 'ethics' && i === n)))) continue;   /* each document's web view leaves out the pages listed with it (cover, quote page, back page: 16 December 2026); older documents: the quote page, and the capability statement keeps it; all stay in the PDFs */
    pt = !d.cap || i === 1;
    var im = '<img' + (pt ? ' class="pt"' : '') + ' src="' + API + '?a=page&amp;g=' + g + '&amp;d=' + d.id + '&amp;p=' + i + '" alt="' + esc(d.t) + ', sheet ' + i + '" loading="' + (a.length < 2 ? 'eager' : 'lazy') + '" width="' + (d.cap ? (i === 1 ? 761 : 1521) : 910) + '" height="' + (d.cap ? 1076 : 1287) + '">';
    var lk = (LINKS[d.id] || {})[i];
    a.push(lk ? '<span class="pgl' + (pt ? ' pt' : '') + '">' + im + lk.map(function (l) { return '<a href="#doc-' + esc(l[4]) + '" title="' + esc(l[5] || '') + '" style="left:' + l[0] + '%;top:' + l[1] + '%;width:' + l[2] + '%;height:' + l[3] + '%"><span class="vh">' + esc(l[5] || '') + '</span></a>'; }).join('') + '</span>' : im);
  }
  return '<section class="rs doc"><div class="pa cr"><p class="mono sub">' + (o.sub || SUBT) + '</p>' + ttl(d.t, 's') + '<a class="back" href="#' + o.route + '">← ' + esc(o.short || o.name) + '</a></div>' +
    '<div class="pb wh"><div class="dbar"><span class="mono">' + esc(d.sub) + '</span><button type="button" class="box" data-dl="' + d.id + '" data-g="' + g + '">Download</button></div><div class="dv pages" tabindex="0">' + a.join('') + '</div><span class="mono scue" aria-hidden="true">Scroll</span></div></section>';
}
var AREAS = { client: 'Client Resources', aor: 'Architect on Record / Resident Architect', cons: 'Consultants / Research Collaborators',
  pclient: 'Project Resources · Client', pcons: 'Project Resources · Consultant', pcontr: 'Project Resources · Contracting Agency', psupp: 'Project Resources · Supplier / Vendor',
  pclient2: 'Project Resources · Client · Restricted (second key)', pcons2: 'Project Resources · Consultant · Restricted (second key)' };
function issue() {
  if (!inside('studio')) { go('studio'); return ''; }
  tone('ink', 'ink');
  var me = esc(S.studio.e), o, v = IC || {}, val = function (k) { return v[k] ? ' value="' + esc(v[k]) + '"' : ''; };
  if (IC && IC.code) {
    o = '<div class="ico" id="ic-out"><div class="icc" role="status"><span class="mono">' + (INNER_OF[IC.area] ? 'Second key issued' : 'Access code issued') + '</span><b>' + esc(IC.code) + '</b><p>For ' + esc(IC.n) + ', ' + esc(AREAS[IC.area]) + '.<br><b style="display:inline;font:inherit;font-weight:600;letter-spacing:0">Valid for ' + span(IC.area) + ', until ' + esc(until(IC.until)) + '.</b></p></div>' +
      (INNER_OF[IC.area] ? '<p>It opens the restricted section only together with the person’s access code for ' + esc(AREAS[INNER_OF[IC.area]]) + ', signed in with the same email. Issue that code too if they do not hold a current one.</p>' : '') +
      (IC.sent ? '<p>The invitation with this code has been sent to <b>' + esc(IC.m) + '</b>, with a copy to you at ' + me + '.</p>'
               : '<p class="err" role="alert">The invitation email could not be sent. Please pass the code on to ' + esc(IC.m) + ' yourself, and tell ' + COORD + '.</p>') +
      (IC.told ? '<p>The notice with the code and the person’s full details has gone to ' + COORD + '.</p>' : '<p class="err" role="alert">The notice to ' + COORD + ' could not be sent. Please forward the details there.</p>') +
      '<p class="icn">The code is shown here once. It is not kept in readable form on the site. If the email lands in the person’s spam folder, pass the code on from your copy.</p>' +
      '<p><button type="button" class="box" data-ic-new>Issue another code</button></p></div>';
  } else {
    o = '<div class="ico" id="ic-out"><h3>What happens when you generate</h3><ol><li>The system creates a random 12-character code. Nobody chooses or types it.</li><li>The invitation with the code goes to the person’s email, with a copy (Cc) to you at ' + me + '. It carries the code only, never a document.</li><li>A notice with the code and the person’s full details goes to ' + COORD + '.</li><li>The code is valid from the moment it is issued: 7 days for Project Resources and its second keys, 24 hours for the other areas. It is shown here on screen so you can pass it on if the email lands in spam.</li></ol><p class="icn">Before generating, check that the person is a known contact on the project or enquiry and that the email belongs to their organization. A new code for the same person and area cancels the earlier one.</p><p class="icn">Each area has its own code. A code for Client or Consultant Resources does not open Project Resources, and a code for one Project Resources area opens that area only.</p><p class="icn">A second key opens the restricted section inside Project Resources · Client or · Consultant. It is valid for 7 days and works only together with the person’s access code for that part, for the same email.</p></div>';
  }
  return '<section class="pg"><p class="mono" style="color:var(--crimson)">Studio Resources · Studio only</p>' + ttl('Issue access code') +
    '<div class="icw"><form class="ic" data-ic novalidate>' + who('studio') +
    '<label><span>Full name</span><input type="text" name="n" placeholder="Name of the person"' + val('n') + ' autocomplete="off" enterkeyhint="next" required></label>' +
    '<label><span>Work email</span><input type="email" name="m" placeholder="Their own work email"' + val('m') + ' autocomplete="off" autocapitalize="off" enterkeyhint="next" required></label>' +
    '<label><span>Organization</span><input type="text" name="o" placeholder="Company or practice"' + val('o') + ' autocomplete="off" enterkeyhint="next" required></label>' +
    '<label><span>Project or enquiry</span><input type="text" name="p" placeholder="Project name or enquiry reference"' + val('p') + ' autocomplete="off" enterkeyhint="next" required></label>' +
    '<fieldset><legend>Area</legend><div class="opt">' + Object.keys(AREAS).map(function (k) { return '<label><input type="radio" name="area" value="' + k + '"' + (v.area === k ? ' checked' : '') + '><span>' + esc(AREAS[k]) + '</span></label>'; }).join('') + '</div></fieldset>' +
    '<label class="chk"><input type="checkbox" name="k"' + (IC && IC.code ? ' checked' : '') + '><span style="font:inherit;letter-spacing:0;text-transform:none;color:var(--ink)">I have checked that this person is a known contact and that the email belongs to their organization.</span></label>' +
    '<p class="err" data-err hidden role="alert"></p><button class="sbtn" type="submit">' + (IC && IC.code ? 'Generate a new code' : 'Generate code') + '</button></form>' + o + '</div>' +
    '<a class="back" href="#studio">← Studio Resources</a></section>';
}
var ROUTES = { client: function () { return gate('client'); }, consultant: consultant, 'architect-on-record': function () { return gate('aor'); }, consultants: function () { return gate('cons'); },
  studio: function () { return gate('studio'); }, 'studio-issue': issue, project: project };
Object.keys(PROJ).forEach(function (g) { ROUTES[PROJ[g][1]] = function () { return gate(g); }; });
Object.keys(DOCS).forEach(function (k) { ROUTES[k] = function () { return doc(k); }; ROUTES['doc-' + DOCS[k].id] = function () { return gateway('doc-' + DOCS[k].id); }; });

function tone(l, r) { hdr.style.setProperty('--hl', l === 'white' ? '#fff' : 'var(--ink)'); hdr.style.setProperty('--hr', r === 'white' ? '#fff' : 'var(--ink)'); hdr.setAttribute('data-l', l); hdr.setAttribute('data-r', r); }
function sdoc(r) { return r.indexOf('studio-') === 0 && /^[a-z0-9-]{1,40}$/.test(r.slice(7)) && !ROUTES[r]; }
function route() { var r = decodeURIComponent((location.hash || '').slice(1)); return ROUTES[r] || sdoc(r) ? r : 'client'; }
function go(r) { if (location.hash !== '#' + r) location.replace('#' + r); else render(); }
var first = true;
function render() {
  if (!ready) return;
  var r = route();
  if (WANT && r !== 'project' && r.indexOf('doc-') !== 0 && !Object.keys(PROJ).some(function (g) { return PROJ[g][1] === r; })) want('');   /* the notice of a restricted document stays only on the way to its sign-in */
  var h = ROUTES[r] ? ROUTES[r]() : doc(r);
  if (!h) return;
  app.innerHTML = h; window.scrollTo(0, 0);
  if (window.matchMedia('(max-width:860px)').matches) { var st = app.querySelector('.rs'), ft = st ? st.firstElementChild : null, one = ft && ft.classList.contains('cr') ? 'white' : 'ink'; if (st) tone(one, one); }
  if (!first) app.focus({ preventScroll: true }); first = false;
  if (expired && r === G[expired].route) expired = '';   /* the notice has been shown on that area's sign-in */
}
window.addEventListener('hashchange', render);

/* ---- actions ---- */
var toastT; function toast(m) { var t = $('#toast'); if (!t) return; t.textContent = m; t.hidden = false; clearTimeout(toastT); toastT = setTimeout(function () { t.hidden = true; }, 6000); }
document.addEventListener('keydown', function (ev) {
  if (ev.key !== 'Enter' || !ev.target.matches || !ev.target.matches('.si input[name=e]')) return;
  var c = ev.target.form.elements.c; if (!c.value.trim()) { ev.preventDefault(); c.focus(); }
});
['pointerup', 'touchend'].forEach(function (n) { document.addEventListener(n, function (ev) {
  var l = ev.target.closest && ev.target.closest('.si label'); if (!l) return;
  var i = l.querySelector('input'); if (i && document.activeElement !== i) i.focus();
}); });
function busy(f, on) { var b = f.querySelector('button[type=submit]'); if (b) b.disabled = on; }
document.addEventListener('submit', function (ev) {
  var f = ev.target.closest('[data-si]'), er, g, e, c;
  if (f) {
    ev.preventDefault(); g = f.getAttribute('data-si'); e = f.elements.e.value.trim(); c = f.elements.c.value.trim(); er = f.querySelector('[data-err]');
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e) || !c) { er.textContent = g === 'studio' ? 'Enter your studio email and the studio password.' : INNER_OF[g] ? 'Enter your second key.' : 'Enter your registered email and your access code.'; er.hidden = false; return; }
    busy(f, true);
    api('signin', { g: g, e: e, c: c }).then(function (j) {
      busy(f, false);
      if (!j.ok) { er.textContent = j.error || 'Sign-in did not work. Please try again.'; er.hidden = false; return; }
      S[g] = j.area; expired = '';
      var w = WANT && Object.keys(DOCS).filter(function (k) { return DOCS[k].id === WANT && DOCS[k].g === g; })[0];
      refresh().then(function () { if (w) { want(''); go(w); } else render(); });
    });
    return;
  }
  f = ev.target.closest('[data-ic]'); if (!f) return;
  ev.preventDefault(); var q = f.elements, d = { n: q.n.value.trim(), m: q.m.value.trim(), o: q.o.value.trim(), p: q.p.value.trim(), area: q.area.value, k: q.k.checked ? '1' : '0' }, msg = '';
  er = f.querySelector('[data-err]');
  if (!d.n || !d.o || !d.p) msg = 'Enter the person’s name, organization and the project or enquiry.';
  else if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(d.m)) msg = 'Enter the person’s work email.';
  else if (!d.area) msg = 'Choose the area this person may enter.';
  else if (d.k !== '1') msg = 'Confirm that you have checked the person and their email.';
  if (msg) { er.textContent = msg; er.hidden = false; return; }
  busy(f, true);
  api('issue', d).then(function (j) {
    busy(f, false);
    if (j.status === 401) { S = {}; render(); return; }
    if (!j.ok) { er.textContent = j.error || 'The code could not be issued. Please try again.'; er.hidden = false; return; }
    IC = { n: d.n, m: d.m, o: d.o, p: d.p, area: d.area, code: j.code, until: j.until, sent: j.sent, told: j.told }; render();
    var out = $('#ic-out'); if (out && window.matchMedia('(max-width:860px)').matches) out.scrollIntoView({ block: 'start' });
  });
});
document.addEventListener('click', function (ev) {
  var t = ev.target, a;
  if ((a = t.closest('[data-out]'))) { var g = a.getAttribute('data-out'); api('signout', { g: g }).then(function () { delete S[g]; if (INNER[g]) delete S[INNER[g]]; if (g === 'studio') IC = null; render(); }); return; }
  if ((a = t.closest('[data-dl]'))) {
    a.disabled = true;
    api('ticket', { g: a.getAttribute('data-g'), d: a.getAttribute('data-dl') }).then(function (j) {
      a.disabled = false;
      if (j.status === 401) { refresh().then(render); return; }
      if (!j.ok) { toast(j.error || 'The download could not be prepared. Please try again.'); return; }
      location.href = j.url;   /* one direct download, from the site's own address */
    });
    return;
  }
  if (t.closest('[data-ic-new]')) { IC = null; render(); var fi = $('.ic input[name=n]'); if (fi) fi.focus(); return; }
});

/* sessions end on the server; the page follows: every minute, and when the visitor comes back to the tab */
function follow() { var was = JSON.stringify(Object.keys(S).filter(inside)); refresh().then(function () { if (JSON.stringify(Object.keys(S).filter(inside)) !== was) render(); }); }
window.setInterval(function () { if (!document.hidden) follow(); }, 60000);
var lastF = 0; app.addEventListener('error', function (ev) { if (ev.target && ev.target.tagName === 'IMG' && Date.now() - lastF > 5000) { lastF = Date.now(); follow(); } }, true);   /* a sheet the server refuses: the access has ended */
var lastF = 0; app.addEventListener('error', function (ev) { if (ev.target && ev.target.tagName === 'IMG' && Date.now() - lastF > 5000) { lastF = Date.now(); follow(); } }, true);   /* a sheet the server refuses: the access has ended */
document.addEventListener('visibilitychange', function () { if (!document.hidden) follow(); });
refresh().then(function () { if (!ready) { app.innerHTML = '<section class="pg"><p class="mono" style="color:var(--crimson)">Resources</p>' + ttl('Private access') + '<p>This area is not available at the moment. Please try again shortly, or write to <a href="mailto:' + COORD + '">' + COORD + '</a>.</p><a class="back" href="/resources/">← Resources</a></section>'; return; } render(); });
})();
