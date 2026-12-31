# Source facts, capability inventory and unqualified configurations

Date: 2026-12-31. Module source throughout:
`d96306948f915be86de7628784408d8e57e6074c`; hosted image/SDK source:
`d02e9b6ff6995d89244e7621ce4c677b41a05307`.
[Raw audit](raw/034-source-audit.json) records source SHA-256, exact excerpts
and Git blob IDs at both revisions. This is source evidence, not API qualification.

The arena constructor, native allocator, bootstrap memory setup, Unix page
allocator/free implementation and inspected mapping implementations have identical
blob IDs between these revisions. The device bridge differs. This comparison
does not prove all headers, libraries or ABIs equivalent; the actual bounded
runtime configuration is qualified only by its observations.

## Allocation and address contracts

- [Constructor](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_memory.c#L28-L118):
  33,554,432 arena bytes with CLEAR/31BIT, separate context structure and native
  semaphore initialization. Guest stack/heap layout and clearing are unchanged.
- [Native pool selection](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/exec/memory_nommu.c#L20-L85)
  matches flags against MemHeader attributes. The AvailMem implementation in
  the same file filters the same pool list. ANY includes the low-address subset;
  ANY and 31BIT must never be added. Managed allocator dispatch is present;
  the campaign does not isolate its rounding/bookkeeping costs.
- [Bootstrap split](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/arch/all-hosted/bootstrap/bootstrap.c#L304-L325)
  provisions 512 MiB low plus configured excess through AllocateRAM.
  [Unix kernel registration](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/arch/all-unix/kernel/kernel_startup.c#L231-L247)
  gives the additional native Fast pool priority 5, without 31BIT. This is the
  supported/accounted path used for the 768 MiB configuration, not a research
  mmap allocation. The allocator may fall back to the low pool.
- [Unix bootstrap](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/arch/all-unix/bootstrap/kickstart.c#L95-L176)
  forks a child to run AROS and returns its status. Status **1 is Shutdown**;
  the nonzero capture exits for hosted runs are not automatically failures.
  The graphical initialization message and guest test verdicts are separate.

## R1 inventory — A1.3 source work only

| Target / interface | Observed source capability | Accounting, ownership and remaining qualification |
| --- | --- | --- |
| Unix hosted KrnAllocPages | [Host mmap path](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/arch/all-unix/kernel/allocpages.c): rounds to page size; supplied address is preferred; anonymous writable mapping; executable requests declined on non-Darwin. | No corresponding ordinary Exec MemHeader budget deduction in this function. It is not an independently reserved/committed/recoverable guest arena contract. No runtime page probe performed. |
| Unix hosted KrnFreePages | [Host munmap path](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/arch/all-unix/kernel/freepages.c): delegates address and length to host munmap. | Native pool accounting restoration, retained views, recoverable failure and range ownership were not qualified. |
| Generic KrnAllocPages | [MMU page allocation](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/kernel/allocpages.c): requires initialized page database/MMU; calls mm_AllocPages then protection. | Physical-page allocator, not proof of independent virtual reserve/commit. No native-target runtime here. |
| Generic KrnMapGlobal | [Fallback](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/kernel/mapglobal.c): returns failure when not implemented. | Presence in the interface is not portable mapping support. Hosted reserve/map integration remains unqualified. |
| x86_64 PC native | [Map](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/arch/x86_64-pc/kernel/mapglobal.c), [unmap](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/arch/x86_64-pc/kernel/unmapglobal.c) implementations exist. The generic contract documents partial mapping on failure and page-table/TLB costs. | No standalone image was qualified/accessed for A1; no claim of budget-safe reserve, backing reclamation or concurrent lifetime. |
| AArch64 native | [Map](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/arch/aarch64-native/kernel/mapglobal.c), [unmap](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/arch/aarch64-native/kernel/unmapglobal.c) delegate to target MMU helpers. | No qualified central pair or owned runtime used. Function existence does not establish reserve/account/release semantics or m68kemu integration. |
| AArch64 Unix hosted | Unix implementation is relevant source to inspect for a configured hosted target. | No suitable qualified hosted environment discovered; no build or runtime claim. Linux x86_64 observations do not substitute for AROS AArch64 evidence. |

No Linux mapping analogue was run. No new paging/reservation wrapper, memory
budget or elastic backing implementation was written.

## JIT and chipset stop conditions

The selected revision's [m68kjit_platform.h](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/workbench/libs/m68kjit/m68kjit_platform.h#L14-L22)
sets M68KJIT_PLAT_RUNS only for the **standalone** AROS flavour. The chosen
hosted target is therefore unsuitable for qualification of actual translated
execution at this revision. No flag was overridden to manufacture a JIT result.
Host tests with mock engines are not native JIT execution. JIT placement: BLOCKED
on a suitable pinned standalone runtime, not an interpreter regression.

The Kaffeine development reference `15e74446d80d7adb51dac079f53a82dde0ae94dd`
is distinct from both module/image revisions here. No matching qualified
chipset runtime was adopted or modified; that configuration is NOT RUN.
Existing workspaces of other agents remained read-only. This campaign makes
no claim about Rigel, chipset RAM capacity or the development clipboard bridge.

## Representation and endianness work item

Audited boundaries: original guests encode hunk headers, relocations, instructions
and data explicitly big endian; the controller reads guest integers using the
existing helpers; native APIs keep the target's native ABI; DOS payload bytes
are compared as byte sequences, including NUL and high-bit bytes. The inherited
bridge performs layout/pointer conversion and offers direct buffer views.
These paths ran on a little-endian x86_64 host only. Big-endian host/runtime,
other pointer widths, full generated bindings and every device structure remain
unqualified. The clipboard negative result is not attributed to endianness.
