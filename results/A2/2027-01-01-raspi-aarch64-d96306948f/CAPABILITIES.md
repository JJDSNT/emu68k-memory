# Exact native AArch64 control capabilities

| Contract | Verdict | Evidence/limit |
| --- | --- | --- |
| Standalone C boot/ordinary allocation | PASS on exact experimental control | Native markers,4CPUs visible,210allocations and35lifetime checks |
| Native payload accounting and clear/live bytes | PASS | Recomputed charge/recovery,0observed drift; one boot, no concurrent allocator proof |
| Generic page-size statistics | UNAVAILABLE in selected instance | Two false results, untouched sentinel; page/free/totalNA |
| Hardware map/unmap/SMP behavior | NOT RUN | Source evidence independent; control kernel provenance not fully qualified |
| Separate stable virtual reservation | NOT RUN | Supported ownership unestablished |
| Incremental accounted backing/reclamation | NOT RUN | Dependent on ownership/compatible allocator/synchronization |
| Native guest/JIT high placement | BLOCKED | No matched engine/module fixture and actual activity/span evidence |

The native [cross-target matrix](../2027-01-01-pc-x86_64-d96306948f/CAPABILITIES.md)
keeps hosted supplementary. Neither hosted nor PC outcomes qualify this target.
No absence of hardware mapping is inferred from unavailable generic page stats.
