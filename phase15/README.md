# Equal time at each admission limit

This study tests whether the timing of a shared admission budget matters. It uses a real Mosquitto broker on a single Windows host with controlled broker and network shocks. See design.txt for the locally frozen protocol and inputs.json for the pre-collection hashes. The local smoke test and binaries are excluded. No credentials are distributed.

## Design

- 72 new UCI pressure cycles, two stress families and two waves. Both client signatures use X25519 and the same cycles. There are 36 windows per signature and stress combination. Reusing schedules across signatures does not create new independent workloads.
- W in the paper is P in the CSV files (predictive). U is R (random). Z holds all clients connected. Each wave and setting repeats each of the six orders three times. The eight warm-ups have block zero. The logger uses a numeric cap of zero for Z, two for warm-ups and string labels for the active policies.
- The initial slot is four for both policies. Each schedule contains 22, 12, 4 and 2 slots at limits 1 through 4, respectively, including the first slot. The 20 ms slots provide a common nominal capacity of 1320 client-ms in 800 ms. The tail limit is one. Each grid row records the slot target, assigned limit, processing timestamp and requested warning limit. When the fleet finishes early, the unused grid is completed for bookkeeping. No decision after the final launch changes an admission. Dispatch delays and non-preemption can change actual service.
- budget.cjs implements both allocations. The original warning state in ablated.cjs generates requests independently of the quota. The nearest remaining limit wins, with ties resolved downward. The random scheduler samples from the same remaining multiset using a seeded shuffle without replacement. The fixed controller in controller.cjs handles the fixed warm-up. The launch loop checks on feedback, completions and a periodic timer.
- Strict realized pairs have identical observed peaks, absolute mean occupancy gap at most 0.05 and total variation distance at most 0.05 across the proportions of time with zero to four pending activations. This is a tolerance criterion, not exact trajectory equality. The subset is descriptive. All pairs contribute to the primary estimates.

## Replay

Run node replay.cjs, python analyze.py and python audit.py here, in that order, with assertions enabled. The root verifier runs them in a temporary directory. The replay verifies recorded feedback against timestamps and reconstructs the budget and warning traces. The audit reconstructs time-weighted occupancy independently by enumerating intervals between launches and completions. To render figures, run python plots.py here with Pillow and Arial fonts installed. It also reads ../sensitivity.csv.

- trials.csv gives the trial-level data. Timing is in milliseconds. Delay shares are percentages of the first 100 samples. The composite endpoint uses the later of subscriber receipt and publisher PUBACK. The subscriber-only endpoint ignores PUBACK. The scheduled endpoint includes publication jitter. The primary threshold is strictly greater than 10 ms. h0 through h4 are time fractions over first launch to last completion. The number of slot decisions recorded by the last launch is a diagnostic. final_cap_delay measures time from the end of the 800 ms budget until the last launch, floored at zero.
- pairs.csv contains warning minus randomized differences, achieved match measures and contrasts against the no-rotation control. primary.csv contains eight adjusted intervals using paired percentile resampling within wave. matching.csv summarizes achieved matching and secondary outcomes. summary.csv gives absolute policy means. A blank duration or occupancy for Z is intentional.
- The input archive is the UCI Condition monitoring of hydraulic systems dataset, N. Helwig, E. Pignanelli and A. Schütze (2015), https://doi.org/10.24432/C5CW21, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/. The extract uses 500 consecutive observations of channels PS1 to PS6 per cycle, encoded as six big-endian floats per sample. The added workload shocks are synthetic.

## Fresh collection

Use a separate, empty Windows x64 lab directory. Copy the CJS files, probe.c, setup.ps1, run.py, design.txt, excluded.json, plan.json, source.json, provenance.json, extract.py, generate.py, analyze.py and audit.py. The supplied source.json and plan.json are sufficient. Optional re-extraction expects the original UCI archive at ../phase8/hydraulic.zip with the digest in provenance.json. Do not copy prior outputs, inputs.json, or JSONL files into a new collection directory.

Run setup.ps1, python generate.py and python run.py. The setup downloads pinned dependencies and builds a broker instrumentation plugin. The reported study reused the same existing Mosquitto 2.1.4 installation and plugin build as the validation experiment. The broker runs on loopback. Run node replay.cjs, python analyze.py and python audit.py after collection. Timing values will vary across sessions and machines. Only archived replay is expected to reproduce the reported estimates exactly.


## Flat summary

Run python supplement.py after analysis to combine the absolute outcomes, warning minus randomized contrasts and realized matching diagnostics in study-summary.csv. The adjusted limits are two-sided 99.375% percentile intervals. Share differences are percentage points and time differences are milliseconds. The descriptive strict subset is not used for these intervals.
