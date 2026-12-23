"""compare_with_older.py: the same requests against Send's server here and against the older server, in memory, and the
answers compared (Issues__Send #287). Nothing leaves the machine: both apps run in this machine's memory, without
credentials, through their test clients.

    python3 -I tools/compare_with_older.py <checkout of the-cyber-boardroom/SGraph-AI__App__Send>

Each app runs in its own process (both are the package sgraph_ai_app_send). For each request it records the status, the
content type, and the shape of the body: the sorted keys of a JSON object, or the length of anything else. Values that
are new on every run (ids, times) are not compared; their keys are. Exit 1 on any difference.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCENARIO = r'''
import json, os, sys
for name in ('AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_SESSION_TOKEN', 'AWS_PROFILE', 'AWS_CA_BUNDLE'):
    os.environ.pop(name, None)
os.environ['SEND__STORAGE_MODE'] = 'memory'
from sgraph_ai_app_send.lambda__user.user__config import ENV_VAR__SGRAPH_SEND__ACCESS_TOKEN, HEADER__SGRAPH_SEND__ACCESS_TOKEN
os.environ[ENV_VAR__SGRAPH_SEND__ACCESS_TOKEN] = 'made-up-token-for-the-comparison'
from sgraph_ai_app_send.lambda__user.fast_api.Fast_API__SGraph__App__Send__User import Fast_API__SGraph__App__Send__User
client = Fast_API__SGraph__App__Send__User().setup().client()
good   = {HEADER__SGRAPH_SEND__ACCESS_TOKEN: 'made-up-token-for-the-comparison'}
out    = []
t_id   = []
def shape(r):
    kind = r.headers.get('content-type', '').split(';')[0]
    try:
        body = r.json()
        return kind, sorted(body) if isinstance(body, dict) else type(body).__name__
    except Exception:
        return kind, len(r.content)
def call(method, path, headers=None, **kw):
    r = getattr(client, method)(path, headers=headers if headers is not None else good, **kw)
    label = path.replace(t_id[0], '{transfer_id}') if t_id else path                                # the new id differs every run
    out.append(dict(request=f'{method.upper()} {label}', status=r.status_code, shape=shape(r)))
    return r
for p in ('health', 'server', 'status', 'version', 'versions'): call('get', f'/api/info/{p}')
call('post', '/api/transfers/create', headers={}, json=dict(file_size_bytes=4))                      # no token
t = call('post', '/api/transfers/create', json=dict(file_size_bytes=4, content_type_hint='application/octet-stream')).json().get('transfer_id', 'none'); t_id.append(t)
call('post', f'/api/transfers/upload/{t}', content=b'abcd', headers={**good, 'content-type': 'application/octet-stream'})
call('post', f'/api/transfers/complete/{t}')
call('get' , f'/api/transfers/info/{t}')
call('get' , f'/api/transfers/download/{t}')
call('get' , f'/api/transfers/download-base64/{t}')
call('get' , '/api/transfers/info/doesnotexist0')
call('get' , '/api/transfers/check-token/made-up-name')
call('post', '/api/transfers/validate-token/made-up-name')
call('delete', f'/api/transfers/delete/{t}')
call('get' , '/api/presigned/capabilities')
call('post', '/api/presigned/initiate', json=dict(file_size_bytes=10_000_000, num_parts=2))
call('post', '/api/presigned/complete', json=dict(transfer_id='doesnotexist0', upload_id='x', parts=[]))
call('post', '/api/presigned/cancel/doesnotexist0/x')
call('get' , '/api/presigned/upload-url/doesnotexist0')
call('get' , '/api/presigned/download-url/doesnotexist0')
call('post', '/api/early-access/signup', json=dict(name='Made Up', email='made.up@example.com'))
for p in ('og', 'og-image', 'info'): call('get', f'/api/public-preview/{p}/doesnotexist0')
paths = client.get('/api/openapi.json').json()['paths']
out.append(dict(request='the addresses', status=0, shape=sorted(f'{m.upper()} {p}' for p, ops in paths.items() for m in ops if not p.startswith('/api/vault'))))
print(json.dumps(out))
'''

def run(root):
    env = {k: v for k, v in os.environ.items() if not k.startswith('AWS_')}
    env['PYTHONPATH'] = root
    r = subprocess.run([sys.executable, '-c', SCENARIO], cwd=root, env=env, capture_output=True, text=True)
    if r.returncode: sys.exit(f'{root}: the scenario failed\n{r.stderr[-2000:]}')
    return json.loads(r.stdout.strip().splitlines()[-1])

def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    older, here = run(os.path.abspath(sys.argv[1])), run(HERE)
    bad = 0
    for a, b in zip(older, here):
        same = a == b
        bad += not same
        print(f'{"same" if same else "DIFFERENT"}  {b["request"]}  {b["status"]}' + ('' if same else f'\n    older: {a}\n    here:  {b}'))
    if len(older) != len(here): bad += 1; print('DIFFERENT: the number of requests')
    print(f'{len(here) - bad} of {len(here)} the same')
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main())
