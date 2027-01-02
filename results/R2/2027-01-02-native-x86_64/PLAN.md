# R2.1 and R2.2 integrated x86_64 experiment

Pin the original AROS tree at d96306948f915be86de7628784408d8e57e6074c
and preserve the accepted project checkpoint 9c1636619e8564fd68cf84cc5948485b15a9ddee.
Reuse the owned x86_64 PC SMP build, immutable FAT and boot inputs, and the
A3.5 research overlay. Qualify the native module and C++ link before
interpreting runtime results. Freeze the original module before editing.
Record engine availability and actual translated execution separately.

1. Compare original interpreter, original JIT, elastic interpreter and
   elastic JIT against the same controlled 68k hunk and available licensed
   real applications. Native reference observations establish host resource
   and allocator behavior. Record early native charge, sustained and peak
   demand, max proven allocation, after-free and after-exit counters, and
   intervals/fragmentation under bounded competing native allocations.
2. Keep Chip RAM and special ranges compatible and publish Fast RAM on
   demand. Hold stable guest and native addresses. Experiment with
   same-bias contiguous extensions first, then evaluate cases that need
   secondary translation. Do not advertise resources just from the nominal
   address span or approximate availability as a guarantee. Exercise
   AllocMem, AllocVec, FreeMem, FreeVec and AvailMem classes separately.
3. Audit retained native pointers, hunk relocation, stack, map consumers,
   and engine exits. For JIT, prefer stable-base native addressing and
   publish mutable bounds at a documented safe boundary. Compare global
   invalidation versus preservation of blocks without changed dependencies.
4. Measure timing in repeated standalone TCG boots. Record unsupported
   gates and unattributed variance explicitly. Functional success in one
   execution mode never substitutes for qualification in the other.

One owned incremental PC build, only the kernel/emulator/JIT targets needed
for this scope, and fresh disk overlays in a single VM at a time. No A4,
R3, SDK promotion or upstream PR. Preserve failed runs and earlier evidence.

## Recovering the native fixture

Keep the original kernel, boot packages and emulator binaries pinned. Add
the missing runtime libraries to a new staged FAT fixture, using only
modules built from the same PC SMP build at the pinned source revision.
Record file hashes and use the same library set for both arms. Verify the
original module opens at the required component versions and executes the
original guest fixtures before repeating the four-arm comparison. Preserve
the initial failed fixtures and diagnostic boot as separate evidence.

After the ordinary comparison, repeat the CPU/stack and memory hunks with
full tracing in all four arms using the same library inputs. Require a
positive translated block and retired instruction count in each JIT arm.
Keep traced runs separate from timing samples.

## Released Amiga application workloads

Use two GPL-licensed HUNK executables with the same immutable inputs in
all four arms. Pin the application binary and its source repository
revision. Record return codes, per-run native free and largest counters,
and the JIT's published statistics separately from the functional check.

- GNU Make for Amiga evaluates an original makefile with a phony target
  and writes the result of sorting and counting unique words. Require
  exit 0 and the exact two bytes `2\n`.
- GNU Texinfo's makeinfo converts a short original Texinfo document.
  Require exit 0 and the expected paragraph in the generated Info file.

The selected runs exercise startup, hunk relocation, argument passing,
and file I/O of existing applications. Neither application invokes
external tools or supplies the evidence for large guest allocations.

If the direct library path stalls, try the usual DOS `LoadSeg()` and
`RunCommand()` path with one application per boot. Give each of these
boots 45 seconds from VM start. A stalled application must leave the
other application's attempted run independent.

If an application reports a missing input at an absolute DOS path,
repeat with the same staged bytes and a native current directory
containing both the program and its input. Use relative arguments and
write the output in the private disk overlay. Verify both modes against
the original and elastic arms.

If the relative argument also fails in the original interpreter, open
the file natively in the same process and enable the interpreter's
existing DOS-call trace for one diagnostic repeat. Attribute a missing
operation only when the trace identifies it.

The trace identified `OpenFromLock()` as the first failing operation
after a successful lock and examine. Compare the same operation natively
on the FAT input and on a byte-identical copy in RAM:. If RAM: provides
the operation, repeat the applications with the original binary and
RAM-backed inputs. Keep the initial FAT attempts as compatibility evidence
for that configuration.

If Make also stalls on RAM:, repeat the original interpreter once with
its call-ring watchdog enabled. Allow up to 90 seconds for that boot so
the watchdog can report either a blocked call or continued execution.

## Backable largest-block boundary

Use the repaired fixture, the same four arms and the same 192 MiB of
native pressure as the main comparison. In a fresh guest, record Fast
free, total and largest bytes. Immediately request exactly the advertised
largest Fast block using `AllocMem(MEMF_FAST)`. Require that the block
is writable at both ends and can be returned. Repeat the query after the
free and report a refusal as a result, even if a lower request succeeds.
Also record the count while the allocation is live, and the surrounding
native free and largest counters. This runs with one guest and no
concurrent native allocations. It checks a particular reported size and
does not establish a bound for arbitrary fragmentation.

If the published size is refused, repeat the candidate test with a
separate kernel that logs the native phase that failed. Keep the original
candidate kernel and fixtures frozen. The diagnostic must preserve the
allocator decisions and the guest pressure workload, and distinguish
failure to allocate the donor from failure to map it.

If the donor allocation is the refusing layer, test a single guest
fallback targeted at the next lower TLSF search-class boundary. In the
two original diagnostic attempts, the largest native hole was between
293,601,280 and 301,989,888 bytes. Use 293,597,176 guest bytes, which
adds an 8-byte guest header and a 4 KiB donor alignment allowance to
request exactly 293,601,280 bytes. Compare with both elastic diagnostic
arms under the same pressure. A success checks this size and does not
make it a general availability bound.
