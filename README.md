# MQTT certificate rotation in operational technology

Replication code for **Post-Quantum Certificate Rotation in Operational Technology: Impact on Persistent MQTT Telemetry and Admission Control**.

Four experiments include 1,984 scored fleet rotations and 144 no-rotation controls. In each rotation 96 clients replace certificates while an independent stream continues to publish pressure samples. The newest experiment equalizes the assigned limit budget and measures the remaining variation in realized occupancy. Its no-rotation control isolates background load. The controller under this budget differs from the unrestricted warning rule used earlier.

The experiments use Eclipse Mosquitto on loopback, emulated link and broker workloads, and pressure samples from the UCI hydraulic systems dataset. The broker and issuer retain classical signatures.

## Reproduce the results offline

Use Python 3.13 with NumPy and Node.js 24.24.0. Run from the repository root after installing the dependencies.

    python -m pip install -r requirements.txt
    python verify.py

The verifier checks the archive manifests, copies each study to a temporary folder, replays admission decisions, runs the original analyses and available raw-log audits, and compares the regenerated result files with the archived values. No broker or test credentials are needed for replay. Keep assertions enabled. Git preserves the recorded file bytes for checksum verification.

## Find a result

The counts below exclude warm-ups and calibrations. The directory numbers preserve the original file paths used by the scripts. Use the study names below to match the manuscript.

| Study | Scored rotations | Main files | Manuscript |
| --- | ---: | --- | --- |
| [Counterbalanced crossover](phase12/) | 384 | contrasts.csv | Table 4 and Fig. 2 |
| [Held-out validation](phase13/) | 800 | confirmatory.csv | Table 4 and Fig. 2 |
| [Factorial migration experiment](phase14/) | 512 | primary.csv, summary.csv, contrasts.csv | Tables 5–7 and Figs. 1, 3–6 |
| [Equal admission budgets](phase15/) | 288 plus 144 controls | primary.csv, matching.csv, summary.csv | Tables 8–9 and Fig. 7 |

In each folder, experiment.cjs runs the workload, controller.cjs implements fixed admission, ablated.cjs implements the warning rule, proxy.cjs emulates the link, probe.c instruments the broker, and analyze.py computes the estimates. See the individual README files for the controller variants, schedules, calibration and fresh collection instructions. The JSONL records include warm-ups and, where applicable, calibration runs. Do not count every record as a scored rotation.

The budget scheduler is in [budget.cjs](phase15/budget.cjs). The original occupancy-calibrated comparator is in random.cjs in the crossover and validation folders. The equal-budget study uses a different randomized comparator. See [study design](phase15/design.txt) for the exact matching rules. Protocol labels in the code are mapped to manuscript labels in the [study README](phase15/README.md).

## Sensitivity and figures

Run python sensitivity.py from the root to regenerate sensitivity.csv. The exploratory endpoint and window checks use 50,000 paired bootstrap draws within wave and nominal 95% limits. The 60–350 ms interval was selected after examining the rotation times. The script asserts that the scheduled releases fall within every fixed-two rotation. Run python plots.py in phase15 for Figs. 6 and 7. These two figures are also available as [Sensitivity.png](phase15/Sensitivity.png) and [Occupancy.png](phase15/Occupancy.png).


From phase14, run the following commands on Windows with Arial fonts. The charts script reads the first three study folders. The original SHA256SUMS.txt files cover the archived studies. Additional manuscript charts and this verifier were added later. Use a separate working copy for figure regeneration.

    python flow.py
    python effects.py
    python charts.py

The four rotating profiles combine ECDSA P-256 or ML-DSA-44 with X25519 or X25519MLKEM768. A and B use ECDSA. C and D use ML-DSA. B and D use hybrid exchange. Validation.csv gives nominal intervals for the plot. The adjusted decision intervals are in phase13/confirmatory.csv. Thresholds.csv contains nested exceedance counts. Tradeoff.csv reports extra rotation time and the reduction in late share relative to fixed concurrency two.

## Scope and data attribution

These are single-host experiments under synthetic stress. The timing thresholds are exploratory and do not establish industrial safety limits. The scripts for fresh collection require a separate Windows x64 lab folder and download dependencies. No private keys or broker binaries are included.

N. Helwig, E. Pignanelli and A. Schütze, [Condition monitoring of hydraulic systems](https://doi.org/10.24432/C5CW21), UCI Machine Learning Repository, 2015. The pressure extracts adapt channels PS1–PS6 as six 32-bit readings at 100 Hz under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The dataset license applies to the source data. No separate software license has been selected.
