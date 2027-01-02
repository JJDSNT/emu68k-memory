# R2 native x86_64 integration

**2 January 2027 · partial native qualification.** After restoring the
fixture's missing libraries, both elastic arms completed a guest workload
that the 32 MiB arena refused. The guest held 40 MiB from `AllocMem()`
and 35 MiB from `AllocVec()` together. Each elastic context kept its base
address, released both extensions and preserved the live Chip RAM marker.

[Plan](PLAN.md) · [Reproduction](REPRODUCE.md) · [Raw evidence](raw/) ·
[Experimental source snapshot](pc-r2.patch)

## Controls and initial runs

The pinned AROS source is `d96306948f915be86de7628784408d8e57e6074c`.
The test uses standalone PC SMP on QEMU 8.2.2 TCG with two CPUs, 768 MiB,
and a fresh disk COW per boot on the WSL2 host (Linux 6.18.58.1).
The candidate uses the private research
kernel and candidate emulator/JIT. The original boots use the frozen PC
kernel. The earlier hosted module and explicit candidate relink appear
only in the paired load diagnostics.

| Attempt | Boots | Observed outcome |
| --- | ---: | --- |
| Native original emulator, interpreter and JIT requested | 2 | Both stop at `library-unavailable`. |
| Native original emulator with dependency/load logging | 1 | The C runtime libraries and `m68kjit.library` open, and explicit `LoadSeg()` succeeds. Emulator open still fails. |
| Hosted original and explicitly relinked native candidate, each with interpreter and JIT requested | 4 | All four stop at `library-unavailable`. |
| Native original with versioned dependency probe | 1 | Exec 51 meets the minimum of 50. Eleven required libraries open, while nine are unavailable. |

The selected engine remained a request in all eight boots. A nonzero
`LoadSeg()` result in an earlier diagnostic establishes that DOS could
load the file. Opening the library also requires its initialization to
succeed. The first initial failures and the later checks are preserved
with separate manifests and serial logs. [Raw evidence](raw/)

## Runtime dependency diagnosis

The native rebuilt original exports an `__LIBS_LIST__` whose entries
identify the required libraries and minimum versions. At the pinned
revision, `_set_libinit()` opens these libraries before the module
initializers. `_set_open_libraries_list()` returns failure on an
unavailable required dependency. The native probe checked the versions
in initialization order. The first unavailable entry was
`commodities.library` (minimum 36). The other unavailable entries were
`diskfont.library`, `asl.library`, `datatypes.library`,
`cybergraphics.library`, `workbench.library`, `icon.library`,
`iffparse.library` and `locale.library`. These libraries were absent
from the staged FAT library directory.
[Original dependency audit](raw/original-autoinit-dependencies.txt) ·
[Native version checks](raw/required-libraries-original-1-serial.log.txt)

## Comparison with the repaired native fixture

Both arms received identical runtime libraries built from the pinned PC
SMP source. The runtime set includes the nine missing libraries and ASL's
`coolimages.library` dependency. The original emulator and JIT binaries
are the same as in the first native runs. The candidate uses the normal
native module build. The fixture manifests record the exact binaries.
[Original](raw/original-fixture-native-runtime.json) ·
[Candidate](raw/experimental-fixture-native-runtime.json)

| Workload | Original, both modes | Elastic, both modes |
| --- | --- | --- |
| CPU and stack | Expected return 2147450880 | Expected return 2147450880 |
| 40 MiB allocation and 35 MiB vector, four runs per boot | 24/24 expected refusals at 40 MiB, guest return 7 | 24/24 complete both allocations, guest return 42 and four exact file bytes |
| Same memory workload with 192 MiB held natively | 6/6 expected refusals, guest return 7 | 6/6 complete both allocations, guest return 42 and four exact file bytes |
| Existing file I/O fixture | Guest return 42 | Guest return 42 |

Each elastic memory run went from 16,842,752 mapped bytes to 58,789,888
and then to 95,494,144. It followed the same sizes in reverse on the
two frees, keeping the logged base at `0x204000000000`. The guest checked
cleared allocation endpoints, called a two-instruction routine written at
the end of the 40 MiB allocation, wrote through a native DOS thunk using
the vector, and checked a live Chip RAM value before and after the frees.
The OS's largest native extent was equal immediately before and after
each guest run. Free-byte counts still showed small per-call deficits
and a larger first-call deficit in both original and elastic arms.
The before/after process counters include runtime, file I/O and logging.
They do not isolate exact backing recovery. Mapped sizes are virtual
payload bytes. Physical charges for donors, page tables and JIT metadata
need separate sampling. Warm per-call deficits were 208–224 bytes in
both interpreter arms and 576–608 bytes in both JIT arms. First-call
deficits were 28,912–28,928 and 174,080–174,192 bytes respectively.

## Actual engine execution and timing

Separate boots read statistics from the AROS log resource after each
probe. The initial attempt to enable serial tracing with
`M68KEMU_TRACE=on` produced no engine statistics through `RunFile()`.
The log-resource probe captured interpreter selection in both
interpreter arms. Both JIT arms reported 131,078 retired instructions
and four translated blocks on the CPU/stack loop. On the memory workload
the original JIT retired 30 instructions and translated 18 blocks before
the fixed-size refusal. The elastic JIT retired 80 instructions and
translated 47 blocks during the full workload, with five invalidations
and one code reset. That run used a single stable base. The report does
not isolate per-block cache retention across a particular resize.
[Engine logs](raw/) · [Measurements](measurements.json)

ReadEClock end-to-end milliseconds are summarized as median (min–max)
across three fresh boots per arm. The memory column uses the median of
three untraced repetitions in each boot. The native fixture and workload
order were fixed for each boot. Independent engine-log boots are
excluded.

| Arm | CPU/stack | Memory | Memory under pressure | File |
| --- | ---: | ---: | ---: | ---: |
| Original interpreter | 564.1 (518.5–595.2) | 263.4 (251.5–264.6) | 268.4 (266.7–270.4) | 272.6 (267.2–283.7) |
| Original JIT | 512.1 (496.6–527.6) | 268.5 (261.7–336.2) | 270.7 (266.5–287.5) | 264.8 (260.4–277.2) |
| Elastic interpreter | 455.2 (427.5–475.3) | 406.8 (363.6–500.4) | 461.3 (423.5–548.3) | 170.8 (157.3–172.2) |
| Elastic JIT | 384.2 (370.8–384.9) | 381.2 (380.2–384.9) | 433.4 (425.6–456.9) | 153.4 (151.9–163.1) |

The original memory workload exits at its first large allocation. The
elastic workload performs both allocations, executes guest code, writes
the file and frees both blocks. CPU/stack and file run end to end in each
arm, including emulator startup and teardown. These timings use TCG and
cannot isolate native execution, allocator or translator costs.

## Existing Amiga applications

In the direct `RunFile()` attempt, all four boots reached the native
runner and then timed out at 90 seconds without a GNU Make return or
output marker. The original also stalled in both execution modes.
The probe invoked makeinfo second, behind the blocking call, so this
attempt supplies no makeinfo result. The runner preserves the direct
attempts separately from the DOS-path comparison.
[Direct attempt inputs](raw/original-fixture-applications.json) ·
[Application provenance and test inputs](REPRODUCE.md#existing-68k-applications)

Through DOS `LoadSeg()` and `RunCommand()`, makeinfo loaded and
executed in all four arms. Each returned 2 and produced no file at the
expected output path. Both JIT arms retired 22,437 instructions and
translated 758 blocks, with 361 additional interpreted instructions.
This demonstrates execution of an existing 68k application through
both engines. Capturing stderr showed a file-not-found error for the
staged input. Changing to the native input directory and using relative
arguments reproduced the error in all four arms, including the original.
The input was present in the FAT image. The failing step inside the
application's file handling remains undetermined. The GNU Make runs
through DOS also timed out in all four arms, after `LoadSeg()` succeeded.
[DOS makeinfo](raw/dos-makeinfo-original-jit-1-serial.log.txt) ·
[Relative path failure](raw/relative-makeinfo-experimental-jit-1-serial.log.txt) ·
[Staged input](raw/relative-makeinfo-input-fat.txt) ·
[DOS Make](raw/dos-make-original-interpreter-1-serial.log.txt)

The original interpreter's DOS call trace localized the makeinfo
failure. From the same process, native `Open()` opened the staged input.
The application obtained a guest lock and successfully examined the
file. The generated DOS thunk for `OpenFromLock()` (LVO −378) then
returned zero. The direct native call independently failed on the FAT
lock with `ERROR_ACTION_NOT_KNOWN` (209) and succeeded with the same bytes
in RAM:. This establishes the native FAT fixture limitation.
[Original interpreter trace](raw/trace-makeinfo-original-interpreter-1-serial.log.txt) ·
[Native FAT/RAM comparison](raw/makeinfo-ram-original-interpreter-1-serial.log.txt)

With the input copied byte for byte to RAM:, makeinfo returned 0 and
produced a 232-byte Info file containing the expected paragraph in all
four arms. On this complete workload the original and elastic JIT each
retired 87,421 instructions and translated 1,413 blocks, with another
442 interpreted instructions. The test qualifies this conversion on
RAM:. The FAT attempt remains a distinct negative result.
[Original JIT conversion](raw/makeinfo-ram-original-jit-1-serial.log.txt) ·
[Elastic JIT conversion](raw/makeinfo-ram-experimental-jit-1-serial.log.txt)

Moving the GNU Make input to RAM: confirmed that native
`OpenFromLock()` worked there. All four GNU Make boots still timed out
after a successful `LoadSeg()` and before the application returned.
Across the direct, DOS FAT, and DOS RAM: paths there were 12 such
timeouts. This remains a compatibility blocker independent of the
makeinfo conversion. The original interpreter's watchdog localized
the RAM: stall to DOS `Lock()` (LVO −84), after 67 recorded calls.
The diagnostic did not capture the path passed to the outstanding
`Lock()`.
[Original RAM: Make run](raw/make-ram-original-interpreter-1-serial.log.txt) ·
[Elastic RAM: Make run](raw/make-ram-experimental-jit-1-serial.log.txt) ·
[Original interpreter watchdog](raw/make-watchdog-original-interpreter-1-serial.log.txt)

The evidence covers contiguous same-base growth with a single guest and
the built-in Chip RAM mapping. It leaves chipset-specific integration,
precise availability bounds under fragmentation, non-adjacent segments,
concurrent use, reuse after failed growth and broader application
compatibility open. The named CPU and file workloads are original test
fixtures.

## Fast availability under native pressure

One fresh boot per arm held 48 native blocks of 4 MiB. Each guest queried
Fast memory and requested exactly the reported largest block before
performing any other allocation. Each probe returned a 32-byte report
to the host.

| Arm | Fast free (bytes) | Fast largest (bytes) | Fast total (bytes) | Allocate advertised largest |
| --- | ---: | ---: | ---: | --- |
| Original interpreter | 30,829,792 | 16,711,672 | 30,867,456 | Success, wrote both endpoints and freed |
| Original JIT | 30,829,792 | 16,711,672 | 30,867,456 | Success, wrote both endpoints and freed |
| Elastic interpreter | 571,616,480 | 294,776,824 | 813,477,888 | Refused, 1 MiB fallback succeeded |
| Elastic JIT | 569,883,872 | 293,662,712 | 813,477,888 | Refused, 1 MiB fallback succeeded |

The native largest counter returned to its starting value in all four
boots. Both elastic arms reported the same largest value after refusing
the request and freeing the small fallback. Before creating either
elastic guest, Exec had about 579.4 million free bytes while those guests
advertised 813.5 million Fast total bytes. The result exposes the gap
between reported capacity and backable capacity in this candidate.
[Availability boot evidence](raw/)

On a diagnostic-only kernel the refusal occurred while allocating the
contiguous native donor, before mapping. The interpreter requested
294,780,928 bytes with a reported largest native hole of 294,784,688.
The JIT requested 293,666,816 bytes with a reported hole of 293,670,560.
The pinned TLSF size-class lookup rounds both donor requests up to the
301,989,888-byte search boundary, above the available hole. These class
sizes are calculated from the source. The donor requests and largest
counters were measured in the guest's native environment.
[Interpreter diagnostic](raw/availability-diagnostic-experimental-interpreter-1-serial.log.txt) ·
[JIT diagnostic](raw/availability-diagnostic-experimental-jit-1-serial.log.txt)

At the next lower class boundary, both modes allocated and freed
293,597,176 guest bytes (about 280 MiB) under the same 192 MiB pressure.
This requested a 293,601,280-byte native donor after headers and
alignment allowance. In both boots the advertised size was still
refused first. The fallback grew the mapped span from 16,842,752 to
310,439,936 bytes, trimmed back to the starting size and recovered the
starting guest largest counter. This single boundary witness
corroborates the size-class diagnosis. It leaves the reporting policy
for live heap fragmentation and native metadata costs open.
[Interpreter boundary run](raw/availability-class-boundary-experimental-interpreter-1-serial.log.txt) ·
[JIT boundary run](raw/availability-class-boundary-experimental-jit-1-serial.log.txt)

## Source audit and remaining contracts

- The extension path needs a physically contiguous native donor for each
  append. Its current Fast availability calculation deducts an alignment
  page before reporting the potential append. The source still lacks a
  complete budget for donor-side records, mapper tables and JIT metadata.
  The `MEMF_TOTAL` branch asks native Exec for total memory, which may
  include bytes occupied by other tasks and bytes already counted in
  the guest's mapped capacity.
- The JIT growth path keeps previously translated blocks when the base
  and special ranges match. It allocates replacement page metadata
  before publishing the new bounds between slices. Shrink invalidates
  the released guest range and takes the reset path on the subsequent
  map update. The experiment does not cover two active CPUs sharing a
  guest address space or a JIT metadata allocation failure after growth.
- The private kernel adapter releases donors by walking 2 MiB spans.
  Its record is retired only after the whole unmap succeeds. If an
  unmap fails after earlier spans succeeded, the code has no rollback
  for those earlier spans. This is an untested partial-failure case in
  the research prototype.

[Pinned experimental patch](pc-r2.patch)

The cumulative prototype patch adds 850 lines and removes 64 across
15 source files relative to the pinned upstream AROS tree. This includes
the inherited A3 fixture. The emulator and JIT portion changes seven
files. The allocator diagnostic is a separate patch and does not
change allocation policy.

The retained comparison starts from the `native-runtime` fixture set.
R2 remains open at the allocator reporting contract. The reproducible
boundary for the next change is an immediate allocation at the advertised
size under the same held native allocations. The demonstrated lower
class fit provides a control for that change. The Make watchdog trace
records the application blocker independently.
