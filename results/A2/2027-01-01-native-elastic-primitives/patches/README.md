# Fixture adaptation, no production patch

jitprobe-serial.patch applies to the pinned original AROS Development Team
developer/debug/test/m68kjit/m68kjitprobe.c. It routes Printf to the existing
native bug output, removes redundant console Flush and adds a native span line.
Its arithmetic, guest opcode fixtures, expected results, engine platform gate
and engine code are unchanged. This is labelled an adapted fixture, not an
unchanged upstream test. It is built locally; no upstream repository is modified.

Original elastic_probe.c and elastic_replace_probe.c are minimal native API
observers in scripts/. No guest memory provider, allocator, kernel subsystem,
OS implementation patch or R2 code. Existing AROS sources/test retain their
documented copyrights and AROS licensing; see pinned sources and headers.
No proprietary guest program, ROM, music or other asset is used.
