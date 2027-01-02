#include <aros/debug.h>
#include <dos/var.h>
#include <exec/memory.h>
#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/m68kemu.h>
#include <string.h>

struct Library *M68KEmuBase;

static ULONG guest_word(const UBYTE *p)
{
    return ((ULONG)p[0] << 24) | ((ULONG)p[1] << 16) | ((ULONG)p[2] << 8) | p[3];
}

int main(int argc, char **argv)
{
    const char *cpu = argc > 1 ? argv[1] : "interpreter";
    const char *elastic = argc > 2 ? argv[2] : "0";
    if (!SetVar("M68KEMU_CPU", cpu, strlen(cpu), GVF_GLOBAL_ONLY) ||
        !SetVar("M68KEMU_ELASTIC", elastic, 1, GVF_GLOBAL_ONLY)) {
        bug("R2 DONE availability-settings-unavailable\n");
        return 20;
    }
    M68KEmuBase = OpenLibrary("m68kemu.library", 0);
    if (!M68KEmuBase) {
        bug("R2 DONE library-unavailable\n");
        return 20;
    }
    const ULONG block = 4 * 1024 * 1024;
    APTR held[48];
    unsigned n = 0;
    for (; n < 48; ++n) {
        held[n] = AllocMem(block, MEMF_PUBLIC | MEMF_NO_EXPUNGE);
        if (!held[n])
            break;
    }

    DeleteFile("RAM:r2-avail.out");
    IPTR before = AvailMem(0), largest = AvailMem(MEMF_LARGEST);
    bug("R2 AVAIL BEGIN cpu=%s elastic=%s held=%u free=%llu largest=%llu\n",
        cpu, elastic, n, (unsigned long long)before, (unsigned long long)largest);
    LONG rc = RunFile("SYS:C/R2Mem", 0, "", 0);
    IPTR after = AvailMem(0), last = AvailMem(MEMF_LARGEST);
    UBYTE bytes[32];
    LONG count = -1;
    BPTR file = Open("RAM:r2-avail.out", MODE_OLDFILE);
    if (file) {
        count = Read(file, bytes, sizeof(bytes));
        Close(file);
    }
    bug("R2 AVAIL NATIVE exit=%ld report_bytes=%ld free_after=%llu largest_after=%llu\n",
        (long)rc, (long)count, (unsigned long long)after, (unsigned long long)last);
    if (count == sizeof(bytes))
        bug("R2 AVAIL GUEST free=%lu largest=%lu total=%lu addr=%lx free_live=%lu largest_after=%lu retry_addr=%lx wrote=%lu\n",
            (unsigned long)guest_word(bytes), (unsigned long)guest_word(bytes + 4),
            (unsigned long)guest_word(bytes + 8), (unsigned long)guest_word(bytes + 12),
            (unsigned long)guest_word(bytes + 16), (unsigned long)guest_word(bytes + 20),
            (unsigned long)guest_word(bytes + 24), (unsigned long)guest_word(bytes + 28));
    while (n)
        FreeMem(held[--n], block);
    CloseLibrary(M68KEmuBase);
    bug("R2 DONE availability\n");
    return count == sizeof(bytes) ? 0 : 20;
}
