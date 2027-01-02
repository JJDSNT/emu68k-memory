#include <aros/debug.h>
#include <dos/var.h>
#include <exec/memory.h>
#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/m68kemu.h>
#include <string.h>

#include "../2027-01-02-native-x86_64/engine-log.h"

struct Library *M68KEmuBase;

static IPTR free_bytes(void)
{
    return AvailMem(MEMF_PUBLIC);
}

static void sample(const char *label)
{
    bug("R2 SAMPLE %s free=%llu largest=%llu\n", label,
        (unsigned long long)free_bytes(),
        (unsigned long long)AvailMem(MEMF_PUBLIC | MEMF_LARGEST));
}

static BOOL matched_file(const char *path, const UBYTE *expected, ULONG size)
{
    UBYTE bytes[5];
    BPTR file = Open(path, MODE_OLDFILE);
    if (!file)
        return FALSE;
    LONG len = Read(file, bytes, sizeof(bytes));
    Close(file);
    return len == size && !memcmp(bytes, expected, size);
}

static ULONG guest_word(const UBYTE *p)
{
    return ((ULONG)p[0] << 24) | ((ULONG)p[1] << 16) | ((ULONG)p[2] << 8) | p[3];
}

static void availability(void)
{
    const char *path = "RAM:r2-avail.out";
    DeleteFile(path);
    LONG rc = RunFile("SYS:C/R2Avail", 0, "", 0);
    UBYTE wire[32];
    LONG count = -1;
    BPTR file = Open(path, MODE_OLDFILE);
    if (file) {
        count = Read(file, wire, sizeof(wire));
        Close(file);
    }
    bug("R2 AVAIL exit=%ld bytes=%ld\n", (long)rc, (long)count);
    if (count == sizeof(wire))
        bug("R2 AVAIL free=%lu largest=%lu declared=%lu address=%lx live_free=%lu after_largest=%lu wrote=%lu\n",
            (unsigned long)guest_word(wire), (unsigned long)guest_word(wire + 4),
            (unsigned long)guest_word(wire + 8), (unsigned long)guest_word(wire + 12),
            (unsigned long)guest_word(wire + 16), (unsigned long)guest_word(wire + 20),
            (unsigned long)guest_word(wire + 28));
}

static void fragmented_workload(ULONG size, BOOL keep_bootstrap_room)
{
    const ULONG bootstrap_size = 24 * 1024 * 1024;
    APTR bootstrap = keep_bootstrap_room ? AllocMem(bootstrap_size, MEMF_PUBLIC | MEMF_NO_EXPUNGE) : NULL;
    if (keep_bootstrap_room && !bootstrap) {
        bug("R2 PRESS bootstrap-unavailable\n");
        return;
    }
    UBYTE *blocks[1600];
    unsigned count = 0;
    for (; count < sizeof(blocks) / sizeof(blocks[0]); count++) {
        blocks[count] = AllocMem(size, MEMF_PUBLIC | MEMF_NO_EXPUNGE);
        if (!blocks[count])
            break;
        blocks[count][0] = 0x5a;
        blocks[count][size - 1] = 0xa5;
    }
    unsigned hole_limit = keep_bootstrap_room || !count ? count : count - 1;
    unsigned holes = 0;
    for (unsigned i = 0; i < hole_limit; i += 2) {
        FreeMem(blocks[i], size);
        blocks[i] = NULL;
        holes++;
    }
    if (bootstrap)
        FreeMem(bootstrap, bootstrap_size);
    bug("R2 PRESS held=%u hole_count=%u block_bytes=%lu\n",
        count - holes, holes, (unsigned long)size);
    sample("fragmented-before");
    static const UBYTE expected[] = {0xa5, 0x5a, 0x12, 0x34};
    DeleteFile("RAM:r2-wire");
    LONG rc = RunFile("SYS:C/R2Mem", 0, "", 0);
    BOOL wire = matched_file("RAM:r2-wire", expected, sizeof(expected));
    unsigned bad = 0;
    for (unsigned i = 0; i < count; i++)
        if (blocks[i] && (blocks[i][0] != 0x5a || blocks[i][size - 1] != 0xa5))
            bad++;
    bug("R2 FRAGMENT exit=%ld wire=%u damaged_native=%u\n", (long)rc, (unsigned)wire, bad);
    sample("fragmented-after");
    availability();
    for (unsigned i = 0; i < count; i++)
        if (blocks[i])
            FreeMem(blocks[i], size);
}

static void native_log_witness(void)
{
    LogResBase = OpenResource("log.resource");
    if (!LogResBase) {
        bug("R2 native log unavailable\n");
        return;
    }
    static struct Node provider = {.ln_Name = "R2 native log witness"};
    sample("log-before-provider");
    APTR handle = logInitialise(&provider);
    sample("log-after-provider");
    if (!handle)
        return;
    for (unsigned i = 0; i < 3; i++) {
        logAddEntryA(LOGF_Flag_Type_Information | 20, handle, "", "r2", 0, "R2 native witness", NULL);
        Delay(10);
        sample("log-after-entry");
    }
}

int main(int argc, char **argv)
{
    const char *cpu = argc > 1 ? argv[1] : "interpreter";
    const char *experiment = argc > 2 ? argv[2] : "fragment";
    if (!strcmp(experiment, "log-only")) {
        native_log_witness();
        bug("R2 DONE native-log\n");
        return 0;
    }
    SetVar("M68KEMU_CPU", cpu, strlen(cpu), GVF_GLOBAL_ONLY);
    SetVar("M68KEMU_ELASTIC", "1", 1, GVF_GLOBAL_ONLY);
    sample("before-library");
    M68KEmuBase = OpenLibrary("m68kemu.library", 0);
    if (!M68KEmuBase) {
        bug("R2 DONE unavailable\n");
        return 20;
    }
    sample("after-library");
    if (!strcmp(experiment, "fragment")) {
        fragmented_workload(4 * 1024 * 1024, TRUE);
    } else if (!strcmp(experiment, "fine")) {
        fragmented_workload(512 * 1024, FALSE);
    } else if (!strcmp(experiment, "medium")) {
        fragmented_workload(1536 * 1024, FALSE);
    } else {
        struct Library *engine = NULL;
        if (!strcmp(experiment, "cold-preopen")) {
            engine = OpenLibrary("m68kjit.library", 0);
            bug("R2 PREOPEN engine=%p\n", engine);
            sample("after-jit-preopen");
        }
        for (unsigned i = 0; i < 3; i++) {
            LONG rc = RunFile("SYS:C/R2Stack", 0, "", 0);
            bug("R2 COLD run=%u exit=%ld\n", i + 1, (long)rc);
            sample("after-run");
        }
        if (engine)
            CloseLibrary(engine);
        native_log_witness();
    }
    report_engine();
    CloseLibrary(M68KEmuBase);
    bug("R2 DONE scatter-probe\n");
    return 0;
}
