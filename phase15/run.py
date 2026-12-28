import json,hashlib,subprocess
from pathlib import Path
files=[*Path().glob('*.cjs'),*map(Path,['probe.c','probe.dll','bin/mosquitto.exe','bin/libssl-3-x64.dll','bin/libcrypto-3-x64.dll','run.py','extract.py','provenance.json','generate.py','source.json','plan.json','windows.json','design.txt','excluded.json'])]
with open('inputs.json','x') as f:json.dump({p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files},f,indent=1)
subprocess.run(['node','experiment.cjs','phase15.jsonl','plan.json','18','150103'],check=True,timeout=3600)


