import json,hashlib,subprocess
from pathlib import Path
files='experiment.cjs ablated.cjs controller.cjs cert.cjs proxy.cjs broker.cjs probe.c probe.dll bin/mosquitto.exe bin/libssl-3-x64.dll bin/libcrypto-3-x64.dll run.py design.txt source.json jobs.json plan.json generate.py extract.py provenance.json windows.json'.split()
with open('inputs.json','x') as f:json.dump({p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files},f,indent=1)
subprocess.run(['node','experiment.cjs','phase14.jsonl','jobs.json','1','1'],check=True,timeout=3600)
