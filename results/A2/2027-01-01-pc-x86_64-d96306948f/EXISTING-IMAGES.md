# Existing experimental native images: corrected inventory

2027-01-01 UTC, before the second native boot. The initial inventory checked
qualified central pairs but missed experimental images in another owner's
registered workspace. Absence of a qualified pair was not absence of an image.
That inventory gap caused an avoidable native build attempt; its failures and
cost remain evidence, not native memory capability failures.

Read-only inputs found in `$HOME/aros-crt/.work`:

| Target | Existing volume | Logical bytes | Status |
| --- | --- | ---: | --- |
| native x86_64 | `pc/disk-k0.img` and experimental variants | 209715200 | experimental, not centrally qualified |
| native AArch64 | `a64/card.img`, `a64/cardP.img` | 536870912 each | experimental, not centrally qualified |

The MIT-licensed `aros-crt/tests/reproducers/pthread-keys/run-pc.sh` documents
standalone direct multiboot, an IDE FAT volume, and `debug=serial`. Its AArch64
counterpart documents raspi3b, native kernel/BSP/DTB and an SD volume. Neither
script is executed here: they write their owner's workspace.

The PC source checkout reports revision
`5e0716c03037986e3ca4a4f43f5e589d1170c798` with local changes; that does not pin
the source of each existing binary. No complete-image qualification is claimed.
For the next PC boot retain our own d96306948f kernel/BSP/base/FS/shell and use
only an owned snapshot of the existing FAT data volume. Filesystem libraries
have mixed, unqualified provenance; kernel memory results, if reached, must
name that compatibility limitation. No other owner's source/build is changed.

[Snapshot manifest](raw/existing-volume-manifest.json) records original and
prepared hashes, probe hashes and unchanged original. One sparse snapshot is
prepared for the campaign; runs use qcow2 overlays on that read-only owned base.
No full image is copied per run. This is experimental reuse, not central pair
promotion. AArch64 image availability is established; source/SDK/runtime
compatibility remains a separate qualification gate.
