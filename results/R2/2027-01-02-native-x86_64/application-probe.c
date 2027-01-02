#include <aros/debug.h>
#include <dos/dosextens.h>
#include <dos/var.h>
#include <exec/memory.h>
#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/m68kemu.h>
#include <string.h>

#include "engine-log.h"

struct Library *M68KEmuBase;

static void probe_open_from_lock(const char *path)
{
    BPTR lock = Lock(path, SHARED_LOCK);
    BPTR stream = lock ? OpenFromLock(lock) : BNULL;
    bug("R2 APP OPEN-FROM-LOCK path=%s lock=%p stream=%p error=%ld\n",
        path, (APTR)(IPTR)lock, (APTR)(IPTR)stream, (long)IoErr());
    if (stream)
        Close(stream);
    else if (lock)
        UnLock(lock);
}

static BOOL stage_in_ram(const char *source, const char *target)
{
    char data[1024];
    BPTR input = Open(source, MODE_OLDFILE);
    if (!input)
        return FALSE;
    LONG count = Read(input, data, sizeof(data));
    Close(input);
    if (count <= 0 || count == sizeof(data))
        return FALSE;
    BPTR output = Open(target, MODE_NEWFILE);
    if (!output)
        return FALSE;
    BOOL copied = Write(output, data, count) == count;
    Close(output);
    return copied;
}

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
        BPTR capture = Open("RAM:r2-application.log", MODE_NEWFILE);
        if (capture) {
            struct Process *process = (struct Process *)FindTask(NULL);
            BPTR error_stream = process->pr_CES;
            BPTR output_stream = SelectOutput(capture);
            process->pr_CES = capture;
            rc = RunCommand(seg, 262144, arguments, strlen(arguments));
            process->pr_CES = error_stream;
            SelectOutput(output_stream);
            Close(capture);
        } else {
            bug("R2 APP capture-unavailable\n");
        }
        UnLoadSeg(seg);
    }
    BPTR capture = Open("RAM:r2-application.log", MODE_OLDFILE);
    if (capture) {
        LONG length = Read(capture, data, sizeof(data) - 1);
        Close(capture);
        if (length > 0) {
            data[length] = '\0';
            bug("R2 APP CONSOLE %s\n", data);
        }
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
    } else if (!strcmp(name, "makeinfo-relative") || !strcmp(name, "makeinfo-trace")) {
        BPTR dir = Lock("SYS:C", SHARED_LOCK);
        if (dir) {
            BPTR old = CurrentDir(dir);
            if (!strcmp(name, "makeinfo-trace")) {
                BPTR witness = Open("R2Manual", MODE_OLDFILE);
                bug("R2 APP native-input=%p error=%ld\n", (APTR)(IPTR)witness, (long)IoErr());
                if (witness)
                    Close(witness);
                SetVar("M68KEMU_TRACE", "on", 2, GVF_GLOBAL_ONLY);
            }
            char arguments[] = "--no-validate --no-split -o R2Info.out R2Manual\n";
            run("makeinfo", "MakeInfo", arguments, "R2Info.out",
                "A small manual generated in the 68k guest.", FALSE);
            CurrentDir(old);
            UnLock(dir);
        } else {
            bug("R2 APP working-directory-unavailable\n");
        }
    } else if (!strcmp(name, "makeinfo-ram") || !strcmp(name, "make-ram") ||
               !strcmp(name, "make-watchdog")) {
        BOOL makeinfo = !strcmp(name, "makeinfo-ram");
        const char *fat_input = makeinfo ? "SYS:C/R2Manual" : "SYS:C/R2Makefile";
        const char *ram_input = makeinfo ? "RAM:R2Manual" : "RAM:R2Makefile";
        if (stage_in_ram(fat_input, ram_input)) {
            probe_open_from_lock(fat_input);
            probe_open_from_lock(ram_input);
            BPTR dir = Lock("RAM:", SHARED_LOCK);
            if (dir) {
                BPTR old = CurrentDir(dir);
                if (makeinfo) {
                    char arguments[] = "--no-validate --no-split -o R2Info.out R2Manual\n";
                    run("makeinfo", "SYS:C/MakeInfo", arguments, "R2Info.out",
                        "A small manual generated in the 68k guest.", FALSE);
                } else {
                    char arguments[] = "-rR -f R2Makefile all\n";
                    if (!strcmp(name, "make-watchdog"))
                        SetVar("M68KEMU_TRACE", "end", 3, GVF_GLOBAL_ONLY);
                    run("make", "SYS:C/GNUMake", arguments, "RAM:r2-make.out", "2\n", TRUE);
                }
                CurrentDir(old);
                UnLock(dir);
            } else {
                bug("R2 APP working-directory-unavailable\n");
            }
        } else {
            bug("R2 APP ram-input-unavailable\n");
        }
    }
    report_engine();
    CloseLibrary(M68KEmuBase);
    bug("R2 DONE applications\n");
    return 0;
}
