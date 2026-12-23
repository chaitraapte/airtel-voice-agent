#!/usr/bin/env python3
"""Create or update the Bolna agent from agent/. Secrets come from .env and are never written to disk.

  python3 scripts/deploy.py                 create (first time) or update the live agent
  python3 scripts/deploy.py --broken-copy   create/update a test copy with a wrong API key (scenario 10)
"""
import json, os, re, sys, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = os.path.join(ROOT, '.env')
TOOLS = ['verify_account', 'check_outage', 'run_line_test', 'raise_ticket', 'transfer_call']

def env():
    d = {}
    for line in open(ENV):
        if '=' in line and not line.lstrip().startswith('#'):
            k, v = line.strip().split('=', 1); d[k.replace('export ', '').strip().upper()] = v.strip().strip('"\'')
    d.setdefault('MESA_BASE_URL', 'https://api-production-ace1b4c4.up.railway.app/v1')
    return d

def save_env(key, value):
    lines = [l.rstrip('\n') for l in open(ENV) if not l.startswith(key + '=')]
    open(ENV, 'w').write('\n'.join(lines + [f'{key}={value}']) + '\n')

def api(e, method, path, body=None):
    r = urllib.request.Request('https://api.bolna.ai' + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={'Authorization': 'Bearer ' + e['BOLNA_API_KEY'], 'Content-Type': 'application/json', 'User-Agent': 'airtel-agent-deploy'})
    try:
        return json.load(urllib.request.urlopen(r, timeout=40))
    except urllib.error.HTTPError as x:
        sys.exit(f'{method} {path}: HTTP {x.code} {x.read().decode()[:800]}')

def read(p): return open(os.path.join(ROOT, 'agent', p), encoding='utf-8').read()

def build(e, broken=False):
    v = dict(e)
    if broken: v['MESA_API_KEY'] = 'wrong-key-for-failure-test'
    def fill(text):
        def sub(m):
            if not v.get(m[1]): sys.exit(f'{m[1]} is missing in .env')
            return v[m[1]]
        return re.sub(r'\$\{(\w+)\}', sub, text)
    cfg, en = json.loads(read('config.json')), read('prompt.md')
    tools, params = [], {}
    for name in TOOLS:
        if name == 'transfer_call' and not v.get('TRANSFER_NUMBER'):
            print('WARNING: TRANSFER_NUMBER is not in .env, so transfer_call is NOT on the agent yet.'); continue
        t = json.loads(fill(read(f'tools/{name}.json'))); val = t.pop('value')
        if name == 'transfer_call': val['param'] = json.dumps(val['param'])
        tools.append(t); params[name] = val
    if broken: cfg['agent_name'] += ' - BROKEN KEY TEST COPY'
    tc = cfg['tasks'][0]['tools_config']
    tc['api_tools'] = {'tools': tools, 'tools_params': params}
    L = tc['multilingual_config']['languages']
    L['en']['system_prompt'] = en
    L['hi']['system_prompt'] = en + '\n\n' + read('prompt.hi.md')
    return {'agent_config': cfg, 'agent_prompts': {'task_1': {'system_prompt': en}}}

if __name__ == '__main__':
    e = env(); broken = '--broken-copy' in sys.argv
    key = 'BOLNA_BROKEN_AGENT_ID' if broken else 'BOLNA_AGENT_ID'
    body = build(e, broken)
    if e.get(key):
        api(e, 'PUT', '/v2/agent/' + e[key], body); print('updated', e[key])
    else:
        r = api(e, 'POST', '/v2/agent', body); save_env(key, r['agent_id']); print('created', r['agent_id'])
