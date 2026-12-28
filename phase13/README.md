# Phase 13 | Prospective held-out validation

Open Phase13.html for the study report. design.txt records the protocol saved before collection, and inputs.json contains SHA-256 digests made by the launcher before invoking Node. These local records do not constitute external preregistration. The selected cycles, workload parameters, orders and seeds were fixed before the run.

## Reproduce the analysis

Extract the archive to an empty directory. Use Node 24.24.0 and Python 3.13 with NumPy and assertions enabled.

    node replay.cjs
    python analyze.py
    python audit.py
    python report.py

The analysis checks the recorded digests of the original inputs except for binaries omitted from distribution. It verifies group membership, counterbalancing, programmed shocks, delivered feedback, cap enforcement, occupancy integration, calibration targets and the random decisions recorded at limit transitions. replay.cjs checks the recorded adaptive traces against baseline feedback, delivered feedback and logged stale checks. audit.py independently recalculates all four endpoints for all five policy rows from raw times and checks the paired estimates. Descriptive text files used by report.py apply only to the archived data. SHA256SUMS.txt lists the distributed files.

## Fresh data collection

Use a separate, empty Windows x64 lab directory. Copy only the CJS files, probe.c, setup.ps1, run.py, source.json, generate.py, plan.json, design.txt, provenance.json, extract.py, analyze.py and audit.py. These commands require pip and internet access for setup.

    .\setup.ps1
    python generate.py
    python run.py
    node replay.cjs
    python analyze.py
    python audit.py

The original host used Windows x64, Intel Core i7-13650HX, Node 24.24.0 and OpenSSL 3.5.10 on the client, Eclipse Mosquitto 2.1.4 and OpenSSL 3.6.5 on the broker. Phase 13 reused the Phase 12 broker and plugin binaries. setup.ps1 reconstructs the earlier installation steps and was not rerun in this phase. It checks installer hashes for 7-Zip and Eclipse Mosquitto, extracts local files, installs a local Zig compiler using pip, and compiles the instrumentation plugin. No service installation or external broker is required. The temporary lab key is removed after startup. A runtime folder with public credentials and configuration can remain after exit. Collect only in an isolated directory. Logs and input manifests use exclusive creation.

## Workload generation

The distributed source.json and plan.json are sufficient to rerun generation. To recreate the source extract from scratch, extract.py additionally needs ../phase8/hydraulic.zip and ../phase8/windows.json from the earlier study. provenance.json records the ZIP digest and all 144 excluded cycle identifiers. The archive and older benchmark are unnecessary for ordinary analysis. The 80 selected zero-based cycles and start columns are recorded in source.json. Sampling, shock generation, group shuffling and primary resampling use seeds 130514, 130515, 130516 and 130517 respectively. Each randomized comparator has its own independently drawn seed in windows.json. The inherited randomSeed11 field holds the Phase 13 seed.

Both client profiles share windows and schedules. The 40 broker and 40 network schedules each have four to eight shocks. Shocks end by 920 ms. The broker arm adds 3 to 6.5 ms per CONNECT and 0.16 to 0.41 ms per incoming PUBLISH during shocks, alongside 14 to 32 Mbps links. The network arm uses 2.5 to 6 Mbps per direction with 3 to 9 ms one-way delays, 0.5 to 2.5 ms connection work and 0.05 to 0.15 ms per publication. The proxy serializes chunks on a shared queue per direction. Background traffic comes from eight QoS 1 publishers in bursts scheduled every 10 ms during shocks. Overdue sends catch up. This preserves counts without guaranteeing identical timing. Sensor content is empirical. Shocks are synthetic. One machine hosted all processes.

## Policies and measurements

Each of eight groups contains a fixed-two warm-up and 20 workload blocks. Each block starts with an excluded predictive calibration. The subsequent five scored periods use P for predictive, T for reactive, R for randomized and 1 or 2 for fixed caps. Each of ten Williams sequences occurs twice in each group. All ordered adjacent pairs occur four times each. Positions in trials.csv are one-based with calibration at position one. The period column numbers the scored periods one through five. The separate calibration always precedes the five trials and does not set the measured predictive outcome. Within each group the scored prediction occurs before random in exactly ten blocks. Previous trial effects can persist despite the 100 ms pause.

A fleet of 96 clients rotates after about 35 ms of monitoring. Each admission retires the old socket and establishes a fresh, mutually authenticated TLS 1.3 session with a replacement client certificate. Server and issuer use ECDSA with X25519 key exchange. The harness verifies serial, identity and client key type. MQTT 3.1.1 CONNACK ends each activation. No CA issuance, disk deployment or actual plant equipment is timed. Telemetry uses separate persistent publisher and subscriber connections with payload checks and broker-assigned subscriber acknowledgements.

The predictive nobudget controller and reactive neither variant in ablated.cjs use caps one through four. Reactive uses current delay. Prediction takes the maximum of current delay and a warning score based on smoothed delay, variability and positive innovation. Both share the stale check, thresholds and recovery logic. Fixed policies limit outstanding clients without cancelling pending work. The randomized control uses the calibration occupancy clipped to [1,2] as target c. At every new remaining-client count it draws two with probability c minus one, otherwise one. The 16807 multiplicative generator is used modulo 2147483647. An integrated excess over 12 client-ms forces one and a deficit of more than 12 forces two. The band narrows to one for the final 12 admissions. This is a comparator with a known prior target and a different peak range from predictive control.

## Files and inference

- phase13.jsonl is in execution order and includes warm-ups and calibration runs. t is the monotonic origin. times gives client index, launch and completion times relative to t. rows gives scheduled and actual start, receipt and publisher acknowledgement in ms. plan records burst schedules, trace records effective limit changes, service.bg counts background messages and network.maxSlip is the maximum recorded proxy delay beyond dispatch target. The companion auth JSON records the positive and negative credential probes.
- trials.csv and calibration.csv separate scored and calibration observations. late, scheduled, over20 and over50 are counts out of 100 and therefore also percentages. scheduled starts from nominal release. Other delays start at actual publication. All stop at the later of subscriber receipt and publisher acknowledgement. ms is fleet rotation duration, avg is time-weighted occupancy, peak is peak concurrency and p95 is the nearest-rank 95th percentile. full averages the within-trial late share over all available messages. Additional messages may be observed through rotation and drain.
- summary.csv aggregates the five policies. pairs.csv gives predictive minus each comparator for every window. confirmatory.csv has the 16 primary estimates, nominal percentile limits and Bonferroni-adjusted two-sided percentile limits (quantiles 0.0015625 and 0.9984375). Effects in delay shares are percentage points. The primary estimand weights each of 40 windows equally. Resample 20 windows with replacement per wave, maintaining paired outcomes, over 100,000 iterations. The four settings are not independent sites. Familywise coverage is approximate. No event in the observed sample does not imply zero risk.
- contrasts.csv adds unadjusted descriptive bootstrap limits. Supplemental draws use seed 111398 and 10,000 replicates. matched and strict select pairs with absolute mean-concurrency gaps at most 0.15 and 0.05. Pfirst and Rfirst split by sequence. slip5 requires both proxy slips at most 5 ms. Filters on realized occupancy or timing can introduce selection bias. Phase 12 and Phase 13 differ in order design and workload draws and should not be pooled.

## Data credit

N. Helwig, E. Pignanelli and A. Schütze, Condition monitoring of hydraulic systems (2015), UCI Machine Learning Repository, https://doi.org/10.24432/C5CW21, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/. Selected PS1 through PS6 pressures are encoded as six big-endian float32 readings at nominal 100 Hz. Each source extract contains 500 samples. No endorsement is implied.
