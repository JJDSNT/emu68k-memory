/* Original A1 fixture: actual RunFile on a minimal original 68k hunk. */
#include <exec/types.h>
#include <exec/memory.h>
#include <devices/timer.h>
#include <proto/exec.h>
#include <proto/dos.h>
#include <proto/m68kemu.h>
#include <proto/timer.h>
#include <stdio.h>

struct Library *M68KEmuBase;
struct Device *TimerBase;
static const UBYTE image[] = {
  0,0,3,0xf3, 0,0,0,0, 0,0,0,1, 0,0,0,0, 0,0,0,0, 0,0,0,1,
  0,0,3,0xe9, 0,0,0,1, 0x70,42,0x4e,0x75, 0,0,3,0xf2
};
static UQUAD tick(void) {
    struct EClockVal value;
    ReadEClock(&value);
    return ((UQUAD)value.ev_hi << 32) | value.ev_lo;
}
int main(void) {
    struct MsgPort *port = CreateMsgPort();
    struct timerequest *timer = port ? (struct timerequest *)CreateIORequest(port, sizeof(*timer)) : NULL;
    BPTR file;
    int failed = 0;
    if (!timer || OpenDevice("timer.device", UNIT_VBLANK, (struct IORequest *)timer, 0)) return 20;
    TimerBase = timer->tr_node.io_Device;
    struct EClockVal initial;
    ULONG frequency = ReadEClock(&initial);
    printf("A1_SMOKE timer_frequency=%lu sizeof_ulong=%lu sizeof_pointer=%lu\n",
           (unsigned long)frequency, (unsigned long)sizeof(ULONG), (unsigned long)sizeof(void *));
    file = Open("RAM:a1-minimal", MODE_NEWFILE);
    if (!file || Write(file, (APTR)image, sizeof(image)) != sizeof(image)) return 20;
    Close(file);
    M68KEmuBase = OpenLibrary("m68kemu.library", 1);
    if (!M68KEmuBase) { printf("FAIL open m68kemu.library\n"); return 20; }
    printf("A1_LIBRARY version=%u revision=%u\n", M68KEmuBase->lib_Version, M68KEmuBase->lib_Revision);
    for (int i = 0; i < 5; ++i) {
        ULONG before = AvailMem(MEMF_ANY), low = AvailMem(MEMF_31BIT);
        UQUAD start = tick();
        LONG result = RunFile("RAM:a1-minimal", 0, "", 0);
        UQUAD elapsed = tick() - start;
        ULONG after = AvailMem(MEMF_ANY), low_after = AvailMem(MEMF_31BIT);
        printf("A1_B01 rep=%d before=%lu low_before=%lu after=%lu low_after=%lu ticks=%llu rc=%ld expected=42\n",
               i, (unsigned long)before, (unsigned long)low, (unsigned long)after,
               (unsigned long)low_after, (unsigned long long)elapsed, (long)result);
        if (result != 42) failed = 1;
    }
    CloseLibrary(M68KEmuBase);
    DeleteFile("RAM:a1-minimal");
    CloseDevice((struct IORequest *)timer);
    DeleteIORequest((struct IORequest *)timer);
    DeleteMsgPort(port);
    printf("A1_SMOKE %s\n", failed ? "FAIL" : "PASS");
    return failed ? 20 : 0;
}
