"""Server tests for api/resources.php, against the test site of setup.sh. Usage: test_api.py <test dir>"""
import json, os, re, sys, time, hashlib, shutil, urllib.request, urllib.parse, urllib.error, http.cookiejar
T = sys.argv[1]; B = 'http://localhost:8771'; D = T + '/root/_private/resources'; MAIL = T + '/mail.jsonl'; ME = 'mujib@collaborativearchitecture.com'; PW = 'test-pass-123'
res = []
def client():
    cj = http.cookiejar.CookieJar(); return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj)), cj
def call(op, a, data=None, origin=B, raw=False, **q):
    req = urllib.request.Request(B + '/api/resources.php?' + urllib.parse.urlencode(dict(a=a, **q)), data=urllib.parse.urlencode(data).encode() if data is not None else None, headers={'Origin': origin} if data is not None else {})
    try: r = op.open(req); code = r.status; body = r.read(); hd = dict(r.headers)
    except urllib.error.HTTPError as e: code = e.code; body = e.read(); hd = dict(e.headers)
    return (code, body, hd) if raw else (code, json.loads(body) if body[:1] == b'{' else body[:80])
def fetch(op, u):
    try: x = op.open(B + u); return x.status, x.read(), dict(x.headers)
    except urllib.error.HTTPError as e: return e.code, e.read(), dict(e.headers)
def mails(): return [json.loads(l) for l in open(MAIL)] if os.path.exists(MAIL) else []
def ok(name, cond, extra=''): res.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(extra)[:200]) if (extra and not cond) else ''))
def js(n): return json.load(open(f'{D}/{n}.json'))
def put(n, v): json.dump(v, open(f'{D}/{n}.json', 'w'))
def tick(st): s = js('state'); s['tick'] = 0; put('state', s); call(st, 'tick'); time.sleep(0.4)
for f in os.listdir(D):
    if f.endswith('.json') or f.startswith('log-') or f == 'lock': os.remove(f'{D}/{f}')
if os.path.exists(MAIL): os.remove(MAIL)

st, _ = client(); c, r = call(st, 'state'); ok('state: nobody signed in', c == 200 and r['areas'] == {})
c, r = call(st, 'signin', dict(g='studio', e='someone@gmail.com', c=PW)); ok('studio: outside address refused', c == 403, r)
c, r = call(st, 'signin', dict(g='studio', e=ME, c='wrong')); ok('studio: wrong password refused', c == 401, r)
c, r = call(st, 'signin', dict(g='studio', e=ME, c=PW), origin='https://evil.example'); ok('sign-in from another site refused', c == 403, r)
c, r = call(st, 'issue', dict(n='A', m='a@b.co', o='O', p='P', area='client', k='1')); ok('issue: needs a studio sign-in', c == 401, r)
c, r = call(st, 'signin', dict(g='studio', e='Mujib@CollaborativeArchitecture.com', c=PW)); ok('studio: signed in', c == 200 and r['area']['e'] == ME, r)
c, r = call(st, 'state'); ok('state: studio', 'studio' in r['areas'])
c, r = call(st, 'issue', dict(n='', m='sara@client.com', o='O', p='P', area='client', k='1')); ok('issue: name needed', c == 422)
c, r = call(st, 'issue', dict(n='Sara', m='info@client.com', o='O', p='P', area='client', k='1')); ok('issue: shared mailbox refused', c == 422)
c, r = call(st, 'issue', dict(n='Sara', m='sara@client.com', o='O', p='P', area='studio', k='1')); ok('issue: studio is not an area to hand out', c == 422)
c, r = call(st, 'issue', dict(n='Sara', m='sara@client.com', o='O', p='P', area='client', k='0')); ok('issue: confirmation needed', c == 422)
n0 = len(mails()); c, r = call(st, 'issue', dict(n='Sara Khan', m='Sara.Khan@Client.com', o='Example Developments', p='Riyadh villa', area='client', k='1')); code = r.get('code', '')
ok('issue: code made', c == 200 and len(code) == 14 and r['sent'] and r['told'], r); time.sleep(0.3); m = mails()[n0:]
ok('invitation to the person, copy to the issuer', any(x['to'] == 'sara.khan@client.com' and x['cc'] == ME and code in x['body'] and 'valid for 24 hours' in x['body'] and '/resources/access/#client' in x['body'] for x in m), m)
ok('notice to enquiry@ with the full details', any(x['to'] == 'enquiry@collaborativearchitecture.com' and code in x['body'] and 'Example Developments' in x['body'] and 'Riyadh villa' in x['body'] and 'Issued by: mujib@' in x['body'] for x in m), m)
raw = open(f'{D}/codes.json').read(); ok('the code is stored only as a hash', code not in raw and code.replace('-', '') not in raw)

cl, cj = client()
c, r = call(cl, 'signin', dict(g='client', e='sara.khan@client.com', c='AAAA-BBBB-CCCC')); ok('client: wrong code refused', c == 401, r)
c, r = call(cl, 'signin', dict(g='client', e='nobody@client.com', c=code)); ok('client: unknown email, same message', c == 401 and 'not right' in r['error'], r)
c, r = call(cl, 'signin', dict(g='aor', e='sara.khan@client.com', c=code)); ok('a client code does not open another area', c == 401, r)
n0 = len(mails()); c, r = call(cl, 'signin', dict(g='client', e='sara.khan@client.com', c=code.lower().replace('-', ' '))); ok('client: signed in (code typed loosely)', c == 200, r); time.sleep(0.3)
ok('sign-in notice to enquiry@', any('Resources sign-in' in x['subject'] and 'sara.khan@client.com' in x['body'] for x in mails()[n0:]))
ck = [k for k in cj if k.name == 'ca_res'][0]; ok('cookie: HttpOnly, SameSite', ck.has_nonstandard_attr('HttpOnly') and ck.get_nonstandard_attr('SameSite') == 'Lax')
c, b, h = call(cl, 'page', raw=True, g='client', d='capability', p=1); ok('sheet picture for a signed-in client', c == 200 and h['Content-Type'] == 'image/jpeg' and b[:2] == b'\xff\xd8')
c, b, h = call(cl, 'page', raw=True, g='client', d='aor', p=1); ok("another area's document refused", c == 404)
c, b, h = call(cl, 'page', raw=True, g='aor', d='aor', p=1); ok('an area not signed in to is refused', c == 401)
c, b, h = call(cl, 'page', raw=True, g='client', d='../config', p=1); ok('path tricks refused', c == 404)
an, _ = client(); c, b, h = call(an, 'page', raw=True, g='client', d='capability', p=1); ok('no sign-in, no document', c == 401)
c, r = call(an, 'ticket', dict(g='client', d='ethics')); ok('no sign-in, no download link', c == 401)
c, r = call(cl, 'ticket', dict(g='client', d='ethics')); url = r.get('url', ''); ok('download link made', c == 200 and url.startswith('/api/resources.php?a=dl&t='))
c, b, h = fetch(cl, url); man = json.load(open(f'{D}/docs/manifest.json'))
ok('download: the PDF, declared honestly', c == 200 and b[:5] == b'%PDF-' and h['Content-Type'] == 'application/pdf' and 'attachment; filename="CA-ETHICS-Ethical-Framework.pdf"' in h['Content-Disposition'] and int(h['Content-Length']) == len(b) and h.get('X-Content-Type-Options') == 'nosniff', h)
ok('download: same fingerprint as published', hashlib.sha256(b).hexdigest() == man['ethics']['sha256'])
c, b, h = fetch(an, url); ok('the link does not work for anyone else', c == 403)
fetch(cl, url); fetch(cl, url); c, b, h = fetch(cl, url); ok('the link stops after three fetches', c == 403)
logs = [json.loads(l) for f in os.listdir(D) if f.startswith('log-') for l in open(f'{D}/{f}')]; dl = [e for e in logs if e['type'] == 'download']
ok('one download logged, with the email', len(dl) == 1 and dl[0]['email'] == 'sara.khan@client.com')
f = f'{D}/docs/ethics/file.pdf'; shutil.copy(f, f + '.bak'); open(f, 'ab').write(b'x'); n0 = len(mails())
c, r = call(cl, 'ticket', dict(g='client', d='ethics')); c, b, h = fetch(cl, r['url']); time.sleep(0.3)
ok('a changed file is blocked and the studio told', c == 503 and any('blocked' in x['subject'] for x in mails()[n0:])); shutil.move(f + '.bak', f)

c, r = call(st, 'register'); row = r['rows'][0]; ok('register lists the code, without the code', c == 200 and row['e'] == 'sara.khan@client.com' and row['state'] == 'In use' and 'code' not in row and 'h' not in row, r)
c, r = call(cl, 'register'); ok('register is for the studio only', c == 401)
c, r = call(st, 'end', dict(id=row['id'])); ok('access ended by the studio', c == 200, r)
c, b, h = call(cl, 'page', raw=True, g='client', d='capability', p=1); ok('ended access stops at once', c == 401)
c, r = call(cl, 'signin', dict(g='client', e='sara.khan@client.com', c=code)); ok('an ended code no longer signs in', c == 401)

c, r = call(st, 'issue', dict(n='Ravi', m='ravi@aor.com', o='AoR Studio', p='Tower', area='aor', k='1')); c1 = r['code']
c, r = call(st, 'issue', dict(n='Ravi', m='ravi@aor.com', o='AoR Studio', p='Tower', area='aor', k='1')); c2 = r['code']
a1, _ = client(); c, r = call(a1, 'signin', dict(g='aor', e='ravi@aor.com', c=c1)); ok('an earlier code is cancelled by a new one', c == 401)
c, r = call(a1, 'signin', dict(g='aor', e='ravi@aor.com', c=c2)); ok('the new code works', c == 200)
c, b, h = call(a1, 'page', raw=True, g='aor', d='aor', p=3); ok('architect on record sees their framework', c == 200)
c, b, h = call(a1, 'page', raw=True, g='aor', d='ethics', p=1); ok('and the Ethical Framework', c == 200)
c, b, h = call(a1, 'page', raw=True, g='aor', d='ethics', p=2); ok('the quote page is not served to the web view', c == 404)
c, b, h = call(a1, 'page', raw=True, g='aor', d='capability', p=1); ok('but not the client documents', c == 404)

cs = js('codes'); [x.update(exp=int(time.time()) - 10) for x in cs if x['e'] == 'ravi@aor.com' and not x['ended']]; put('codes', cs)
ss = js('sessions'); [v.update(exp=int(time.time()) - 10) for s in ss.values() for g, v in s['g'].items() if g == 'aor']; put('sessions', ss)
c, b, h = call(a1, 'page', raw=True, g='aor', d='aor', p=3); ok('after 24 hours the session ends', c == 401)
c, r = call(a1, 'signin', dict(g='aor', e='ravi@aor.com', c=c2)); ok('after 24 hours the code no longer works', c == 401)

c, r = call(st, 'issue', dict(n='Lina', m='lina@consult.com', o='Consult', p='Lab', area='cons', k='1'))
cs = js('codes'); [x.update(exp=int(time.time()) - 5) for x in cs if x['e'] == 'lina@consult.com']; put('codes', cs); n0 = len(mails()); tick(st); m = mails()[n0:]
inv = [x for x in m if x['to'] == 'lina@consult.com']; ok('an unused code is replaced once, automatically', len(inv) == 1 and 'expired before it was used' in inv[0]['body'] and inv[0]['cc'] == ME, m)
ok('the studio is told of the replacement', any('Automatic replacement' in x['body'] for x in m if x['to'].startswith('enquiry@')))
c4 = re.search(r'Access code: (\S+)', inv[0]['body']).group(1); a2, _ = client(); c, r = call(a2, 'signin', dict(g='cons', e='lina@consult.com', c=c4)); ok('the replacement code works', c == 200); call(a2, 'signout', dict(g='cons'))
cs = js('codes'); [x.update(exp=int(time.time()) - 5, used=0) for x in cs if x['e'] == 'lina@consult.com']; put('codes', cs); n0 = len(mails()); tick(st)
ok('no second replacement', not [x for x in mails()[n0:] if x['to'] == 'lina@consult.com'])

bf, _ = client(); codes = [call(bf, 'signin', dict(g='client', e='guess@x.com', c='ZZZZ-ZZZZ-ZZZ%d' % i))[0] for i in range(7)]; time.sleep(0.3)
ok('five wrong attempts, then a pause', codes[:5] == [401] * 5 and codes[5] == 429 and codes[6] == 429, codes)
ok('the studio is told of the pause', any('paused' in x['subject'] for x in mails())); put('fails', {})

s = js('state'); s['report'] = 1; put('state', s); n0 = len(mails()); tick(st); rep = [x for x in mails()[n0:] if 'weekly report' in x['subject']]
ok('weekly report sent to enquiry@', len(rep) == 1 and 'DOWNLOADS' in rep[0]['body'] and 'SIGN-INS' in rep[0]['body'], mails()[n0:])
n0 = len(mails()); tick(st); ok('and only once a week', not [x for x in mails()[n0:] if 'weekly report' in x['subject']])

ss = js('sessions'); [s.update(seen=int(time.time()) - 1900) for s in ss.values()]; put('sessions', ss)
c, r = call(st, 'state'); ok('30 minutes without activity ends the session', r['areas'] == {})
call(st, 'signin', dict(g='studio', e=ME, c=PW)); call(st, 'signout', dict(g='studio')); c, r = call(st, 'state'); ok('sign out', r['areas'] == {})
open(f'{D}/config.php', 'w').write("<?php return ['studio_password' => ''];"); time.sleep(2.5); c, r = call(st, 'signin', dict(g='studio', e=ME, c='anything'))
ok('no studio password set: the studio sign-in stays closed', c == 503, (c, r)); open(f'{D}/config.php', 'w').write("<?php return ['studio_password' => '" + PW + "', 'site' => 'http://localhost:8771'];"); time.sleep(2.5)
c, b, h = fetch(an, '/_private/resources/docs/ethics/file.pdf'); ok('private folder closed to the web (the site rule, as on the test server)', c == 403)
print('\n%d of %d passed' % (sum(res), len(res))); sys.exit(0 if all(res) else 1)
