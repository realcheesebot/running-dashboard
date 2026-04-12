import json
from pathlib import Path
from garminconnect import Garmin

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
DETAILS = DATA / 'run-details'
GPX_DIR = DETAILS / 'gpx'
DETAILS.mkdir(parents=True, exist_ok=True)
GPX_DIR.mkdir(parents=True, exist_ok=True)

raw_runs = json.loads((DATA / 'runs.json').read_text())

env = {}
for line in (ROOT / '.env').read_text().splitlines():
    if '=' in line:
        k, v = line.split('=', 1)
        env[k] = v

client = Garmin(email=env['GARMIN_EMAIL'], password=env['GARMIN_PASSWORD'])
client.login()

rows = []
for i, run in enumerate(raw_runs, start=1):
    activity_id = run['activityId']
    print(f'[{i}/{len(raw_runs)}] {activity_id}', flush=True)
    details = client.get_activity_details(activity_id)
    gpx = client.download_activity(activity_id, dl_fmt=client.ActivityDownloadFormat.GPX)
    (DETAILS / f'{activity_id}.json').write_text(json.dumps(details, indent=2))
    (GPX_DIR / f'{activity_id}.gpx').write_bytes(gpx)
    rows.append({
        'id': activity_id,
        'details_path': f'./run-details/{activity_id}.json',
        'gpx_path': f'./run-details/gpx/{activity_id}.gpx',
    })

(ROOT / 'app' / 'run-details-index.json').write_text(json.dumps(rows, indent=2))
print('done', len(rows), flush=True)
