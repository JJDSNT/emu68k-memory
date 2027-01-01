/* Original bounded standalone capability observer; no hostlib or mapping call. */
#include <exec/types.h>
#include <exec/memory.h>
#include <exec/execbase.h>
#include <exec/memheaderext.h>
#include <devices/timer.h>
#include <aros/kernel.h>
#include <aros/debug.h>
#include <proto/exec.h>
#include <proto/dos.h>
#include <proto/timer.h>
#include <proto/kernel.h>
#include <utility/tagitem.h>
#include <stdio.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
struct Device *TimerBase;
APTR KernelBase;
static ULONG hz;
static void emit(const char *format,...) {
    char line[1536]; va_list args; va_start(args,format); vsnprintf(line,sizeof(line),format,args); va_end(args);
    bug("%s",line);
}
static UQUAD tick(void) { struct EClockVal value; ReadEClock(&value); return ((UQUAD)value.ev_hi<<32)|value.ev_lo; }
int main(int argc,char **argv) {
    int repeats=argc>1?atoi(argv[1]):5;
    if(repeats<1||repeats>30) return 20;
    struct MsgPort *port=CreateMsgPort();
    struct timerequest *timer=port?(struct timerequest *)CreateIORequest(port,sizeof(*timer)):NULL;
    if(!timer||OpenDevice("timer.device",UNIT_VBLANK,(struct IORequest *)timer,0)) {
        emit("A2_NATIVE verdict=BLOCKED reason=timer\n");
        if(timer) DeleteIORequest((struct IORequest *)timer);
        if(port) DeleteMsgPort(port);
        return 20;
    }
    TimerBase=timer->tr_node.io_Device; struct EClockVal first; hz=ReadEClock(&first);
    KernelBase=OpenResource("kernel.resource");
    emit("A2_NATIVE_BEGIN observer_source=d96306948f os_source=reported_8ccf1f6826 target=raspi-aarch64-smp runtime=standalone clock=ReadEClock hz=%lu pointer_bytes=%lu repeats=%d cpu_count=%lu\n",(unsigned long)hz,(unsigned long)sizeof(void *),repeats,(unsigned long)(KernelBase?KrnGetCPUCount():0));
    UQUAD last=tick(),start=last,min=~(UQUAD)0,max=0; int zeros=0,backward=0;
    for(int i=0;i<20000;++i) { UQUAD now=tick(); if(now<last) ++backward; else if(now==last) ++zeros; else { UQUAD d=now-last; if(d<min) min=d; if(d>max) max=d; } last=now; }
    emit("NATIVE_CLOCK reads=20000 hz=%lu zero=%d backward=%d min_positive_ticks=%llu max_ticks=%llu total_ticks=%llu\n",(unsigned long)hz,zeros,backward,(unsigned long long)(min==~(UQUAD)0?0:min),(unsigned long long)max,(unsigned long long)(last-start));
    ULONG page=0xa5a5a5a5; IPTR pagefree=(IPTR)-1,pagetotal=(IPTR)-1;
    /* Page-size-only does not traverse/cast active native MemHeaders. Do not
       query legacy page-budget statistics before allocator compatibility. */
    struct TagItem query[]={{KMS_PageSize,(IPTR)&page},{TAG_DONE,0}};
    ULONG stat=KernelBase?KrnStatMemoryA(0,query):0;
    if(stat) emit("NATIVE_PAGE_STAT available=1 page_bytes=%lu free=NA total=NA reason=page_budget_compatibility_unestablished\n",(unsigned long)page);
    else emit("NATIVE_PAGE_STAT available=0 page_bytes=NA free=NA total=NA sentinel_unchanged=%d no_page_alloc_calls=1\n",page==0xa5a5a5a5&&pagefree==(IPTR)-1&&pagetotal==(IPTR)-1);
    /* Public startup descriptions; advisory counters may change on another CPU.
       Forbid scopes this task and is not a global SMP allocator lock. */
    struct ExecBase *eb=(struct ExecBase *)SysBase;
    Forbid();
    struct MemHeader *mh;
    ForeachNode(&eb->MemList,mh) emit("NATIVE_HEADER base=%p lower=%p upper=%p attributes=%lu managed=%d free=%llu\n",mh,mh->mh_Lower,mh->mh_Upper,(unsigned long)mh->mh_Attributes,IsManagedMem(mh),(unsigned long long)mh->mh_Free);
    Permit();
    int failed=0,blocked=0;
    UBYTE *warm=AllocMem(65536,MEMF_CLEAR); if(!warm) { emit("A2_NATIVE verdict=BLOCKED reason=warm_alloc\n"); blocked=1; goto finish; } FreeMem(warm,65536);
    emit("NATIVE_WARM free=%llu low=%llu\n",(unsigned long long)AvailMem(0),(unsigned long long)AvailMem(MEMF_31BIT));
    ULONG sizes[]={4096,65536,1048576},flags[]={0,MEMF_31BIT};
    for(int f=0;f<2;++f) for(int s=0;s<3;++s) for(int rep=0;rep<repeats;++rep) {
        ULONG size=sizes[s]; IPTR before=AvailMem(0),lowbefore=AvailMem(MEMF_31BIT);
        if((UQUAD)size>(UQUAD)before/2) { emit("A2_NATIVE verdict=BLOCKED reason=half_budget\n"); blocked=1; goto finish; }
        UQUAD t=tick(); UBYTE *p=AllocMem(size,flags[f]|MEMF_CLEAR); UQUAD allocated=tick()-t;
        if(!p) { emit("NATIVE_ALLOC rep=%d size=%lu flags=%lu verdict=FAIL reason=allocation\n",rep,(unsigned long)size,(unsigned long)flags[f]); failed=1; continue; }
        IPTR during=AvailMem(0),lowduring=AvailMem(MEMF_31BIT); IPTR address=(IPTR)p;
        int clear=1,markers=1;
        for(ULONG j=0;j<size;++j) if(p[j]) clear=0;
        for(ULONG j=0;j<size;j+=4096) p[j]=(UBYTE)((j/4096+rep)%251+1);
        p[size-1]=0xc3;
        for(ULONG j=0;j<size;j+=4096) if(p[j]!=(UBYTE)((j/4096+rep)%251+1)) markers=0;
        if(p[size-1]!=0xc3) markers=0;
        t=tick(); FreeMem(p,size); UQUAD freed=tick()-t;
        IPTR after=AvailMem(0),lowafter=AvailMem(MEMF_31BIT);
        int accounting=before==after&&lowbefore==lowafter;
        int charged=before>during&&(before-during)>=size;
        emit("NATIVE_ALLOC rep=%d size=%lu flags=%lu base=%p end=%p before=%llu allocated_free=%llu after=%llu low_before=%llu low_allocated=%llu low_after=%llu charge=%llu allocate_ticks=%llu free_ticks=%llu clear=%d markers=%d accounting=%d charged=%d verdict=%s\n",
            rep,(unsigned long)size,(unsigned long)flags[f],(void *)address,(void *)(address+size),(unsigned long long)before,(unsigned long long)during,(unsigned long long)after,
            (unsigned long long)lowbefore,(unsigned long long)lowduring,(unsigned long long)lowafter,(unsigned long long)(before-during),(unsigned long long)allocated,(unsigned long long)freed,clear,markers,accounting,charged,clear&&markers&&accounting&&charged?"PASS":"FAIL");
        if(!clear||!markers||!accounting||!charged) failed=1;
    }
    for(int rep=0;rep<repeats;++rep) {
        IPTR before=AvailMem(0),lowbefore=AvailMem(MEMF_31BIT);
        UBYTE *a=AllocMem(65536,MEMF_CLEAR),*b=AllocMem(65536,MEMF_CLEAR); int marker=0;
        if(a&&b) { a[32768]=0x66; b[32768]=0x77; FreeMem(b,65536); b=NULL; marker=a[32768]==0x66; }
        if(b) FreeMem(b,65536); if(a) FreeMem(a,65536);
        IPTR after=AvailMem(0),lowafter=AvailMem(MEMF_31BIT); int accounting=before==after&&lowbefore==lowafter;
        emit("NATIVE_INDEPENDENT rep=%d remaining_live=%d accounting=%d before=%llu after=%llu verdict=%s\n",rep,marker,accounting,(unsigned long long)before,(unsigned long long)after,marker&&accounting?"PASS":"FAIL");
        if(!marker||!accounting) failed=1;
    }
    emit("NATIVE_RESERVATION common_window=NOT_RUN ownership=UNESTABLISHED no_mapping_calls=1\n");
finish:
    CloseDevice((struct IORequest *)timer); DeleteIORequest((struct IORequest *)timer); DeleteMsgPort(port);
    emit("A2_NATIVE_COMPLETE verdict=%s repeats=%d clock_backward=%d\n",blocked?"BLOCKED":failed?"FAIL":"PASS",repeats,backward);
    return blocked||failed?20:0;
}
