/* Original A2 timing fixture. The included source's Execute call alone is wrapped. */
#include "native_common.h"
#define __M68KEMU_NOLIBBASE__
#include "m68kemu_intern.h"
static LONG a2_execute_timed(struct M68KEmuContext *ctx);
#define M68KEmu_Execute a2_execute_timed
#include "m68kemu_run.c"
#undef M68KEmu_Execute
static UQUAD a2_execute_ns;
static LONG a2_execute_timed(struct M68KEmuContext *ctx) {
    UQUAD start=a2_ns(); LONG rc=M68KEmu_Execute(ctx); a2_execute_ns+=a2_ns()-start; return rc;
}
int main(int argc,char **argv) {
    if(!a2_init()) return 20;
    a2_calibrate();
    if(!a2_clock_read || a2_clock_error) { printf("A2_TIMING verdict=BLOCKED reason=clock\n"); a2_done(); return 20; }
    struct M68KEmuLibBase *base=(struct M68KEmuLibBase *)OpenLibrary("m68kemu.library",1);
    if(!base) { a2_done(); return 20; }
    const char *names[]={"minimal","cpu","service"};
    int failed=0;
    for(int which=0;which<3;++which) {
        UBYTE image[4096]; char path[100]; snprintf(path,sizeof(path),"SYS:Fixtures/%s",names[which]);
        BPTR f=Open(path,MODE_OLDFILE); LONG length=f ? Read(f,image,sizeof(image)) : -1; if(f) Close(f);
        if(length<=0) { failed=1; continue; }
        for(int rep=0;rep<3;++rep) {
            UQUAD before_free=AvailMem(MEMF_ANY),before_low=AvailMem(MEMF_31BIT);
            UQUAD start=a2_ns(); struct M68KEmuContext *ctx=M68KEmu_CreateContext(base); UQUAD create=a2_ns()-start;
            if(!ctx) { printf("FAIL workload=%s reason=create\n",names[which]); failed=1; continue; }
            IPTR arena=(IPTR)ctx->mem;
            LONG selected=m68k_engine_select(ctx);
            start=a2_ns(); ULONG entry=selected<0 ? 0 : M68KEmu_LoadHunksFromMemory(ctx,image,length); UQUAD load=a2_ns()-start;
            a2_execute_ns=0; start=a2_ns();
            LONG rc=entry ? setup_and_execute(ctx,entry,"",0,0,names[which],BNULL,base) : -1;
            UQUAD setup_execute=a2_ns()-start;
            ULONG free_guest=M68KEmu_HeapAvail(ctx,MEMF_ANY),largest=M68KEmu_HeapAvail(ctx,MEMF_LARGEST),total=M68KEmu_HeapAvail(ctx,MEMF_TOTAL);
            int engine=ctx->eng_run; ULONG alive=ctx->alive;
            start=a2_ns(); m68k_context_release(ctx); UQUAD release=a2_ns()-start;
            UQUAD after_free=AvailMem(MEMF_ANY),after_low=AvailMem(MEMF_31BIT);
            LONG expected=which==1 ? 2147450880 : 42;
            int ok=rc==expected && !engine && alive==1 && setup_execute>=a2_execute_ns && !a2_clock_error;
            printf("TIMING workload=%s rep=%d base=%p end=%p arena_bytes=33554432 create_ns=%llu load_ns=%llu setup_ns=%llu execute_ns=%llu teardown_ns=%llu before_free=%llu after_free=%llu before_low=%llu after_low=%llu guest_free=%lu guest_largest=%lu guest_total=%lu rc=%ld expected=%ld engine=%d alive=%lu verdict=%s\n",
                names[which],rep,(void *)arena,(void *)(arena+M68KEMU_MEM_SIZE),(unsigned long long)create,(unsigned long long)load,
                (unsigned long long)(setup_execute-a2_execute_ns),(unsigned long long)a2_execute_ns,(unsigned long long)release,
                (unsigned long long)before_free,(unsigned long long)after_free,(unsigned long long)before_low,(unsigned long long)after_low,
                (unsigned long)free_guest,(unsigned long)largest,(unsigned long)total,(long)rc,(long)expected,engine,(unsigned long)alive,ok ? "PASS" : "FAIL");
            if(!ok) failed=1;
        }
    }
    CloseLibrary((struct Library *)base);
    printf("A2_TIMING verdict=%s\n",failed ? "FAIL" : "PASS"); a2_done(); return failed ? 20 : 0;
}
