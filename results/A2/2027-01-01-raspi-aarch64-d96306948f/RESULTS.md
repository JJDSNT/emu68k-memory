# A2 native AArch64 experimental control

2027-01-01 UTC. Actual standalone AROS in QEMU8.2.2 raspi3b/TCG,1GiB,
four CPUs visible. Reused an existing experimental control kernel/BSP/DTB and
an owned SD-volume snapshot. [Runtime preregistration](RUNTIME-PLAN.md),
[input hashes](raw/existing-native-manifest.json), [link map](raw/client-link-map.txt),
[serial](raw/native-control-serial.txt), [lifecycle](raw/native-control-lifecycle.json),
[derived analysis](analysis.json), [allocation rows](allocations.csv).

The directory name identifies the d96306948f source investigation, **not this
runtime's OS revision**. Native control provenance is reported baseline
8ccf1f6826; exact unmodified source-to-binary correspondence remains unqualified.
GCC16.2/binutils2.47 were reused read-only with explicit existing control headers
and static libraries through an owned sysroot. No central pair was promoted,
other owner's source/build altered or OS/toolchain rebuilt. This qualifies
ordinary contracts on the exact hashed instance only.

## Measurements

Five pilot plus30repeat cycles per six size/flag conditions:210 ordinary
AllocMem/FreeMem checks, and35 independent two-block lifetime checks, all PASS.
Requested sizes4096/65536/1048576, flags ANY/31BIT; initialization, stride and
last-byte markers, actual span lengths, charged bytes and remaining live block
contents pass. Measured charge equals requested size in every case. General
and overlapping low counters return to before values in every observed payload
cycle; measured drift0bytes. Warmed general and low free both995951904bytes.
One managed native header extends to0x3ba00000. These are finite single-process
observations within one boot with four CPUs visible, not concurrent allocator
qualification or35independent boots.

All observed allocations lie below4GiB;10531BIT spans meet their below2GiB
constraint. No high placement is expected from this board's1GiB configuration,
and no native guest arena or JIT placement comparison was attempted.

Native ReadEClock frequency1000000Hz; each of two calibrations20000reads,
no zero/backward steps, minimum positive1tick; maxima1033and840ticks. There is
no hardware latency, cross-target timing or noninferiority claim.

Page-size-only KrnStatMemoryA is unavailable in both probe lifetimes, sentinel
unchanged. Page budget/residency/committed bytes remainNA; no generic page
allocation or incompatible MemHeader traversal was attempted. Hardware mapping
is supported by the pinned d96306948f source investigation, but is **NOT RUN**
on this older experimental control. Its generic page query does not establish
absence of an MMU. Public independent virtual reservation remains unestablished;
reserve/back/reclaim/reestablish is NOT RUN. No mapping capability is inferred
from x86_64 or hosted measurements.

## Limits and decision

The initial central-pair inventory missed existing images; the corrected PC
[inventory](../2027-01-01-pc-x86_64-d96306948f/EXISTING-IMAGES.md) and this
successful reuse replace an environment-absence claim with exact provenance
limits. Preparation took about10.64s (raw003), not a new OS build. The existing
original SD image's hash/mtime was unchanged; each boot writes only its qcow2
overlay. The run is bounded at300s; guest shell exit is not a VM poweroff proof.
Raw004 records transport separately from successful observer completion.

Native mapping/SMP restoration, accounted page backing, independent range
ownership, JIT activity/high arena, emulator placement/performance, chipset,
native clipboard and guest demand workloads remain BLOCKED/NOT RUN on this
target. Missing exact source/SDK/runtime qualification is a concrete prerequisite,
not a native capability failure. The smallest next step is to establish a
reproducible native control with source/SDK/binary correspondence, then run the
supported owned mapping test before any sparse-view experiment. Do not rebuild
the whole toolchain merely because a pair is not yet qualified.

| Hypothesis | Native AArch64 disposition | Evidence/limit |
| --- | --- | --- |
| H1 unused fixed capacity | NOT RUN | No native guest arena demand measurement |
| H2 stable view/dynamic backing at low cost | NOT RUN | Ownership, accounted backing and mapping lifecycle not qualified |
| H3 native budget governs capacity | Ordinary payload accounting PASS; elastic capacity NOT RUN | 210allocation and35lifetime checks; no sparse provider |
| H4 improved sharing reduces movement | NOT RUN | No sharing/copy reduction implementation |
| H5 independent placement | NOT RUN for guest/JIT | Only ordinary low-address allocator behavior in this1GiB instance |

Publish partial qualification and limits for independent review. Preserve A1,
hosted A2 and pinned PC evidence. No R2, production memory manager, central
promotion or upstream change is authorized.
