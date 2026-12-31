# Host memory capabilities and integration

Date: 2026-12-31. Status: initial inventory. Target-specific behaviour needs qualification. See the [native MMU source review and A2 priority amendment](a2-native-reference-amendment.md) for pinned standalone x86_64 and AArch64 evidence, limitations of virtual reservation, and native-first experimental gates.

## AROS memory API evidence

- [kernel.resource interface](https://github.com/aros-development-team/AROS/blob/master/rom/kernel/kernel.conf) exposes allocation/free, mapping/unmapping, virtual-to-physical translation, protection and memory statistics.
- [Generic KrnAllocPages](https://github.com/aros-development-team/AROS/blob/master/rom/kernel/allocpages.c) describes physical page allocation and requires MMU support. It is not a general virtual-address reservation API.
- [Unix-hosted KrnAllocPages](https://github.com/aros-development-team/AROS/blob/master/arch/all-unix/kernel/allocpages.c) uses host mapping; its supplied address is documented as preferred, not a guaranteed reservation. Host allocator accounting and AROS allocator accounting need to be reconciled.
- [KrnMapGlobal contract](https://github.com/aros-development-team/AROS/blob/master/rom/kernel/mapglobal.c) describes mapping physical pages into the global virtual address space, and a fallback that reports failure. It does not establish a safe portable reserve/commit/release abstraction. Platform support and resource ownership need separate verification.
- [AArch64 implementation commit](https://github.com/aros-development-team/AROS/commit/16b6c7551c2214f467ed23f47da579d053f857df) and [x86_64 SMP/MMU commit](https://github.com/aros-development-team/AROS/commit/5243044724a9089a43ce247d8e1eafb3494fdf5d) establish relevant mapping work, not qualification of an elastic guest allocator.

## Capability matrix to build

| Capability | x86_64 hosted | AArch64 hosted | x86_64 native | AArch64 native |
| --- | --- | --- | --- | --- |
| Reserve stable virtual range independently of backing | Unqualified | Unqualified | Unqualified | Unqualified |
| Accounted incremental backing | Unqualified | Unqualified | Unqualified | Unqualified |
| Safe recovery of unused backing | Unqualified | Unqualified | Unqualified | Unqualified |
| Native buffer and guest access coherence | Unqualified | Unqualified | Unqualified | Unqualified |
| Concurrent lifetime and mapping semantics | Unqualified | Unqualified | Unqualified | Unqualified |

Record exact revisions and prerequisites for every finding. A hosted OS may support operations not exposed through AROS, and bare-metal mappings do not by themselves provide full virtual-memory reservation. Avoid conflating availability of a function with suitability for a guest memory manager.

## Host–guest integration

Inventory the existing bridges before proposing new ones:
- Native API calls through thunks, translated structures, native handles and guest memory views.
- Graphics, audio, file I/O and chipset DMA buffers: who owns the bytes, who can access them, how and when copies occur, and what makes a shared view valid.
- Clipboard and IPC: shared service semantics are different from sharing raw memory. The existing native clipboard bridge supports core transactions; richer features need separate qualification.
- Related guest tasks may share a pointer domain; independent contexts do not automatically share arbitrary guest addresses.

For every resource type, identify whether a direct shared view is representable, whether transformation requires a copy, the required lifetime, and how success/failure is reported. Shared memory should reduce unnecessary copies only when layouts and semantics permit; it is not a goal to expose arbitrary native pointers or collapse context boundaries.
