"""Replay the recorded trials without opening a broker or modifying the inputs."""
import hashlib, pathlib, subprocess, sys, tempfile, shutil, csv, math
root = pathlib.Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Use Python with assertions enabled.")

def close(a,b):
    if a == b: return True
    try: return math.isclose(float(a),float(b),abs_tol=1e-9,rel_tol=1e-9)
    except ValueError: return False

for study, result in [('phase12','contrasts.csv'),('phase13','confirmatory.csv'),('phase14','primary.csv'),('phase15','primary.csv')]:
    src = root/study
    for line in (src/'SHA256SUMS.txt').read_text().splitlines():
        digest,name = line.split(maxsplit=1)
        if hashlib.sha256((src/name).read_bytes()).hexdigest() != digest:
            raise ValueError('Checksum mismatch: '+name)
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)/study
        shutil.copytree(src,d)
        outputs=[result]
        if study=='phase15':outputs.extend(['trials.csv','pairs.csv','matching.csv','summary.csv'])
        for name in outputs:(d/name).unlink()
        for cmd in [['node','replay.cjs'],[sys.executable,'analyze.py'],[sys.executable,'audit.py']]:
            if (d/cmd[1]).exists(): subprocess.run(cmd,cwd=d,check=True)
        def records(path):
            with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.reader(f))
        for name in outputs:
            for i,(a,b) in enumerate(zip(records(src/name),records(d/name),strict=True),1):
                if not all(close(x,y) for x,y in zip(a,b,strict=True)):
                    raise ValueError(f'{study}/{name} row {i} differs')
            print(study,name,'verified',flush=True)

with tempfile.TemporaryDirectory() as tmp:
    d=pathlib.Path(tmp)
    (d/'phase14').mkdir()
    shutil.copyfile(root/'phase14/phase14.jsonl',d/'phase14/phase14.jsonl')
    subprocess.run([sys.executable,str(root/'sensitivity.py')],cwd=d,check=True)
    for i,(a,b) in enumerate(zip(records(root/'sensitivity.csv'),records(d/'sensitivity.csv'),strict=True),1):
        if not all(close(x,y) for x,y in zip(a,b,strict=True)):
            raise ValueError(f'sensitivity.csv row {i} differs')
    print('sensitivity.csv verified')
