# Clipboard diagnosis, demand and existing native views

## Native service first; guest failure retained

Each arm boots independently and starts with five native unit-1 clipboard
transactions, then five guest DoIO and five guest SendIO/WaitIO transactions.
Unit 0, the user's conventional clipboard, is never used. The IFF payload is
original text in a 40-byte FORM/FTXT/CHRS envelope. Native read/drain returned
the expected counts and all 40 bytes matched, 5/5 per arm. The first native
transaction retained 20,992 bytes; later four retained zero. This is a first-use
service/observer delta, not proven to be a leak or attributable to the arena.

All guest transactions fail at READ after successful OpenDevice, 40-byte
WRITE and UPDATE, in both arms. READ reports status 0/error 0 but actual 0,
where 40 was required. Guest comparisons were not performed: bytes_checked=0,
equivalent=0 is **not** an equality result. Native records show clipID changing
0→positive→−1→positive→−1 across write/update/read/drain; guest records retain
zero clipID and offset. This isolates operation and protocol-state divergence,
not an address-placement regression.

[Baseline operations](raw/clipboard-baseline-guest.txt), [candidate operations](raw/clipboard-candidate-guest.txt),
[fixture generator](scripts/make_clipboard_guests.py), [native controller](scripts/clipboard.c).
Native IOStdReq and IOClipReq both measure 96 bytes on this ABI; the size
requirement alone does not explain this observed failure.

The selected bridge's `known_devices` assigns clipboard DEV_STD. Its `io_in`
copies command/flags, length, buffer and offset, but no clipboard transaction
ID. Its generic `m68k_ioreq_out` copies actual/error/flags, not updated offset
or clipID. Clipboard's native UPDATE invalidates clipID (−1); READ starts a
new transaction when clipID is zero, and otherwise compares it to the current
read ID. Therefore the guest's explicit reset before READ does not reach the
native twin. This source path explains the observed zero-byte read and
establishes a missing clipboard state-translation contract in this selected
module. It is not a complete clipboard compatibility audit or qualification of
another revision. [Source lines and blob identities](raw/021-source-evidence.json):
`rom/m68kemu/m68kemu_devices.c:75–89,143–185,230–239`,
`workbench/devs/clipboard/clipboard.c:550,612–638,1179,1225`.
The devices source differs from the image revision, but the tested module and
linked observers are the deliberately selected d96306948f module in both arms.
The native service comes from the qualified image; its audited source matches.

A1's failure branch returns before CloseDevice/DeleteIORequest/DeleteMsgPort,
with observed five signal warnings and 208 bytes per attempt retained. A2
changes only original research fixtures to log state and clean up on failures;
it also separates sync and async operations. All ten guest lifetimes per arm
now return zero native delta after release, including failures. This proves
cleanup for this fixture, not a silent repair of the bridge. A1 files/verdicts
remain intact. No m68kemu/device/other-repository source was changed.

## Demand provenance and measurement scope

The four original 68000 workload classes are utility (4096-byte allocation,
pattern transform, native DOS write/read/close/delete), 256 KiB transform,
4 MiB transform, and 8 MiB fragmentation/reuse (four 2 MiB live blocks, free
alternate blocks, reallocate/touch, free all). Generators emit explicit
big-endian HUNK code without proprietary binaries/NDK/assets; new original
A2 fixture code is under [MIT](scripts/LICENSE.txt). Linked AROS/Moira keep
their upstream notices/licenses; the research does not relicense them.

Five repetitions per class/arm: 20 contexts each, all returned 42 and verified
phase counters, page-stride/terminal patterns and pointer roundtrip. The native
observer pauses the guest at six stages with a signal handshake and reads
guest free/largest/total both through guest stubs and native observer APIs.
Live/HWM payload is counted only after every corresponding allocation succeeds;
the tables also include actual guest heap overhead. These are synthetic
workload classes, not representative real-application demand or pressure tests.

Utility I/O checks returned byte counts and sampled resulting patterns; its
read reuses the previously initialized buffer. It does not independently
establish full byte-for-byte file equality. A1 separately retains exact native
verification of its 256-byte original file payload. Neither measures copy
reduction. All-byte payload correctness and a wider native utility/application
set remain useful next coverage.

All guest payload is freed before context teardown. Guest free bytes recover;
the native arena charge does not. The whole-run peak includes a separate
observer process/stack/runtime, loader, native service and allocation metadata;
do not call that peak the payload's backing. Create/load and all phase counters
are separate in [demand-observations.csv](demand-observations.csv); initial,
peak, final and release timing summaries are in [demand-summary.csv](demand-summary.csv).
Warm repetitions reconcile native charge at teardown. Cold first-use changes
are retained in the reported ranges rather than subtracted as an estimate.

RSS samples identify VM child vs bootstrap parent by PID/PPID and cover the
whole process, at roughly 50 ms spacing. They do not isolate a context, and
sampled maxima are not exact continuous peaks. Native clock timestamps enable
phase correlation, but no RSS subtraction is claimed to recover per-context
physical demand. The candidate demand run reached its complete PASS marker,
then normal unmount failed. Original error, data and recovery note are retained;
OS exit status is NA for that run and teardown transport remains qualified
only by containment/retained output, not a fabricated lifecycle success.

## Existing views and high-value future contracts

| Contract | Existing source behavior | Future experiment / constraints |
| --- | --- | --- |
| DOS Read/Write byte buffer | `m68kemu_thunks.c:3318–3335` passes `m68k_to_host` pointer to native DOS with length; synchronous return bounds this fixture's borrow | Keep one contiguous valid native span for the entire call; bytes require no numeric-endian conversion, handles do; measure actual copy sites before claiming a saving |
| Device payload buffer | `m68kemu_devices.c` translates request structures, passes base + guest offset for ordinary byte data | Async retention must last until completion/abort/drain; no free/rebind while native request retains it; clipboard also needs transaction-state translation |
| Chipset/DMA view | Fixed arena/chip address map is preserved by A1/P1; no matching chipset runtime tested in A2 | Qualify actual chipset state, stable Chip RAM view and DMA lifetime separately; keep Chip backing fixed if Fast becomes elastic |

[Additional source lines](raw/022-contract-evidence.json) establish direct DOS
buffer calls and minimum split. Base-plus-offset access is existing behavior;
no new zero-copy feature, copy count or sharing speedup was demonstrated.
Typed fields/layouts require conversion, and a buffer spanning segments may
require a retained contiguous allocation or owned copy in a future provider.
