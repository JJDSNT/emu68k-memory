# Capability matrix by target and scope

| Contract | Native x86_64 | Native AArch64 | Hosted scope |
| --- | --- | --- | --- |
| Separate stable unbacked virtual reservation | Not established; MEMF_VIRTUAL path UNAVAILABLE for this purpose | Same negative path result | Frozen hosted result remains supplementary; not transferred |
| Associate distinct owned physical backing at stable CPU addresses | PASS140cycles;35forced replacement cycles | PASS140cycles;35forced replacement cycles | Not inferred from native |
| Native contiguous cross-page byte view over nonadjacent backing | PASS | PASS | Prior fixed arena only |
| Unmap frees physical backing by itself | No:0native bytes recovered | No:0native bytes recovered | Separate accounting scopes |
| Unmap, then free and reuse backing | PASS12KiB blocks, including old-page witness reuse | PASS12KiB blocks, including old-page witness reuse | Earlier ordinary allocation recovery remains separate |
| Mapping metadata fully recovered | No:8 KiB retained at first split/boot | No:8 KiB retained at first split/boot | No native inference |
| Later-cycle drift in tested window |0 bytes after first-use cost |0 bytes after first-use cost | Separate frozen series |
| Generic alias-aware virtual-to-physical | Not provided in tested path | Not provided; AArch64 DMA source depends on it | No device/DMA qualification |
| Configured VA width |48 bits observed |39 bits observed,4 KiB granule | Not architectural reference |
| Full4GiB logical guest/provider | NOT RUN; ULONG limits/source changes required | NOT RUN; same interface limits | Not demonstrated by address placement |
| Real translated JIT | PASS23checks x4boots; actual high64KiB native span | PASS23checks x4boots; low64KiB native span | Native gate unchanged; hosted NOHOST remains correct |
| JIT over changing sparse backing / full m68kemu integration | NOT RUN | NOT RUN | No cross-environment equivalence |
| Arbitrary SMP mapping concurrency | Earlier unchanged PC smpmmap passed finite two-worker coverage | Not qualified by this single-caller extension | No inference |

Native AArch64 evidence now advances beyond the earlier NOT RUN mapping/JIT
cells without rewriting those earlier reports. Its exact experimental binary
provenance remains limited. Native backing return is to Exec's usable physical
memory budget and is witnessed by reuse; host hypervisor residency was not measured.
General and low counters are overlapping scopes. Independent reserve ownership
is the gate preventing an actual sparse4GiB window probe, not lack of ordinary
physical backing or a failure to map owned native RAM.
