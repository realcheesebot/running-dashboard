from pathlib import Path
from mapmyfitness import MapMyFitness

creds = {}
for line in Path('/home/ubuntu/.openclaw/workspace/projects/running-dashboard/.env.mapmyrun').read_text().splitlines():
    if '=' in line:
        k,v = line.split('=',1)
        creds[k]=v

print('loaded creds for', creds['MAPMYRUN_EMAIL'])
print('MapMyFitness class', MapMyFitness)
