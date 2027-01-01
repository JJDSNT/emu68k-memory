# Native evidence schema

Numbered JSONs use `a2-command-v1`: UTC start, exact argv, cwd, timeout,
exit status, elapsed_ns, stdout/stderr. `$HOME` replaces the literal home path;
no result lines are discarded. Build logs retain original emitted whitespace.
Number gaps are short-circuited commands that never executed, not missing runs.
Missing observations are NA, not zeros or inferred successes.

Boot manifests identify raw/compressed modules, configurations, probe files,
runner hashes and volume inputs. Lifecycle JSON distinguishes transport exit
from independent completion markers. Serial text retains native boot and probe
output; local line endings are normalized by Python text decoding. Native memory
bytes and ReadEClock ticks are explicit; no host RSS estimate is substituted.

raw038 timed out without markers. raw039 prepares one isolated existing volume.
raw040 reaches both allocator lifetimes and unchanged smpmmap completion, then
hits the300s VM bound. Mapping budget counters and page-table costs are NA.
All hashes, input changes, preparation failures and provenance caveats remain
visible. See RESULTS and EXISTING-IMAGES before interpreting a PASS.
