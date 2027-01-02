# R3 explicit shared guest environments

This plan follows the R2 stable-base scatter experiment. R3 runtime
qualification is pending. Its first target is standalone x86_64 using
the same pinned kernel, runtime, emulator and QEMU profile as the final
R2 control. AArch64 and physical hardware remain separate runs.

## Ownership and execution

| Lifetime | State and responsibility |
| --- | --- |
| Address space | Stable host base, guest range policy, native backing ownership, committed map and generation, allocation ledger and guest heaps, shared Exec structures and published shadows, common chipset profile and pinned buffers. |
| Execution context | CPU registers and status, PC, FPU, entry and exit, private guest stack inside the shared map, native task or process, DOS current directory, inherited handles, signals and per-task thunk state. |
| Shared engine domain | Published map and generation, shared translated-code dependencies and invalidation. Each task still owns its CPU, slice state and stack registers. |
| Shared resource | Explicit owner and holds for native objects, resources in transit and asynchronous callbacks. A visible guest pointer requires a live hold. |

The current R2 prototype holds the backing owner separately, while the
heap, shadow maps, handles, task table and library state remain in
`M68KEmuContext`. Existing `M68KTaskState` and related-task lifetime
code provide a starting point for the execution-context side. Audit
each table before moving it. A globally visible library vector, a
per-task DOS current directory and a task's outstanding I/O need
different ownership and exit behavior.

Make the default a new independent environment. Opt in by passing an
explicit live environment handle through the native launch entry point.
Acquire its reference before creating or publishing the guest execution
context. Allocate a separate guest stack within the existing space and
leave every live address and existing native pin valid. Launch failure
must drop only what that launch acquired. A context cannot implicitly
join by name or by obtaining the same guest numerical address.

Start with one interpreter or JIT slice executing within an environment
at a time, reusing the structure of the existing GIL. Let unrelated
environments run independently. In this phase, a single engine domain
per environment has one CPU state per participant. If a mixed
interpreter/JIT environment is exposed, interpreter writes to translated
memory must use the same invalidation path as JIT writes and native
bridges. Mixed-mode support requires its own evidence.

## Publish, translate and retire

1. Take the environment mutation lock and wait for affected slices or
   native operations to reach a safe boundary. Allocator locks and
   potentially blocking native calls retain their documented order.
2. Prepare the physical runs, page tables, heap descriptors and
   replacement engine metadata. Keep the old map observable until
   preparation succeeds.
3. Publish one map and heap update. All later slices use that version
   or refresh before entering. Keep the existing base. Newly backed
   bytes become visible to all participants under the same rules.
4. Before shrinking or replacing, reject pinned ranges and invalidate
   any translated blocks or pointers that depend on the affected mapping.
   Retire mappings and physical donors after quiescence and the native
   TLB synchronization required by the port. Track callbacks and async
   I/O as holds, including work submitted by a departing process.

A joining process allocates and frees through the same heap. Space
capacity and native accounting appear once. Guest `AvailMem()` reports
the environment's view and remains advisory with competing tasks. There
is no per-context second copy or additional physical backing charge for
the existing map. The final environment hold retires the shared domain,
guest structures, anonymous and pinned backing in lifetime order.
An ordinary participant exit returns its private stack and task-owned
objects and leaves shared resources held by another participant valid.

## Experimental matrix and gates

Test independent A/B and shared A/B on both engines. Compare the same
minimal HUNKs, launch order and native pressure as in the R2 control.
Use scheduler barriers or guest IPC to control observation order. Record
architecture, revisions, boot fixture hashes and exact invocation. With
one VM at a time, pin two native workers to different CPUs to exercise
handoff and visibility. Parallel guest instruction execution inside one
environment is a later gate.

| Witness | Required evidence |
| --- | --- |
| Identity and isolation | A publishes a guest pointer, byte pattern, live guest library structure and message port. B in the shared environment dereferences and updates them at the same addresses. B in a fresh environment can use the same numerical offsets with its own bytes and metadata. |
| Execution state | Different stack sentinels, registers, FPU and exit codes survive alternation, callbacks and blocking. Neither launch copies or overwrites the other's stack. |
| Growth and coherence | A grows under native fragmentation. B reads the appended pages and executes code there after observing the map generation. B changes code and A observes the new instructions. Compare same-base translated blocks before and after growth, trim and reuse. |
| Exit and references | A exits first while B still owns a pointer, object and queued I/O. B continues with the shared resources. Repeat with B exiting first. Verify delayed callback and native pin keeps the backing until released. |
| Accounting | Measure payload and auxiliary charges before and after join, shared growth, the first exit and the last hold. Attribute per-context stack and CPU costs separately. Verify the same payload has one physical backing and that independent environments allocate independently. |
| Failure and contention | Force join allocation failure, partial growth failure and competing frees. Verify rollback keeps earlier participants live, pointer stability, exact ownership, and no stale direct translation during a negative test. |

Record time-to-join, switch and invalidation cost, resource residuals and
conventional native allocation regressions. Use paired fresh boots and
distinguish functional passes from timing observations. Runtime results
can qualify individual gates before a claim about an entire shared
Amiga environment.
