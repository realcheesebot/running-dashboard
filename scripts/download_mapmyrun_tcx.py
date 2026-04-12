import csv
import time
from pathlib import Path
from urllib.parse import urlparse
import requests

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
TCX_DIR = DATA / 'mapmyrun-tcx'
TCX_DIR.mkdir(parents=True, exist_ok=True)

csv_path = DATA / 'mapmyrun.csv'
creds = {}
for line in (ROOT / '.env.mapmyrun.cookies').read_text().splitlines():
    if '=' in line:
        k, v = line.split('=', 1)
        creds[k] = v

headers = {
    'User-Agent': creds['MAPMYRUN_USER_AGENT'],
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Referer': 'https://www.mapmyfitness.com/',
    'Cookie': creds['MAPMYRUN_COOKIE'],
}

session = requests.Session()
session.headers.update(headers)

rows = []
with csv_path.open() as f:
    reader = csv.DictReader(f)
    rows = list(reader)

success = 0
failed = 0
for idx, row in enumerate(rows, start=1):
    link = (row.get('Link') or '').strip()
    if not link:
        continue
    workout_id = link.rstrip('/').split('/')[-1]
    out = TCX_DIR / f'{workout_id}.tcx'
    if out.exists() and out.stat().st_size > 0:
        print(f'[{idx}/{len(rows)}] skip {workout_id} exists', flush=True)
        success += 1
        continue
    url = f'https://www.mapmyfitness.com/workout/export/{workout_id}/tcx'
    try:
        r = session.get(url, timeout=40, allow_redirects=True)
        ctype = r.headers.get('content-type', '')
        body = r.text[:200] if 'text' in ctype or 'xml' in ctype or not ctype else ''
        if r.status_code == 200 and ('<TrainingCenterDatabase' in r.text or '<?xml' in r.text):
            out.write_text(r.text)
            print(f'[{idx}/{len(rows)}] ok {workout_id} {len(r.text)} bytes', flush=True)
            success += 1
        else:
            print(f'[{idx}/{len(rows)}] fail {workout_id} status={r.status_code} ctype={ctype} body={body!r}', flush=True)
            failed += 1
        time.sleep(0.5)
    except Exception as e:
        print(f'[{idx}/{len(rows)}] error {workout_id} {type(e).__name__}: {e}', flush=True)
        failed += 1

print(f'done success={success} failed={failed}', flush=True)
