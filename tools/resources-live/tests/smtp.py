"""test mail catcher: a plain SMTP server on 127.0.0.1:2525 that writes each message to <dir>/mail.jsonl"""
import socket, threading, json, sys, email
from email import policy
LOG = sys.argv[1] + '/mail.jsonl'
def handle(c):
    f = c.makefile('rwb', buffering=0); send = lambda s: f.write((s + '\r\n').encode()); send('220 test')
    st = {'from': '', 'rcpt': []}
    while True:
        l = f.readline()
        if not l: return
        l = l.decode(errors='replace').rstrip('\r\n'); u = l.upper()
        if u.startswith('EHLO'): send('250 ok')
        elif u.startswith('MAIL FROM'): st['from'] = l[10:].strip('<>'); send('250 ok')
        elif u.startswith('RCPT TO'): st['rcpt'].append(l[8:].strip('<>')); send('250 ok')
        elif u == 'DATA':
            send('354 go'); buf = []
            while True:
                x = f.readline().decode(errors='replace')
                if x.rstrip('\r\n') == '.': break
                buf.append(x)
            try:
                m = email.message_from_string(''.join(buf), policy=policy.default)
                try: body = m.get_body(preferencelist=('plain',)).get_content()
                except Exception: body = ''.join(buf)
                rec = {'from': st['from'], 'rcpt': st['rcpt'], 'to': str(m['To'] or ''), 'cc': str(m['Cc'] or ''), 'subject': str(m['Subject'] or ''), 'body': body}
            except Exception as e: rec = {'from': st['from'], 'rcpt': st['rcpt'], 'to': '', 'cc': '', 'subject': 'PARSE ' + repr(e), 'body': ''.join(buf)}
            open(LOG, 'a').write(json.dumps(rec) + '\n'); send('250 ok'); st = {'from': '', 'rcpt': []}
        elif u == 'QUIT': send('221 bye'); return
        else: send('250 ok')
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(('127.0.0.1', 2525)); s.listen(20)
while True:
    c, _ = s.accept(); threading.Thread(target=handle, args=(c,), daemon=True).start()
