# R2 physically scattered backing on standalone x86_64

**2 January 2027 · experimental PC SMP checkpoint.** Both the interpreter
and JIT held 40 MiB and 35 MiB of guest Fast RAM at once under native
fragmentation. They kept one host base, with measured physical breaks
within each append. The contiguous-donor R2 control started in the same
pressure profile and refused the 40 MiB request.

[Plan](PLAN.md) · [Reproduction](REPRODUCE.md) · [Source patch](scatter.patch) ·
[Raw evidence](raw/) · [R3 qualification design](../../../docs/r3-shared-guest-qualification.md)

## Fragmentation and pressure

Source AROS `d96306948f915be86de7628784408d8e57e6074c`, previous R2
checkpoint `9a51deb`, QEMU 8.2.2 TCG, two vCPUs and 768 MiB. The
fragmentation probe held every other native block while releasing the
rest. In the second profile it first held 24 MiB for the initial
guest arena and released it with the alternating blocks. All arms ran
the same probe and 68k HUNK in each profile.

| Profile | Native live pressure | Native largest before launch | Contiguous donor | Scatter backing |
| --- | ---: | ---: | --- | --- |
| Alternating 4 MiB holes | 364 MiB | 7,326,544 bytes | Both engines failed during context creation | Both engines passed |
| Same holes with room for bootstrap | 352 MiB | 29,360,144 bytes | Both engines started and refused the 40 MiB request | Both engines passed |
| Alternating 1.5 MiB holes | 370.5 MiB | 2,246,544–2,246,624 bytes | Outside this comparison | Both engines passed, with 41 runs for the 40 MiB allocation |
| Alternating 512 KiB holes | 371.5 MiB | 1,034,672 bytes | Outside this comparison | Both mapped the bootstrap span with 63 runs. Neither completed the workload. |

In the second profile, the 40 MiB request mapped 41,947,136 bytes
after adding the guest header and rounding to pages. It had 21 native runs and 20
physical breaks. Its first run ended at physical `0x11b578000` and
the next committed guest page was backed at `0x11ab78000`. The 35 MiB
request mapped 36,704,256 bytes over 18 runs and had 17 physical
breaks. The virtual sizes were 16,842,752 → 58,789,888 → 95,494,144 bytes,
then reversed on free, with base `0x204000000000` throughout.

The guest wrote and reread a marker on every page of the 40 MiB
allocation after a 700 MiB request failed. The failure was in backing
acquisition before map publication. The guest executed code at the
grown end, retained the Chip RAM marker and wrote four exact bytes
through the DOS thunk. The held native allocations retained their end
markers and native largest returned to its pre-guest value. The JIT
retired 71,768 instructions and translated 54 blocks in the successful
memory run. Kernel logs identify physical breaks and guest logs identify
functional outcomes independently.
[Contiguous interpreter](raw/contiguous-interpreter-bootstrap-serial.log.txt) ·
[Scatter interpreter](raw/scatter-interpreter-bootstrap-serial.log.txt) ·
[Scatter JIT](raw/scatter-jit-bootstrap-serial.log.txt)

The 1.5 MiB profile exercised smaller donor runs despite one native
hole exceeding 2 MiB. Both modes used 41 runs for the first append and
36 for the second, with exact bytes and full trim. In the 512 KiB
profile, the initial span mapped successfully in both modes. The
interpreter boot then ended with a native `__stdc_jmp2exit` alert.
The JIT reported insufficient memory before guest execution. Its
pinned code requests a 1 MiB executable buffer, larger than that
profile's observed largest native extent. Moira also creates private
C++ dispatch tables at startup. These observations establish distinct
engine-startup limits even when guest bootstrap can be backed. The
specific call that caused the interpreter alert remains unconfirmed.
[1.5 MiB interpreter](raw/scatter-interpreter-medium-serial.log.txt) ·
[1.5 MiB JIT](raw/scatter-jit-medium-serial.log.txt) ·
[512 KiB interpreter](raw/scatter-interpreter-fine-serial.log.txt) ·
[512 KiB JIT](raw/scatter-jit-fine-serial.log.txt)

At peak in the second profile the kernel logged 95,686,656 donor bytes
for 95,494,144 mapped bytes, plus 1,656 bytes for run and range records.
The per-run mapper preflight counted 48 new table pages (196,608 bytes
at 4 KiB each). These figures omit allocator rounding, transient page
table pools, guest heap bookkeeping and emulator/JIT memory. In the
pinned JIT source, page flags, code marks and one CPU's fast page state
require six array bytes per guest page at steady state. Resize can
temporarily hold the old and new arrays together. This is a source
accounting figure, with no measured peak charge implied.

The prototype reuses the A3.5 mapper and aligned-page allocator. An
append reserves every donor before mapping and publishes its enlarged
heap only after mapping succeeds. Refused backing is freed before return.
Mapping failure attempts to undo the mapped or partially mapped prefix.
If that unmap fails, the kernel keeps the donors quarantined. The
workload exercises exhaustion before mapping. It does not inject
partial map or unmap failure. Mapping and synchronizing per run is a
research implementation cost. No native throughput claim follows.

## Guest availability

The new `MEMF_TOTAL` value is the declared Fast capacity of the
experimental address profile, subtracting its fixed exclusions and
bootstrap stack. It no longer adds native total RAM. Plain Fast
`AvailMem()` sums free payload in already backed guest blocks after
headers. `MEMF_LARGEST` reports the largest backed guest payload.
Committed backing has already incurred its infrastructure costs. This
deliberately conservative report leaves prospective capacity unreported.
It is stable enough for the immediate single-guest check in this
fixture, and advisory if other participants mutate the space.

| Fast measurement | Scatter result in both modes, bytes |
| --- | ---: |
| Declared capacity | 2,144,784,384 |
| Backed free payload at the probe | 14,118,088 |
| Backed largest payload | 10,448,088 |
| Backed free with that block live | 3,670,000 |
| Backed largest after free | 10,448,088 |

The guest allocated the reported largest, wrote both endpoints and
returned it. The separate 40 MiB success shows why backed largest is
only a floor on what on-demand allocation can serve. R2 still needs
a prospective fit contract. Its inputs include the usable guest tail,
eligible native free runs and alignment, and budgets for donor records,
page tables and simultaneous JIT metadata versions. An aggregate native
free count or the largest native hole alone does not give that answer.
R2 must also prepare the engine's new bound before exposing an allocation
whose usability depends on that bound. The present implementation
refreshes JIT metadata on the following slice, which leaves an
additional failure path to qualify before treating growth as backable.
Future R3 participants must use the same shared budget and treat a
query as a snapshot, while allocations secure backing before publication.

## Recurring and first-run native costs

Michele identified `log.resource` as the source of the recurring
losses and is working on the correction. This is Michele's reported
finding. The independent native-only witness on the pinned runtime
charged 28,720 bytes at producer registration and 160 bytes per entry
for three short messages. The pinned source creates a provider pool
and retains entries. Its `logFinalise()` does not yet reclaim the
provider or pool. The witness corroborates the mechanism. It does not
attribute every byte in an emulated run to that resource.

| Fresh boot | Library open, bytes | JIT pre-open, bytes | First CPU/stack run, bytes | Next two runs, bytes |
| --- | ---: | ---: | ---: | ---: |
| Interpreter | 11,203,920 | — | 28,944 | 208, 208 |
| JIT | 11,203,904 | — | 174,192 | 576, 592 |
| JIT with explicit pre-open | 11,203,920 | 144,912 | 29,280 | 592, 576 |

These are measured reductions in native free bytes between samples.
The native JIT open moved 144,912 bytes ahead of the first guest run.
The remaining first-run JIT charge was then close to the interpreter's.
The native provider registration cost was likewise close to both
residuals. A per-allocation breakdown of the remaining difference and
the transient live JIT costs remains open. The pre-open arm also saw
a change in the largest native extent, which is a placement observation.
[Interpreter cold](raw/interpreter-cold-serial.log.txt) ·
[JIT cold](raw/jit-cold-serial.log.txt) ·
[JIT pre-open](raw/jit-cold-preopen-serial.log.txt) ·
[Native log witness](raw/interpreter-log-only-serial.log.txt)

## GNU Make and native FAT

The original-kernel fixture used the trace-instrumented emulator in
fixed-arena mode. It printed bounded paths and the native DOS process's
window pointer before every traced `Lock()`. The request with no
return was `Lock("include:", -2)`, with `pr_WindowPtr = NULL`.
The watchdog located the outstanding call at the same DOS vector.
The pinned native `GetDeviceProc()` sends a missing volume to
`ErrorReport()`. With only this traced Lock path set temporarily to
`pr_WindowPtr = -1`, Make returned 0 and wrote the exact expected two
bytes. The trace supports the invisible-requester explanation. No
requester was visually observed in the headless VM.
[Path trace](raw/make-watchdog-serial.log.txt) ·
[Requester-suppression control](raw/make-suppress-serial.log.txt)

Providing an empty `INCLUDE:` assign in the private fixture reproduced
the successful continuation with requesters enabled. Both the fixed
arena and scatter prototype finished the Make workload and produced
the exact two bytes in the interpreter and JIT. The two JIT runs each
retired 559,762 instructions and translated 3,743 blocks.
[Fixed JIT](raw/original-jit-make-assign-serial.log.txt) ·
[Scatter JIT](raw/scatter-jit-make-assign-serial.log.txt)

On the FAT fixture, native `OpenFromLock()` returns 209
(`ERROR_ACTION_NOT_KNOWN`) for the input file. RAM: supports the same
operation. This is a limitation of the native FAT handler exercised by
this fixture, independent of the elastic-memory proposal. The Make
comparison deliberately uses RAM-backed input in both arms.

## Experimental scope

The remaining interpreter and JIT gates include prospective availability,
broader fragmentation and metadata exhaustion, stable access across a
secondary guest extent, and concurrent sharing. Keep the experimental
kernel adapter and measurements available for Kalamatee's evaluation.
The [R3 plan](../../../docs/r3-shared-guest-qualification.md) retains an
independent default space and defines explicit sharing, per-context
execution state, common map publication, and ownership after exit.
