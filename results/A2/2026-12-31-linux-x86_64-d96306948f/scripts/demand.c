/* Original A2 observers, based on the original A1 phase handshake. */
#include "native_common.h"
#define __M68KEMU_NOLIBBASE__
#include "m68kemu_run.c"
#include <dos/dosextens.h>
#include "demand_generated.h"
struct Observe { struct M68KEmuContext *ctx; struct Task *main; const struct Fixture *f; ULONG state,mask; int rep,failed; volatile int done; };
static void sample(struct Observe *o,const char *phase,UQUAD elapsed) {
    struct M68KEmuContext *c=o->ctx;
    printf("DEMAND name=%s rep=%d phase=%s base=%p end=%p native_free=%llu native_low=%llu guest_free=%lu guest_largest=%lu guest_total=%lu live=%lu highwater=%lu elapsed_ns=%llu t_ns=%llu\n",
        o->f->name,o->rep,phase,c?c->mem:NULL,c?c->mem+c->mem_size:NULL,
        (unsigned long long)AvailMem(MEMF_ANY),(unsigned long long)AvailMem(MEMF_31BIT),
        (unsigned long)(c?M68KEmu_HeapAvail(c,0):0),(unsigned long)(c?M68KEmu_HeapAvail(c,MEMF_LARGEST):0),
        (unsigned long)(c?M68KEmu_HeapAvail(c,MEMF_TOTAL):0),(unsigned long)(c?m68k_read32(c,o->state+8):0),
        (unsigned long)(c?m68k_read32(c,o->state+12):0),(unsigned long long)elapsed,(unsigned long long)a2_ns());
}
static LONG observer(void) {
    struct Observe *o=((struct Process *)FindTask(NULL))->pr_Task.tc_UserData;
    const char *names[]={"before_alloc","allocated","transformed","alternate_free","reused","all_free"};
    for(int phase=1;phase<=6;++phase) {
        ULONG actual=0;
        for(int n=0;n<500;++n) { actual=m68k_read32(o->ctx,o->state); if(actual==(ULONG)phase||actual==99) break; Delay(1); }
        if(actual!=(ULONG)phase) { printf("DEMAND_ERROR name=%s rep=%d expected=%d actual=%lu\n",o->f->name,o->rep,phase,(unsigned long)actual); o->failed=1; Signal(o->main,o->mask); break; }
        sample(o,names[phase-1],0);
        int counters=1,markers=1,roundtrip=1;
        for(int i=0;i<3;++i) if(m68k_read32(o->ctx,o->state+32+i*4)!=M68KEmu_HeapAvail(o->ctx,i==0?0:i==1?MEMF_LARGEST:MEMF_TOTAL)) counters=0;
        if(phase==3||phase==4||phase==5) for(ULONG i=0;i<o->f->count;++i) {
            ULONG p=m68k_read32(o->ctx,o->state+16+4*i); if(!p) continue;
            if(p>o->ctx->mem_size || o->f->size>o->ctx->mem_size-p) { markers=0; continue; }
            for(ULONG j=0;j<o->f->size;j+=4096) if(m68k_read32(o->ctx,p+j)!=0x11223344) markers=0;
            if(m68k_read32(o->ctx,p+o->f->size-4)!=0x11223344) markers=0;
            if(host_to_m68k(o->ctx,m68k_to_host(o->ctx,p))!=p) roundtrip=0;
        }
        printf("DEMAND_CHECK name=%s rep=%d phase=%d counters=%d page_markers=%d pointer_roundtrip=%d\n",o->f->name,o->rep,phase,counters,markers,roundtrip);
        if(!counters||!markers||!roundtrip) o->failed=1;
        Signal(o->main,o->mask);
    }
    o->done=1; return 0;
}
int main(void) {
    if(!a2_init()) return 20;
    struct M68KEmuLibBase *base=(struct M68KEmuLibBase *)OpenLibrary("m68kemu.library",1); if(!base) return 20;
    int failed=0;
    for(unsigned which=0;which<sizeof(fixtures)/sizeof(*fixtures)&&!failed;++which) for(int rep=0;rep<5&&!failed;++rep) {
        const struct Fixture *f=fixtures+which; UBYTE image[8192]; char path[100]; snprintf(path,sizeof(path),"SYS:Fixtures/demand-%s",f->name);
        BPTR file=Open(path,MODE_OLDFILE); LONG length=file?Read(file,image,sizeof(image)):-1; if(file) Close(file);
        if(length<=0) { failed=1; break; }
        struct Observe o={.main=FindTask(NULL),.f=f,.rep=rep}; sample(&o,"before_create",0);
        UQUAD before=AvailMem(MEMF_ANY),t=a2_ns(); o.ctx=M68KEmu_CreateContext(base);
        if(!o.ctx) { failed=1; break; }
        /* No guest state before loading; initialized hunk state is read only later. */
        ULONG entry=M68KEmu_LoadHunksFromMemory(o.ctx,image,length); o.state=entry+f->state;
        sample(&o,"after_create_load",a2_ns()-t);
        BYTE bit=AllocSignal(-1); if(!entry||bit<0) { m68k_context_release(o.ctx); failed=1; break; }
        o.mask=1UL<<bit; m68k_write32(o.ctx,o.state+4,o.mask);
        struct Process *watch=CreateNewProcTags(NP_Entry,(IPTR)observer,NP_Name,(IPTR)"A2DemandObserver",NP_UserData,(IPTR)&o,
            NP_StackSize,131072,NP_Output,(IPTR)Output(),NP_CloseOutput,FALSE,NP_Error,(IPTR)Output(),NP_CloseError,FALSE,TAG_DONE);
        if(!watch) { FreeSignal(bit); m68k_context_release(o.ctx); failed=1; break; }
        t=a2_ns(); LONG rc=setup_and_execute(o.ctx,entry,"",0,0,f->name,BNULL,base); UQUAD execution=a2_ns()-t;
        for(int n=0;n<500&&(!o.done||FindTask("A2DemandObserver"));++n) Delay(1);
        if(!o.done||FindTask("A2DemandObserver")) { printf("A2_DEMAND verdict=FAIL reason=observer_lifecycle\n"); return 20; }
        FreeSignal(bit); sample(&o,"after_execution",execution);
        printf("DEMAND_RESULT name=%s rep=%d rc=%ld highwater=%lu observer_failed=%d engine=%d\n",f->name,rep,(long)rc,
            (unsigned long)m68k_read32(o.ctx,o.state+12),o.failed,(int)o.ctx->eng_run);
        t=a2_ns(); m68k_context_release(o.ctx); o.ctx=NULL; sample(&o,"after_teardown",a2_ns()-t);
        LONG delta=(LONG)(before-AvailMem(MEMF_ANY));
        printf("DEMAND_FINAL name=%s rep=%d native_delta=%ld verdict=%s\n",f->name,rep,(long)delta,rc==42&&!o.failed?"PASS":"FAIL");
        if(rc!=42||o.failed) failed=1;
    }
    CloseLibrary((struct Library *)base); a2_done(); printf("A2_DEMAND verdict=%s\n",failed?"FAIL":"PASS"); return failed?20:0;
}
