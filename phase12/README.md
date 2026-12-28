# Phase 12 | Counterbalanced prediction study

Open Phase12.html offline. The design was saved before collection in design.txt. The 96 blocks include two orders per workload, with a separate calibration for each workload and certificate profile. No calibration or warm-up outcome contributes to the scored comparison.

## Verify the archive
Extract all files into one directory, then run these commands there with assertions enabled. The collection host used Windows x64, Intel Core i7-13650HX, Node 24.24.0, Python 3.13 and NumPy.

    node replay.cjs
    python analyze.py
    python report.py

replay.cjs reconstructs the predictive controller trace from its initial state, delivered feedback and recorded stale checks. It does not reconstruct every timer wake-up. analyze.py verifies the recorded collection input digests, skipping only missing binary files. It checks the plan and counterbalancing, the calibration target, independent seeds, cap changes recorded by the random controller, the integral of pending activations, subscriber and publisher timing and receipt counts. SHA256SUMS.txt covers the distributed files. No credentials, broker executables or libraries are included.

## Recollect
Copy only the collection files to a new empty directory on a dedicated Windows x64 test machine. These are the CJS files, probe.c, setup.ps1, generate.py, source.json, design.txt, run.py, analyze.py and report.py. Run in PowerShell with Node, Python, pip and NumPy available.

    .\setup.ps1
    python generate.py
    python run.py
    node replay.cjs
    python analyze.py

The original Phase 9 setup steps were collected into setup.ps1. This helper checks hashes of downloaded Eclipse and 7-Zip installers, extracts them locally, and builds the C plugin using a local pip installation of Zig. Phase 12 reused the verified local Mosquitto 2.1.4 and plugin binaries without rerunning setup. These binaries are recorded in inputs.json. Setup does not install a service. The launcher uses a temporary loopback listener and removes its short-lived key after startup. A runtime directory may retain public certificates and configuration after exit. Collection uses exclusive file creation. A fresh analysis needs its own interpretation.txt, hardware and date information before using report.py. Archived narrative applies only to the included log.

## Workloads
source.json is the Phase 11 window extract. generate.py selects new segments within the same pressure cycles and replaces the timing schedules. The shift is 180 samples. The new severe profiles are synthetic and use seed 120081. Each arm has 24 unique cycles split into two waves of 12. The profiles use repeated bursts separated by irregular gaps. During broker shocks the plugin adds work at CONNECT and incoming PUBLISH events. During network shocks a shared link proxy serializes socket chunks and delays both directions. Both workload types include background traffic, processing costs and network constraints. Eight MQTT publishers send planned bursts every 10 ms during shocks, catching up late sends. Matching scheduled counts does not guarantee identical delivery timing.

Execution uses seed 121771 to shuffle the four workload and certificate groups within each wave. Each group includes a fixed-two warm-up. Each subsequent workload has one calibration and four scored rotations. Every scored policy runs first in one pair and second in another. Within each wave and setting, six windows use PRRP and six use RPPR. The calibration always precedes these four periods. Independent randomized seeds are stored in windows.json. No scored predictive outcomes set the targets. A 100 ms pause follows each run, after completion and telemetry drain. Carryover beyond this pause may remain. The first-pair subset checks sensitivity to prior scored runs.

A rotation starts about 35 ms into a monitored window. The harness retires the existing socket upon admission and performs a full mutual TLS 1.3 connection with a pre-issued client identity, then waits for MQTT CONNACK. The broker plugin returns observations of key type, serial and client ID checked against the expected set. The separate QoS 1 subscriber checks payloads and acknowledges the broker packet identifier. The server and issuer use ECDSA. Client authentication varies. The TLS exchange uses X25519 and AES-128-GCM. Node uses OpenSSL 3.5.10 and Mosquitto uses OpenSSL 3.6.5.

## Controllers
Predictive is the Phase 11 nobudget variant in ablated.cjs. Its warning combines recent delay, variation and positive innovation. It adjusts the cap from one to four, reducing it to one with stale feedback. Calibration uses identical logic. The target c is the sum of calibration launch-to-CONNACK times divided by full rotation duration, clipped to [1,2]. Randomized control draws a cap of two with probability c minus one, otherwise one, at each new remaining-client count, using the 16807 generator modulo 2147483647. The integrated difference between pending count and target c overrides draws when outside ±12 client-ms. Positive excess forces one and negative excess forces two. The band narrows to ±1 for the final 12 admissions. Neither controller cancels ongoing activations. No telemetry delay values drive randomized decisions. Its peak range differs from prediction and its prior calibration is an advantage unavailable on unseen workloads.

## Data and inference
- phase12.jsonl includes the warm-ups (block zero), calibrations (position one within a measured block) and scored rotations (positions two to five). The field randomSeed11 retains the name from the earlier code. The seed values are new. Fields t, rows, times and trace provide the monotonic origin, scheduled and actual telemetry stamps, per-client activation intervals and cap history in milliseconds. The authentication probe results are in the companion auth JSON.
- trials.csv contains scored runs with period numbers one to four. calibration.csv contains excluded calibration runs. avg is time-weighted concurrency, ms is fleet rotation time, late is the count over 10 ms among the first 100 messages, numerically also a percent. p95 is the nearest-rank 95th percentile. full, scheduled, first50, over20 and over50 are percentages. slip is maximum marked queue dispatch slip in ms.
- pairs.csv contains signed predictive minus randomized differences in each order and absolute occupancy gaps. windows.csv averages both orders within each window. summary.csv contains policy means. contrasts.csv contains estimates and paired percentile limits from 10,000 draws with seed 120760. Share differences are percentage points. The main analysis resamples window means within wave and assigned sequence, preserving both paired orders and avoiding pseudoreplication. Each stratum contains six windows. The PR minus RP order contrast measures whether the policy difference changes by order. It is not an isolated estimate of carryover.
- matched and strict retain windows where both pairs have gaps at most 0.15 and 0.05 respectively. mean_match uses an absolute difference of at most 0.05 after averaging the two orders. slip5 requires maximum dispatch slip at most 5 ms in all four trials. These subsets are exploratory and subject to selection bias. Empty subsets are omitted. Sparse subset intervals may be unstable or degenerate. Intervals are unadjusted for multiplicity and do not establish operational safety or equivalence.

## Data credit
N. Helwig, E. Pignanelli and A. Schütze, Condition monitoring of hydraulic systems (2015), UCI Machine Learning Repository. https://doi.org/10.24432/C5CW21. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/. The extract encodes six PS1–PS6 pressure readings as big-endian float32 values at nominal 100 Hz. Phase 12 keeps the final 320 samples of each earlier 500-sample extract. No endorsement is implied.
