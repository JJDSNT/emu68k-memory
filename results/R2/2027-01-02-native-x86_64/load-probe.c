#include <aros/debug.h>
#include <exec/execbase.h>
#include <proto/dos.h>
#include <proto/exec.h>

/* Native original module's __LIBS_LIST__, in initialization order. */
static const struct {
    CONST_STRPTR name;
    ULONG minimum;
} requirements[] = {
    {"posixc.library", 0}, {"stdcio.library", 0}, {"stdc.library", 0},
    {"keymap.library", 36}, {"expansion.library", 36},
    {"commodities.library", 36}, {"diskfont.library", 34},
    {"asl.library", 50}, {"datatypes.library", 45},
    {"cybergraphics.library", 51}, {"workbench.library", 44},
    {"icon.library", 44}, {"intuition.library", 50}, {"gadtools.library", 39},
    {"layers.library", 50}, {"iffparse.library", 33}, {"graphics.library", 40},
    {"locale.library", 39}, {"dos.library", 50}, {"utility.library", 50},
};

int main(void)
{
    struct Library *emu = OpenLibrary("m68kemu.library", 0);
    bug("R2 EMU base=%p exec_version=%u\n", emu, (unsigned)SysBase->LibNode.lib_Version);
    if (emu)
        CloseLibrary(emu);
    for (unsigned i = 0; i < sizeof(requirements) / sizeof(requirements[0]); ++i) {
        struct Library *base = OpenLibrary(requirements[i].name, requirements[i].minimum);
        if (base) {
            bug("R2 REQUIRED name=%s min=%lu version=%u\n", requirements[i].name,
                (unsigned long)requirements[i].minimum, (unsigned)base->lib_Version);
            CloseLibrary(base);
        } else {
            bug("R2 REQUIRED name=%s min=%lu unavailable\n", requirements[i].name,
                (unsigned long)requirements[i].minimum);
        }
    }
    bug("R2 DONE load-diagnostic\n");
    return 0;
}
