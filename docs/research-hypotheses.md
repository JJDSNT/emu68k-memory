# Research hypotheses and alternatives

## Primary hypotheses

- H1: The original arena retains substantial capacity that many real guest contexts do not use. Measure this rather than assume that 32 MiB of native allocation is 32 MiB of resident memory.
- H2: A stable guest address space and dynamically managed physical backing can be separated without a material steady-state execution cost.
- H3: Capacity can be governed by a common native resource budget and compatible guest address ranges, rather than a fixed 32 MiB cap.
- H4: Systematic accounting and reuse of eligible native/guest buffers can reduce redundant data movement without changing guest-visible behaviour.

- H5: Guest address identity and native arena placement can be decoupled on 64-bit hosts without losing existing direct access or compatibility. Test placement alone before altering guest capacity or backing lifetime; see [R0.5](r0-address-space-independence.md).

Each hypothesis can be rejected independently. Memory elasticity and host–guest transparency are related but separate goals. A small application should cost only what it needs plus justified overhead; a demanding one should not fail solely because of an arbitrary arena limit.

## Compare alternatives

| Candidate | Benefit to test | Principal uncertainty |
| --- | --- | --- |
| A: existing fixed arena | Simple direct mapping, mature baseline | Fixed allocation and capacity |
| B: configurable/adaptive initial arena | Lower upfront cost with minimal change | Does not necessarily permit growth without changing existing addresses |
| C: stable sparse virtual arena | Potentially preserve direct host-base + guest-offset access while backing used memory | Native reserve/map/accounting capabilities, granularity, mapping costs |
| D: segmented or hybrid memory provider | Backing can be obtained incrementally even without a large native virtual reservation | Additional translation, compatibility with contiguous native buffers, JIT integration |
| E: buffer-specific sharing improvements | Independent potential to reduce redundant copies | Layout/alignment/endianness, ownership and lifetime constraints |

Do not select an implementation in advance. Chip RAM can be handled separately from scalable Fast RAM, with chipset-specific address and DMA contracts preserved. Evaluate small changes as well as more substantial alternatives.

## Required contract

- Guest-visible address identity is stable throughout live allocation lifetime.
- A guest allocation is backed and accounted for when success is reported, unless a different, explicitly verified semantic contract is established. No uncontrolled overcommit.
- Native allocations remain charged to an appropriate native resource budget; memory is not obtained outside the AROS budget to create misleading savings.
- Free memory reporting is meaningful, reflects address-range restrictions and real resource availability, and distinguishes largest contiguous allocation, total capacity and current free space.
- A guest free can reduce backing only when live native references, shared allocations, heap metadata and other ownership constraints permit.
- Existing compatibility, observable behavior, optional chipset, interpreter and JIT are preserved. Native pointers remain distinct from guest addresses.
- Context teardown accounts for all owned resources; child tasks and pending native activity need explicit lifetime handling.

## Non-goals

Not a replacement emulator, universal VM framework, new security sandbox, or claim that every guest can use all of the host's physical memory. No promise of 4 GiB usable classic guest RAM. No upstream implementation effort before sufficient evidence and owner approval.
