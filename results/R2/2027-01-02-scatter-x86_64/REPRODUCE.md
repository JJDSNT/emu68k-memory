# Reproduce R2 scatter backing and diagnostics

Start from research checkpoint `9a51deb`, pinned AROS
`d96306948f915be86de7628784408d8e57e6074c`, and the registered private
PC SMP build. Use the [prior R2 fixture](../2027-01-02-native-x86_64/REPRODUCE.md)
and previously frozen executable modules. The [delta](scatter.patch)
applies on top of the prior [R2 candidate patch](../2027-01-02-native-x86_64/pc-r2.patch)
before the prior availability-only diagnostic. The scatter JIT uses
the same engine binary as the preceding R2 candidate. Save it from
the prior build at `$work/r2/scatter-controls/m68kjit.library` for
the Make comparison.

```sh
work=.work/a2-native-x86_64-codex
r2=results/R2/2027-01-02-scatter-x86_64
rtk proxy bash "$HOME/aros-sdk/tools/disk-check.sh" "$work" 10 &&
    rtk proxy make -C "$work/build" -j1 kernel-pc-x86_64-kernel-compress kernel-m68kemu-library
```

The production compiler pair, original FAT and first R2 comparison
remain immutable. Staged FAT copies hold only the selected probe and
candidate overlay. Each QEMU boot adds a writable COW to that staged
image, and keeps a manifest of its hashes and command. Do not run more
than one fixture VM at once. [Build excerpt](raw/build-excerpt.txt)

```sh
export R2_SCATTER_STAGE=scatter-reproduction
rtk proxy python3 "$r2/run.py" prepare
for arm in contiguous scatter; do
    for cpu in interpreter jit; do
        rtk proxy python3 "$r2/run.py" boot "$arm" "$cpu" fragment "$arm-$cpu-repeat"
    done
done
```

The first 4 MiB profile omitted the dedicated bootstrap allocation.
The retained comparison is the `*-bootstrap` series, which includes
that reservation. The `fine` and `medium` modes use 512 KiB and 1.5 MiB
alternating pieces without the dedicated bootstrap allocation. Use
one unique run name in each mode. `R2 DONE` records a probe stop
and is insufficient on its own for a pass. Check the pressure metrics,
guest exit and wire, preservation of native markers, scatter records,
stable bound trace and independent engine logs.

Run the [cold probes](probe.c) using `boot scatter interpreter cold`,
`boot scatter jit cold`, `boot scatter jit cold-preopen`, and
`boot scatter interpreter log-only` with separate names. Read
adjacent `R2 SAMPLE` free-byte differences. The native-only log probe
deliberately keeps its provider in a disposable boot.

For Make, the runner reuses the pinned Amiga executable, startup probe
and original makefile in the prior `make-watchdog` fixture. Use
`boot original interpreter make-watchdog` and
`boot original interpreter make-suppress` to repeat the requester
comparison, with distinct names. `make-assign` instead adds a private
`INCLUDE:` assign and leaves requester behavior enabled. Use it with
`original` and `scatter`, in each engine. The fixed-arena diagnostic
uses the instrumented emulator with the original kernel and elasticity
disabled. Check the `include:` call and its return, the application's
exit, the two exact output bytes and the JIT retirement log.

`sha256sum -c CHECKSUMS.sha256` verifies the report and captured inputs.
