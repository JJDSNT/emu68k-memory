#include <aros/debug.h>
#include <dos/var.h>
#include <exec/memory.h>
#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/m68kemu.h>
#include <string.h>

#include "engine-log.h"

struct Library *M68KEmuBase;

static void run(const char *name, const char *file, char *arguments,
                const char *output, const char *expected, BOOL exact)
{
    char data[1024];
    DeleteFile(output);
    IPTR before = AvailMem(0), largest = AvailMem(MEMF_LARGEST);
    BPTR seg = LoadSeg(file);
    bug("R2 APP LOAD name=%s seg=%p error=%ld\n", name, (APTR)(IPTR)seg, (long)IoErr());
    LONG rc = -1;
    if (seg) {
        rc = RunCommand(seg, 262144, arguments, strlen(arguments));
        UnLoadSeg(seg);
    }
    IPTR after = AvailMem(0), last = AvailMem(MEMF_LARGEST);

    LONG count = -1;
    BPTR stream = Open(output, MODE_OLDFILE);
    if (stream) {
        count = Read(stream, data, sizeof(data) - 1);
        Close(stream);
    }
    BOOL matched = FALSE;
    if (count >= 0) {
        data[count] = '\0';
        matched = exact ? (count == strlen(expected) && !memcmp(data, expected, count))
                        : strstr(data, expected) != NULL;
    }
    bug("R2 APP %s exit=%ld output_bytes=%ld matched=%d free_before=%llu free_after=%llu largest_before=%llu largest_after=%llu\n",
        name, (long)rc, (long)count, matched, (unsigned long long)before,
        (unsigned long long)after, (unsigned long long)largest, (unsigned long long)last);
}

int main(int argc, char **argv)
{
    const char *cpu = argc > 1 ? argv[1] : "interpreter";
    const char *elastic = argc > 2 ? argv[2] : "0";
    if (!SetVar("M68KEMU_CPU", cpu, strlen(cpu), GVF_GLOBAL_ONLY) ||
        !SetVar("M68KEMU_ELASTIC", elastic, 1, GVF_GLOBAL_ONLY)) {
        bug("R2 DONE application-settings-unavailable\n");
        return 20;
    }
    M68KEmuBase = OpenLibrary("m68kemu.library", 0);
    if (!M68KEmuBase) {
        bug("R2 DONE library-unavailable\n");
        return 20;
    }
    const char *name = argc > 3 ? argv[3] : "";
    bug("R2 APP BEGIN cpu=%s elastic=%s app=%s\n", cpu, elastic, name);
    if (!strcmp(name, "make")) {
        char arguments[] = "-rR -f SYS:C/R2Makefile all\n";
        run(name, "SYS:C/GNUMake", arguments, "RAM:r2-make.out", "2\n", TRUE);
    } else if (!strcmp(name, "makeinfo")) {
        char arguments[] = "--no-validate --no-split -o RAM:r2-texinfo.out SYS:C/R2Manual\n";
        run(name, "SYS:C/MakeInfo", arguments, "RAM:r2-texinfo.out",
            "A small manual generated in the 68k guest.", FALSE);
    }
    report_engine();
    CloseLibrary(M68KEmuBase);
    bug("R2 DONE applications\n");
    return 0;
}
