#ifndef R2_ENGINE_LOG_H
#define R2_ENGINE_LOG_H

#include <aros/debug.h>
#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/log.h>
#include <resources/log.h>
#include <string.h>

struct Library *LogResBase;

static void report_engine(void)
{
    LogResBase = OpenResource("log.resource");
    if (!LogResBase) {
        bug("R2 ENGINE log.resource unavailable\n");
        return;
    }

    /* The resource publishes the library's pending entries asynchronously. */
    Delay(10);
    APTR entry = LOGEntry_First;
    logLockEntries(LLF_READ);
    while (logNextEntry(&entry) != (APTR)LOGEntry_Last) {
        char *component = NULL;
        char *message = NULL;
        struct TagItem tags[] = {
            {LOGMA_Component, (IPTR)&component},
            {LOGMA_Entry, (IPTR)&message},
            {TAG_DONE, 0}
        };
        logGetEntryAttrs(entry, tags);
        if (component && message && !strcmp(component, "m68kemu"))
            bug("R2 ENGINE LOG %s\n", message);
    }
    logUnlockEntries(LLF_READ);
}

#endif
