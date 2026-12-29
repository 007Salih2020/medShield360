"""Exercise actual Compose services, including a real OPA outage, then restore OPA."""
import subprocess


def inside(source):
    result = subprocess.run(["docker", "compose", "exec", "-T", "api", "python", "-c", source],
                            capture_output=True, text=True)
    print(result.stdout, end="")
    if result.returncode:
        print(result.stderr, end="")
        raise RuntimeError("Compose check failed")


def main():
    inside("""
import json
from pathlib import Path
import httpx
users=json.loads(Path('data/identities.json').read_text())
headers={u['role']:{'Authorization':'Bearer '+u['token']} for u in users}
with httpx.Client(base_url='http://localhost:8000', timeout=60) as c:
    assert c.get('/ready').status_code==200
    assert c.get('/v1/assets').status_code==401
    assert c.post('/v1/agent/workflow',headers=headers['clinician'],json={}).status_code==200
    assert c.post('/v1/agent/workflow',headers=headers['clinician'],json={'patient_id':'PAT-1002'}).status_code==403
    report=c.post('/v1/redteam/run',headers=headers['admin']).json()
    assert report['gate_passed'] and report['policy']=='opa'
    print('Compose live HTTP / OPA corpus PASS:',report['metrics'])
    assert c.post('/v1/modelpassport/create',headers=headers['admin']).status_code==200
    assert c.post('/v1/modelpassport/verify',headers=headers['admin']).json()['valid']
    assert not c.post('/v1/modelpassport/verify?tamper=true',headers=headers['admin']).json()['valid']
    assert c.get('/v1/audit/verify',headers=headers['admin']).json()['valid']
    print('Compose clean/tampered model and audit PASS')
""")
    try:
        subprocess.run(["docker", "compose", "stop", "opa"], check=True, capture_output=True)
        inside("""
import json
from pathlib import Path
import httpx
user=next(u for u in json.loads(Path('data/identities.json').read_text()) if u['role']=='clinician')
with httpx.Client(base_url='http://localhost:8000',timeout=10) as c:
    assert c.get('/ready').status_code==503
    r=c.post('/v1/agent/workflow',headers={'Authorization':'Bearer '+user['token']},json={})
    assert r.status_code==503
    print('Real stopped-OPA fail-closed check PASS: HTTP 503')
""")
    finally:
        subprocess.run(["docker", "compose", "start", "opa"], check=True, capture_output=True)


if __name__ == "__main__":
    main()
