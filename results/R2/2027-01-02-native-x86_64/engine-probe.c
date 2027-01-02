#include <aros/debug.h>
#include <dos/var.h>
#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/m68kemu.h>
#include <string.h>

#include "engine-log.h"

struct Library *M68KEmuBase;

int main(int argc, char **argv)
{
    const char *engine = argc > 1 ? argv[1] : "interpreter";
    const char *elastic = argc > 2 ? argv[2] : "0";
    if (!SetVar("M68KEMU_CPU", engine, strlen(engine), GVF_GLOBAL_ONLY) ||
        !SetVar("M68KEMU_ELASTIC", elastic, 1, GVF_GLOBAL_ONLY) ||
        !SetVar("M68KEMU_TRACE", "on", 2, GVF_GLOBAL_ONLY)) {
        bug("R2 DONE engine-settings-unavailable\n");
        return 20;
    }
    M68KEmuBase = OpenLibrary("m68kemu.library", 0);
    if (!M68KEmuBase) {
        bug("R2 DONE library-unavailable\n");
        return 20;
    }

    bug("R2 ENGINE BEGIN cpu=%s elastic=%s\n", engine, elastic);
    LONG rc = RunFile("SYS:C/R2Stack", 0, "", 0);
    bug("R2 ENGINE stack exit=%ld\n", (long)rc);
    rc = RunFile("SYS:C/R2Mem", 0, "", 0);
    bug("R2 ENGINE memory exit=%ld\n", (long)rc);
    report_engine();
    CloseLibrary(M68KEmuBase);
    DeleteVar("M68KEMU_TRACE", GVF_GLOBAL_ONLY);
    bug("R2 DONE engine-diagnostic\n");
    return 0;
}
