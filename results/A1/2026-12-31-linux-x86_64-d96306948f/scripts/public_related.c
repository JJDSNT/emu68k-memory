/* Original B05 public-API check: RunFile releases its root while a guest child lives. */
#include <exec/types.h>
#include <exec/memory.h>
#include <proto/exec.h>
#include <proto/dos.h>
#include <proto/m68kemu.h>
#include <stdio.h>
struct Library *M68KEmuBase;
int main(void) {
    setvbuf(stdout,NULL,_IONBF,0);
    M68KEmuBase=OpenLibrary("m68kemu.library",1);
    if (!M68KEmuBase) return 20;
    int failed=0;
    for (int r=0;r<5;++r) {
        unsigned opens=M68KEmuBase->lib_OpenCnt;
        ULONG before=AvailMem(MEMF_ANY), low_before=AvailMem(MEMF_31BIT);
        LONG rc=RunFile("SYS:Fixtures/related",0,"",0);
        unsigned held=M68KEmuBase->lib_OpenCnt;
        ULONG after_root=AvailMem(MEMF_ANY), low_after_root=AvailMem(MEMF_31BIT);
        for (int n=0;n<500 && M68KEmuBase->lib_OpenCnt>opens;++n) Delay(1);
        Delay(2);
        unsigned final=M68KEmuBase->lib_OpenCnt;
        ULONG after_child=AvailMem(MEMF_ANY), low_after_child=AvailMem(MEMF_31BIT);
        printf("PUBLIC_RELATED rep=%d rc=%ld expected=42 opens_before=%u opens_after_root=%u opens_final=%u before=%lu low_before=%lu after_root=%lu low_after_root=%lu after_child=%lu low_after_child=%lu\n",
            r,(long)rc,opens,held,final,(unsigned long)before,(unsigned long)low_before,
            (unsigned long)after_root,(unsigned long)low_after_root,
            (unsigned long)after_child,(unsigned long)low_after_child);
        if (rc!=42 || held<=opens || final!=opens) failed=1;
    }
    CloseLibrary(M68KEmuBase);
    printf("A1_PUBLIC_RELATED %s\n",failed ? "FAIL" : "PASS");
    return failed ? 20 : 0;
}
