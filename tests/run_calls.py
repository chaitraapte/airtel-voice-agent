#!/usr/bin/env python3
"""Run eval scenarios as real Bolna web calls (macOS + Chrome). Spends Bolna credit.
  python3 tests/run_calls.py 1 2 3        run scenarios once each
Raw results go to private/runs/ (not committed)."""
import concurrent.futures, hashlib, http.server, json, os, shutil, subprocess, sys, tempfile, threading, time, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT + '/scripts', ROOT + '/tests']
import deploy, scenarios
E, PORT = deploy.env(), 8765
OUT = ROOT + '/private/runs'; CL = ROOT + '/private/clips'; os.makedirs(OUT, exist_ok=True); os.makedirs(CL, exist_ok=True)
results = {}
SDK = ROOT + '/private/sdk.js'
if not os.path.exists(SDK):
    subprocess.run(['curl', '-sL', 'https://cdn.jsdelivr.net/gh/bolna-ai/web-call@v3.2.0/dist/bolna-web-call.min.js', '-o', SDK], check=True)

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, b, t='application/json', c=200):
        self.send_response(c); self.send_header('Content-Type', t); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
        if u.path == '/': self.send(open(ROOT + '/tests/caller.html', 'rb').read(), 'text/html; charset=utf-8')
        elif u.path == '/sdk.js': self.send(open(SDK, 'rb').read(), 'text/javascript')
        elif u.path.startswith('/scenario/'): self.send(json.dumps(scenarios.S[int(u.path.split('/')[-1])]).encode())
        elif u.path == '/clip':
            v, t = q['v'][0], q['t'][0]; f = f"{CL}/{hashlib.md5((v + t).encode()).hexdigest()}.wav"
            if not os.path.exists(f): subprocess.run(['say', '-v', v, '-r', '165', '--file-format=WAVE', '--data-format=LEI16@24000', '-o', f, t], check=True)
            self.send(open(f, 'rb').read(), 'audio/wav')
        else: self.send(b'{}', c=404)
    def do_POST(self):
        b = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        if self.path.startswith('/session'):
            a = E['BOLNA_BROKEN_AGENT_ID'] if scenarios.S[int(self.path.split('=')[-1])].get('broken') else E['BOLNA_AGENT_ID']
            self.send(json.dumps(deploy.api(E, 'POST', '/web-call/session', {'agent_id': a})).encode())
        elif self.path == '/result':
            r = json.loads(b); results[r['id']] = r; self.send(b'{}')

def wallet(): return deploy.api(E, 'GET', '/user/me').get('wallet')
srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
start = wallet(); print('wallet before', start)
FLOOR = 300  # agreed credit limit: never start a call below this wallet balance
NEED = float(os.environ.get('CALL_COST', 20))  # most one call may use
lock = threading.Lock()
def run(sid):
    if wallet() < FLOOR + NEED: print('skipped', sid, '- credit limit'); return
    s = scenarios.S[int(sid)]
    prof = tempfile.mkdtemp()
    p = subprocess.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', f'--user-data-dir={prof}', '--no-first-run', '--autoplay-policy=no-user-gesture-required', '--mute-audio', f'http://127.0.0.1:{PORT}/?s={sid}'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t = time.time()
    while sid not in results and time.time() - t < 240: time.sleep(.5)
    p.terminate(); p.wait(); shutil.rmtree(prof, ignore_errors=True)
    r = results.get(sid) or {'id': sid, 'why': 'no result', 'transcript': [], 'ev': []}
    r.update(name=s['name'], at=time.strftime('%Y-%m-%d %H:%M'))
    d = {}
    for _ in range(12):   # wait until Bolna has finished writing the call record
        time.sleep(2)
        if not r.get('run'): break
        d = deploy.api(E, 'GET', f"/executions/{r['run']}/debug?include=execution,progression")
        if d['execution'].get('status') == 'completed' and d['execution'].get('total_cost'): break
    r['debug'] = d
    json.dump(r, open(f"{OUT}/{int(sid):02d}-{time.strftime('%H%M%S')}.json", 'w'), indent=1, ensure_ascii=False)
    x = d.get('execution') or {}
    with lock:
        print(f"\n=== {sid} {s['name']} | {r['why']} | {x.get('conversation_duration')}s | cost {x.get('total_cost')} | {r.get('run')}")
        for m in (d.get('progression') or {}).get('transcript') or r['transcript']: print('  ' + json.dumps(m, ensure_ascii=False)[:420])
        if not r['transcript']: print(r['ev'])
# Two calls at a time: the account's concurrency limit.
with concurrent.futures.ThreadPoolExecutor(2) as ex: list(ex.map(run, sys.argv[1:]))
print('\nwallet after', wallet())
