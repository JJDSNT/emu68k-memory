# Timing amendment — frozen after baseline pilot

2026-12-31 UTC. Five baseline boots (`timing-pilot-0` through `4`, command
captures 008–012) completed before this amendment. No candidate timing has run.
The candidate timing binary was built with the baseline, but not executed.

The supported hostlib CLOCK_MONOTONIC clock has nominal 1 ns resolution;
observed positive steps are approximately 98–100 ns, no backward reads, many
equal reads. A 20,000-read pilot costs about 0.36–0.52 ms including the loop.
The AROS 200 Hz EClock/GetUpTime path is too coarse for these phases. Host clock
reads are measurement only, not qualification of a host memory API.

Use 30 pairs of independent hosted boots, one VM at a time, AB on even pairs,
BA on odd pairs. No RSS observer, concurrent compilation, changed workloads or
outlier removal during this series. Within each boot run minimal, CPU sum and
20,000 native IoErr calls in that order, three new contexts per workload.
Keep the first cold create visible, but use the median of all three contexts
as the prespecified boot statistic; no timing sample is discarded.

Primary phases per workload: create, hunk load, original setup/postprocessing
excluding Execute, original Execute, teardown. Execute includes its original
engine setup, not just the instruction loop. Service Execute includes guest
loop and interpreter as well as native calls, and does not isolate a universal
per-transition latency. Loading is only about 2.5–5 us (roughly 25–50 observed
clock quanta); retain that limitation even with repeated boots.

Estimate candidate/baseline as exp(mean(log(paired boot medians ratio))).
Report a two-sided 95% percentile interval from 10,000 paired bootstrap
resamples, Python random seed 20261231. Gates are pointwise, not simultaneous
family-wide guarantees. PASS if upper bound <= 1 + margin; FAIL if lower bound
> 1 + margin; otherwise INCONCLUSIVE. Research noninferiority margins: 10% for
Execute and setup; 20% for create, load and teardown. These are research gates,
not an upstream performance policy. Pilot CV across boot medians ranged
2.2–5.2% for Execute/setup, 5.0–12.1% for create, 7.9–16.3% for load and
3.0–8.3% for teardown; broader short-phase margins reflect that variability.
Report first minimal create separately as descriptive cold behavior.

Retain every run/failure. Stop dependent comparisons on functional failure,
clock reversal/error or incomplete boot; record missing pairs as NA and leave
performance unqualified instead of substituting a successful rerun. Actual
placement is counted independently, never inferred from the arm. Source,
binary/stage hashes, provision and exact commands remain in run manifests.
No extrapolation to JIT, another OS/SDK, application or architecture.
