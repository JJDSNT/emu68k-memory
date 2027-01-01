# Native-first capability scope

| Target | Stable separate reservation | Incremental accounted backing | Contiguous native view | Reclamation/lifecycle | Qualification |
| --- | --- | --- | --- | --- | --- |
| standalone x86_64, pinned d96306948f kernel | NOT RUN; ownership unestablished | NOT RUN | Ordinary allocation PASS; owned identity remap/neighbours PASS | Ordinary payload counters PASS; mapping budget/page-table costs NA | Exact QEMU TCG fixture, one successful boot; mixed FAT library provenance |
| standalone AArch64, reported8ccf1f6826 control | NOT RUN; ownership unestablished | NOT RUN | Ordinary allocation PASS; mapping NOT RUN | Ordinary payload counters PASS | One QEMU TCG boot,210allocation/35lifetime checks; source-to-binary provenance unqualified |
| hosted x86_64 | Combined contract UNAVAILABLE in selected hosted path | NOT RUN | Fixed high arena PASS for selected interpreter contracts | Ordinary counter recovery PASS | Frozen supplementary campaign, not native architectural reference |
| hosted AArch64 | BLOCKED | BLOCKED | BLOCKED | BLOCKED | No qualified hosted runtime used |

Native PC source includes real MMU mapping and TLB operations; raw010 retains
numbered implementations and allocator startup/dispatch. The actual native
page-statistics query is unavailable, independently of the successful hardware
mapping test. Native TLSF and generic page-allocation initialization must not be
conflated. Public independent virtual reservation was not identified, so a
common-window capability is unqualified; this is not a universal impossibility
claim and is not inferred from hosted behavior.

General/31BIT AvailMem counters are overlapping native allocator scopes.
An address above4GiB is placement evidence, not less physical consumption.
Payload FreeMem recovery, unmapping, page-table retention and host residency
are separate facts. Only the first has exact repeated byte accounting here.
