# Phase 14 | Matched factorial migration study

Open Phase14.html offline. design.txt and the collection inputs were hashed locally by run.py before running the collector. This is a prospective local design, not an external registration. See primary.csv for the twelve prespecified differences and contrasts.csv for additional exploratory differences. The prior studies described in the paper have separate archives.

## Reanalysis
Extract to a new directory. With Node 24.24.0 and Python 3.13 with NumPy installed, run from that directory with assertions enabled.

    node replay.cjs
    python analyze.py
    python audit.py
    python report.py

The archive omits executables and private keys. analyze.py verifies the original collection digests except for unavailable binaries, validates order, telemetry timing, occupancy and controller limits, and checks peer counts and group records. replay.cjs replays the predictive trace including recorded stale checks. audit.py recomputes endpoints from timestamps independently of analyze.py. Narrative text files used by report.py apply only to this study. SHA256SUMS.txt lists the distributed files before reanalysis. The optional figure scripts need Pillow and Windows fonts. Flowchart.svg can be edited in a vector editor. The statistical analysis does not require figure generation.

## Collection in a separate lab directory
Use a new empty folder on Windows x64. Copy experiment.cjs, controller.cjs, ablated.cjs, proxy.cjs, cert.cjs, broker.cjs, probe.c, setup.ps1, extract.py, source.json, provenance.json, plan.json, jobs.json, generate.py, run.py, design.txt, replay.cjs, analyze.py and audit.py. Use PowerShell with Node, Python, pip, NumPy and internet access for setup.

    .\setup.ps1
    python generate.py
    python run.py
    node replay.cjs
    python analyze.py
    python audit.py

The existing verified Mosquitto 2.1.4 broker and instrumentation DLL from earlier studies were reused unchanged. setup.ps1 reproduces earlier extraction and compilation commands. It was not rerun in Phase 14. It downloads verified installers and extracts locally, without a Windows service. It builds the plugin with the local Zig compiler installed via pip. The broker listens on loopback, with temporary server and issuer credentials. The launcher removes the temporary private key on normal startup. A runtime directory with public test certificates and temporary configuration may remain. Use only on a dedicated lab machine. Original environment: Intel Core i7-13650HX, Windows x64, Node 24.24.0 with OpenSSL 3.5.10, Mosquitto with OpenSSL 3.6.5. Input manifests and logs are exclusively created.

## Design and workload inputs
source.json, plan.json and jobs.json are sufficient to rerun the workload. To reproduce the sampling from scratch only, extract.py expects ../phase8/hydraulic.zip and the window IDs in ../phase8/windows.json and ../phase13/windows.json. provenance.json stores all 224 excluded cycles and the source ZIP digest. plan.json contains 512 measured trials. jobs.json prepends eight block-zero warm-ups using the first plan window with codes 0 to 7 in order. Each plan tuple gives fleet size, treatment code, stress family, wave, hydraulic cycle identifier, block number and within-block position. A separate eight-client preflight excluded from analysis verified the four combinations.

Seed 140803 selected 64 fresh hydraulic cycles and assigned orders. Seed 140804 drew new severe shock schedules. Each of two waves has 16 distinct windows per stress family, each tested under all eight combinations. Within each wave and stress family every treatment appears twice per position, and every ordered pair of distinct adjacent treatments occurs twice. Each window is the unit for resampling. The earlier Phase 13 order scheme is not pooled with these observations. The unused command-line seed argument of the legacy runner does not generate Phase 14 orders. jobs.json specifies the entire schedule.

The treatment code is four times the indicator for predictive admission plus two times the indicator for ML-DSA-44 plus one for hybrid X25519MLKEM768. Thus 0 to 3 represent fixed 2 with profiles A to D and 4 to 7 use prediction in that order. A uses ECDSA P-256 and X25519. B changes A to hybrid exchange. C uses ML-DSA-44 and X25519. D combines ML-DSA-44 and hybrid exchange. The broker and certificate authority remain ECDSA. Nonrotating telemetry and background clients keep profile A. The rotating fleet uses one profile for both initial and replacement credentials. Test credentials are reused between exchange groups for each signature type. The client checks TLS 1.3, absence of resumption, TLS_AES_128_GCM_SHA256 and the actual group from getEphemeralKeyInfo. The broker plugin logs peer identifier, serial and client key type and injects scheduled processing work. The launcher checks all 96 peers against the expected replacement set. Missing and untrusted credentials were tested separately at startup.

The proxy serializes traffic per direction with added delay. Broker stress uses 14 to 32 Mbps with 0.4 to 1.8 ms per direction, and 3 to 6.5 ms added work per CONNECT and 0.16 to 0.41 ms per incoming publication. Network stress uses 2.5 to 6 Mbps, 3 to 9 ms transit delay, 0.5 to 2.5 ms connection work and 0.05 to 0.15 ms publication work. Eight background publishers catch up late sends in bursts. Equal totals do not guarantee equal arrival times. A separate group of 96 initial clients connects before each scored rotation, followed by a settling pause. The prior shock schedule expires before the next setup. The rotation starts about 35 ms after monitoring begins. Fixed two is constant. Prediction uses the frozen nobudget variant in ablated.cjs with positive delay innovations and stale feedback protection. It never cancels pending handshakes.

## Output files
- phase14.jsonl contains all 520 records, including block zero warm-ups. t is the monotonic origin in milliseconds. rows records target release, actual publication, subscriber receipt and PUBACK. times stores the device index and relative launch and completion. negotiated stores each replacement connection group. traffic stores socket bytes written and read by the outer client TCP socket at CONNACK. It includes TLS and MQTT setup, possible session tickets and excludes transport headers. It is not a packet capture. The authentication control log accompanies the JSONL.
- trials.csv contains 512 scored records. late and scheduled are shares in percent above 10 ms, respectively from actual and target publication to the later of receipt and PUBACK. over20 and over50 use actual publication. All use the first 100 messages per run. p95 is the nearest-rank percentile. full extends through drain. ms is first launch to final CONNACK. avg is summed connection duration divided by rotation time. slip is maximum proxy dispatch lateness. bytes is mean connection bytes per device.
- summary.csv has 16 policy and workload means. paired.csv stores all 1,280 window contrasts. primary.csv contains the 12 primary estimates with nominal and Bonferroni-adjusted percentile intervals. The signature effect is ((C-A)+(D-B))/2, exchange is ((B-A)+(D-C))/2 and interaction is (D-C)-(B-A). Positive indicates more time or more late messages. Whole paired windows are resampled 100,000 times within wave with NumPy seed 140805. Adjusted limits use quantiles 0.05/24 and 1-0.05/24 for approximate familywise coverage. contrasts.csv gives nominal limits and exploratory endpoints using the first 10,000 draws unless primary. Secondary labels hybrid_EC, hybrid_ML, ML_X and ML_H are B-A, D-C, C-A and D-B respectively. Combined is D-A. The policy contrast is predictive minus fixed two. Occupancy was measured rather than forced in this factorial study.
- The benchmark uses one host with synthetic shocks. Results cannot certify plant safety, establish noninferiority, quantify quantum attack resistance or isolate individual primitive cost.

## Attribution
N. Helwig, E. Pignanelli and A. Schütze, Condition monitoring of hydraulic systems (2015), UCI Machine Learning Repository, https://doi.org/10.24432/C5CW21, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/. Six PS1–PS6 channels sampled at 100 Hz are encoded as 24-byte big-endian float payloads. Each extract includes 500 samples and the monitor uses the required prefix. No endorsement is implied.
