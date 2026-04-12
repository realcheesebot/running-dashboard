import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
raw_runs = json.loads((ROOT / 'data' / 'runs.json').read_text())

rows = []
for a in raw_runs:
    dist_m = a.get('distance') or 0
    dur_s = a.get('duration') or 0
    pace_s_per_km = dur_s / (dist_m / 1000) if dist_m else None
    rows.append({
        'id': a.get('activityId'),
        'name': a.get('activityName') or 'Run',
        'date': a.get('startTimeLocal'),
        'location': a.get('locationName') or '',
        'distance_m': round(dist_m, 2),
        'distance_km': round(dist_m / 1000, 2),
        'distance_mi': round(dist_m / 1609.344, 2),
        'duration_s': round(dur_s, 2),
        'duration_hms': f"{int(dur_s//3600)}:{int((dur_s%3600)//60):02d}:{int(dur_s%60):02d}",
        'pace_sec_per_km': round(pace_s_per_km, 2) if pace_s_per_km else None,
        'pace_min_per_km': None if pace_s_per_km is None else f"{int(pace_s_per_km//60)}:{int(round(pace_s_per_km%60)):02d}/km",
        'avg_hr': a.get('averageHR'),
        'max_hr': a.get('maxHR'),
        'elevation_gain_m': a.get('elevationGain') or 0,
        'cadence_spm': a.get('averageRunningCadenceInStepsPerMinute'),
        'calories': a.get('calories'),
        'activity_type': (a.get('activityType') or {}).get('typeKey'),
    })

rows.sort(key=lambda r: r['date'] or '', reverse=True)
(ROOT / 'app').mkdir(exist_ok=True)
(ROOT / 'app' / 'runs-data.json').write_text(json.dumps(rows, indent=2))
print(f'wrote {len(rows)} runs')
