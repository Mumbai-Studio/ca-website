#!/usr/bin/env python3
"""Microsoft Clarity on the live site, loaded the way Google Analytics is: only after a visitor accepts analytics
(9 December 2026). Usage: clarity_patch.py <live upload copy> <out dir> <version name>

What changes:
  site-7.*.js   - Clarity is started next to Google Analytics when analytics are accepted, told the visitor's choice through
                  Microsoft's consent API (consentv2), and stopped, with its cookies removed, when consent is withdrawn.
                  Never on the Resources sign-in pages. The privacy policy text gains Clarity in its three tables.
  load.*.js     - names the new site-7.
  every page    - the new loader name; the cookie box names Microsoft Clarity next to Google Analytics;
                  the privacy page carries the same policy text as the script.
  site-config.js - the Clarity project ID.
  version.txt
The security policy (CSP) line in .htaccess is changed by the host; the note gives the exact line."""
import sys, os, re, glob, hashlib, shutil, json
base, out, VER = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
up = os.path.join(out, 'upload'); os.makedirs(up, exist_ok=True)
rd = lambda p: open(p, encoding='utf-8', newline='').read()
h12 = lambda t: hashlib.sha256(t.encode('utf-8')).hexdigest()[:12]
def wr(rel, t):
    p = os.path.join(up, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def one(t, a, b, what):
    assert t.count(a) == 1, (what, t.count(a)); return t.replace(a, b)

CLARITY_ID = 'zqcy1zr68s'

# 1. site-7
s7 = glob.glob(os.path.join(base, 'assets', 'site-7.*.js')); assert len(s7) == 1; old7 = os.path.basename(s7[0]); t = rd(s7[0])
for name in ('CaCl', 'CaClOff', '__caCl'): assert name not in t, name
GRANT = 'window.clarity("consentv2",{ad_Storage:"denied",analytics_Storage:"granted"})'
fn = ('function CaCl(){var e=(window.CA_CONFIG||{}).clarity||"";'
      'if(!/^[a-z0-9]{6,16}$/i.test(e)||/^\\/resources\\/access(\\/|$)/.test(location.pathname))return;'
      'if(window.__caCl){window.clarity&&' + GRANT + ';return}window.__caCl=1;'
      '(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;'
      't.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)})(window,document,"clarity","script",e);'
      + GRANT + '}'
      'function CaClOff(){window.clarity&&window.clarity("consentv2",{ad_Storage:"denied",analytics_Storage:"denied"});'
      'var t=location.hostname.replace(/^www\\./,"");document.cookie.split(";").map(function(a){return a.split("=")[0].trim()})'
      '.filter(function(a){return/^_cl(ck|sk)$/.test(a)}).forEach(function(a){["",t,"."+t].forEach(function(s){'
      'document.cookie=a+"=; Max-Age=0; path=/"+(s?"; domain="+s:"")})})}')
# start Clarity where Google Analytics starts (same live-site and automated-visitor checks), before the GA-only checks
t = one(t, 'function Si(){const e=O.CFG.ga4;if(!re||ne||ra||!/^G-[A-Z0-9]+$/i.test(e||""))return;',
        fn + 'function Si(){if(!re||ne)return;CaCl();const e=O.CFG.ga4;if(ra||!/^G-[A-Z0-9]+$/i.test(e||""))return;', 'Si')
t = one(t, 'function Yr(){const e=O.CFG.ga4;if(!e)return;', 'function Yr(){CaClOff();const e=O.CFG.ga4;if(!e)return;', 'Yr')
t = one(t, '(ra||document.cookie.includes("_ga"))&&Yr()', '(ra||window.__caCl||document.cookie.includes("_ga")||document.cookie.includes("_clck"))&&Yr()', 'withdraw')
# privacy policy text (also in the prerendered privacy page, below)
P = [  # (in the script, in the page)
 ('["You accept analytics","Through Google Analytics: pages viewed, time on the site, approximate location (city or country), device and browser, how you reached us","Only with your consent"],',
  '["You accept analytics","Through Google Analytics: pages viewed, time on the site, approximate location (city or country), device and browser, how you reached us","Only with your consent"],'
  '["You accept analytics","Through Microsoft Clarity: how the pages are used (clicks, scrolling and pointer movement, shown as heatmaps and session replays, with anything typed into forms hidden), device and browser","Only with your consent"],'),
 ('["Google (Google Analytics)","Counts visits and shows how the site is used, only with your consent","Analytics data","United States and worldwide"],',
  '["Google (Google Analytics)","Counts visits and shows how the site is used, only with your consent","Analytics data","United States and worldwide"],'
  '["Microsoft (Clarity)","Shows how the pages are used, as heatmaps and session replays, only with your consent","Usage and device data","United States and worldwide"],'),
 ('and Google Analytics only if you accept it.', 'and Google Analytics and Microsoft Clarity only if you accept them.'),
 ('["<code>_ga</code>, <code>_ga_[ID]</code>","Google Analytics","Distinguish visitors and visits, to count them","Up to 2 years","Only after you accept analytics"]]',
  '["<code>_ga</code>, <code>_ga_[ID]</code>","Google Analytics","Distinguish visitors and visits, to count them","Up to 2 years","Only after you accept analytics"],'
  '["<code>_clck</code>, <code>_clsk</code>","Microsoft Clarity","Recognize a returning visitor and group the pages of one visit","Up to 1 year (<code>_clsk</code>: 1 day)","Only after you accept analytics"]]'),
 ('Last updated: November 2026.', 'Last updated: December 2026.'),
]
for a, b in P: t = one(t, a, b, a[:40])
new7 = 'site-7.' + h12(t) + '.js'; wr('assets/' + new7, t)

# 2. loader
ld = glob.glob(os.path.join(base, 'assets', 'load.*.js')); assert len(ld) == 1; oldl = os.path.basename(ld[0])
lj = one(rd(ld[0]), '/assets/' + old7, '/assets/' + new7, 'loader'); newl = 'load.' + h12(lj) + '.js'; wr('assets/' + newl, lj)

# 3. pages
def row(cells, labels):
    return '<tr>' + ''.join(f'<td data-l="{l}">{c}</td>' for c, l in zip(cells, labels)) + '</tr>'
W, C, R = 'When', 'What we collect', 'Required or optional'
PP = [
 (row(['You accept analytics', 'Through Google Analytics: pages viewed, time on the site, approximate location (city or country), device and browser, how you reached us', 'Only with your consent'], [W, C, R]),
  row(['You accept analytics', 'Through Microsoft Clarity: how the pages are used (clicks, scrolling and pointer movement, shown as heatmaps and session replays, with anything typed into forms hidden), device and browser', 'Only with your consent'], [W, C, R])),
 (row(['Google (Google Analytics)', 'Counts visits and shows how the site is used, only with your consent', 'Analytics data', 'United States and worldwide'], ['Provider', 'What it does for us', 'Data it handles', 'Where']),
  row(['Microsoft (Clarity)', 'Shows how the pages are used, as heatmaps and session replays, only with your consent', 'Usage and device data', 'United States and worldwide'], ['Provider', 'What it does for us', 'Data it handles', 'Where'])),
 (row(['<code>_ga</code>, <code>_ga_[ID]</code>', 'Google Analytics', 'Distinguish visitors and visits, to count them', 'Up to 2 years', 'Only after you accept analytics'], ['Name', 'Set by', 'What it does', 'How long', 'When']),
  row(['<code>_clck</code>, <code>_clsk</code>', 'Microsoft Clarity', 'Recognize a returning visitor and group the pages of one visit', 'Up to 1 year (<code>_clsk</code>: 1 day)', 'Only after you accept analytics'], ['Name', 'Set by', 'What it does', 'How long', 'When'])),
]
BOX_A = 'With your permission we also use Google Analytics to understand how it is used.'
BOX_B = 'With your permission we also use Google Analytics and Microsoft Clarity to understand how it is used.'
pages = 0; skipped = []
for p in sorted(glob.glob(os.path.join(base, '**', '*.html'), recursive=True)):
    rel = os.path.relpath(p, base).replace(os.sep, '/'); n = rd(p)
    if oldl not in n: skipped.append(rel); continue
    n = n.replace('/assets/' + oldl, '/assets/' + newl)
    if 'id="ck"' in n: n = one(n, BOX_A, BOX_B, rel + ' cookie box')
    if rel == 'privacy/index.html':
        for a, b in PP: n = one(n, a, a + b, 'privacy page row')
        n = one(n, 'and Google Analytics only if you accept it.', 'and Google Analytics and Microsoft Clarity only if you accept them.', 'privacy sentence')
        n = one(n, 'Last updated: November 2026.', 'Last updated: December 2026.', 'privacy date')
    wr(rel, n); pages += 1

# 4. settings file, version
cfg = rd(os.path.join(here, 'site-config.live-2026-12-09.js'))
cfg = one(cfg, "  turnstileSiteKey:", "  // Microsoft Clarity project ID (heatmaps and session replays). Like Google Analytics, it loads only after a visitor\n"
          "  // accepts analytics, and never on the Resources sign-in pages (9 December 2026). Leave empty to switch Clarity off.\n"
          f"  clarity: '{CLARITY_ID}',\n\n  turnstileSiteKey:", 'config')
wr('site-config.js', cfg)
vt = rd(os.path.join(base, 'version.txt')).split('\n')
vt[1] = 'version ' + VER; vt[2:] = ['patch on top of 2026-12-08-resources9 (Microsoft Clarity, loaded only after a visitor accepts analytics; privacy policy and cookie box name it)']; wr('version.txt', '\n'.join(vt) + '\n')
json.dump({'old': [old7, oldl], 'new': [new7, newl], 'pages': pages, 'skipped': skipped}, open(os.path.join(out, 'clarity-patch.json'), 'w'), indent=1)
print(new7, newl, pages, 'pages; not touched:', skipped)
