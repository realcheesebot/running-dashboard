import csv
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'app'
DATA = ROOT / 'data'

garmin_runs = json.loads((APP / 'runs-data.json').read_text())
mapmyrun_csv = DATA / 'mapmyrun.csv'

FMT_CANDIDATES = [
    '%b. %d, %Y',
    '%B %d, %Y',
]

def parse_date(s: str) -> str:
    s = s.strip().replace('Sept.', 'Sep.')
    for fmt in FMT_CANDIDATES:
        try:
            return datetime.strptime(s, fmt).strftime('%Y-%m-%d 00:00:00')
        except ValueError:
            pass
    raise ValueError(f'Unsupported date: {s}')

map_rows = []
with mapmyrun_csv.open() as f:
    reader = csv.DictReader(f)
    for row in reader:
        activity_type = (row.get('Activity Type') or '').strip().lower()
        if activity_type != 'run':
            continue
        distance_mi = float(row.get('Distance (mi)') or 0)
        duration_s = float(row.get('Workout Time (seconds)') or 0)
        if distance_mi <= 0 or duration_s <= 0:
            continue
        pace_min_mi = float(row.get('Avg Pace (min/mi)') or 0)
        pace_total_seconds = int(round(pace_min_mi * 60)) if pace_min_mi else None
        pace_label = f"{pace_total_seconds // 60}:{pace_total_seconds % 60:02d}/mi" if pace_total_seconds else ''
        link = (row.get('Link') or '').strip()
        workout_id = link.rstrip('/').split('/')[-1] if link else ''
        map_rows.append({
            'id': f'mapmyrun-{workout_id}' if workout_id else f"mapmyrun-{row.get('Workout Date')}-{distance_mi}",
            'name': 'MapMyRun Run',
            'date': parse_date(row.get('Workout Date') or row.get('Date Submitted') or ''),
            'location': '',
            'distance_m': round(distance_mi * 1609.344, 2),
            'distance_km': round(distance_mi * 1.609344, 2),
            'distance_mi': round(distance_mi, 2),
            'duration_s': round(duration_s, 2),
            'duration_hms': f"{int(duration_s//3600)}:{int((duration_s%3600)//60):02d}:{int(duration_s%60):02d}",
            'pace_sec_per_km': round(duration_s / (distance_mi * 1.609344), 2) if distance_mi else None,
            'pace_min_per_km': '',
            'pace_min_per_mi': pace_label,
            'avg_hr': int(float(row.get('Avg Heart Rate') or 0)) if row.get('Avg Heart Rate') else None,
            'max_hr': None,
            'elevation_gain_m': 0,
            'cadence_spm': None,
            'calories': int(float(row.get('Calories Burned (kCal)') or 0)) if row.get('Calories Burned (kCal)') else None,
            'activity_type': 'running',
            'source': 'mapmyrun',
            'external_link': link,
            'has_detail_page': False,
        })

for row in garmin_runs:
    row.setdefault('source', 'garmin')
    row.setdefault('external_link', '')
    row.setdefault('has_detail_page', True)
    if not row.get('pace_min_per_mi') and row.get('pace_sec_per_km'):
        sec_per_mi = row['duration_s'] / row['distance_mi'] if row.get('distance_mi') else None
        if sec_per_mi:
            sec_per_mi = int(round(sec_per_mi))
            row['pace_min_per_mi'] = f"{sec_per_mi // 60}:{sec_per_mi % 60:02d}/mi"

combined = garmin_runs + map_rows
combined.sort(key=lambda r: r['date'] or '', reverse=True)
(APP / 'runs-data.json').write_text(json.dumps(combined, indent=2))
print(f'garmin={len(garmin_runs)} mapmyrun={len(map_rows)} combined={len(combined)}')
