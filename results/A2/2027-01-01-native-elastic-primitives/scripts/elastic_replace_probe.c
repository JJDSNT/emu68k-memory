/* Original bounded primitive observer. No virtual-range owner or guest provider. */
#include <exec/types.h>
#include <exec/memory.h>
#include <devices/timer.h>
#include <aros/kernel.h>
#include <aros/debug.h>
#include <proto/exec.h>
#include <proto/dos.h>
#include <proto/timer.h>
#include <proto/kernel.h>
#include <stdio.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
APTR KernelBase;
struct Device *TimerBase;
#define PAGE 4096UL
#define WINDOW_BYTES (6*PAGE)
#define DONOR_BYTES (3*PAGE)
#define MAP_FLAGS (MAP_Readable|MAP_Writable|MAP_Executable)
static ULONG hz;
static void emit(const char *format,...) {
    char b[2048]; va_list ap; va_start(ap,format); vsnprintf(b,sizeof(b),format,ap); va_end(ap); bug("%s",b);
}
static UQUAD ticks(void) { struct EClockVal v; ReadEClock(&v); return ((UQUAD)v.ev_hi<<32)|v.ev_lo; }
struct Snapshot { IPTR free,low; };
static struct Snapshot snap(void) { struct Snapshot s={AvailMem(0),AvailMem(MEMF_31BIT)}; return s; }
static UBYTE *interior(UBYTE *p) { return (UBYTE *)(((IPTR)p+2*PAGE-1)&~(IPTR)(PAGE-1)); }
static void fill(volatile UBYTE *p,UBYTE seed) { for(ULONG i=0;i<PAGE;i++) p[i]=(UBYTE)(seed+i); }
static int check(volatile UBYTE *p,UBYTE seed) { for(ULONG i=0;i<PAGE;i++) if(p[i]!=(UBYTE)(seed+i)) return 0; return 1; }
static void architecture(void) {
#if defined(__aarch64__)
    UQUAD tcr,el; __asm__ volatile("mrs %0, CurrentEL":"=r"(el));
    __asm__ volatile("mrs %0, tcr_el1":"=r"(tcr));
    emit("E_ARCH target=aarch64 current_el=%llu tcr=%016llx va_bits=%llu tg0=%llu\n",(unsigned long long)(el>>2),(unsigned long long)tcr,(unsigned long long)(64-(tcr&63)),(unsigned long long)((tcr>>14)&3));
#elif defined(__x86_64__)
    UQUAD cr4=0; int available=0;
    Forbid(); APTR ssp=SuperState();
    if(ssp) { __asm__ volatile("mov %%cr4,%0":"=r"(cr4)); available=1; UserState(ssp); }
    Permit();
    emit("E_ARCH target=x86_64 control_read=%d cr4=%016llx active_va_bits=%d\n",available,(unsigned long long)cr4,available?((cr4&(1ULL<<12))?57:48):0);
#endif
}
static int flags_probe(int stage) {
    int failed=0;
    for(int virtual=0;virtual<2;virtual++) {
        struct Snapshot before=snap(); ULONG flags=MEMF_PUBLIC|MEMF_NO_EXPUNGE|(virtual?MEMF_VIRTUAL:0);
        UBYTE *p=AllocMem(65536,flags); struct Snapshot during=snap(); int bytes=0;
        if(p) { memset(p,0x6d,65536); bytes=p[0]==0x6d&&p[65535]==0x6d; FreeMem(p,65536); }
        struct Snapshot after=snap(); int ok=p&&bytes&&before.free==after.free&&before.low==after.low;
        emit("E_FLAG stage=%d virtual=%d size=65536 allocated=%d charge=%llu free_before=%llu free_after=%llu low_before=%llu low_after=%llu bytes=%d verdict=%s\n",stage,virtual,p!=NULL,(unsigned long long)(before.free-during.free),(unsigned long long)before.free,(unsigned long long)after.free,(unsigned long long)before.low,(unsigned long long)after.low,bytes,ok?"PASS":"FAIL");
        if(!ok) failed=1;
    }
    IPTR size=((IPTR)1<<32); struct Snapshot before=snap(); IPTR total=AvailMem(MEMF_TOTAL);
    if(total>=size) { emit("E_4G stage=%d status=NOT_RUN reason=budget_not_below_request\n",stage); return 1; }
    APTR p=AllocMem(size,MEMF_VIRTUAL|MEMF_NO_EXPUNGE); struct Snapshot during=snap();
    if(p) FreeMem(p,size);
    struct Snapshot after=snap();
    emit("E_4G stage=%d request_bytes=%llu native_total=%llu returned=%d charge=%llu recovery=%d reservation_verdict=%s\n",stage,(unsigned long long)size,(unsigned long long)total,p!=NULL,(unsigned long long)(before.free-during.free),before.free==after.free,p?"UNEXPECTED":"UNAVAILABLE_IN_ALLOC_MEM_FLAG_PATH");
    return failed||p!=NULL||before.free!=after.free;
}
static int cycle(int stage,int rep) {
    struct Snapshot s[13]; memset(s,0,sizeof(s));
    const char *names[]={"before","window","warm","donors","mapped_a","mapped_b","unmapped_b","freed_b","reuse","new_b","rebacked","restored","end"};
    UBYTE *raw=NULL,*ra=NULL,*rb=NULL,*reuse=NULL,*w=NULL,*a=NULL,*b=NULL; IPTR oldb=0,newb=0;
    int gate=0,paired=0,crossed=0,stable=0,unmapped=0,rebacked=0,restored=0,failed=0,witness_ok=0;
    IPTR translated=0,freed_delta=0,warm_retained=0; UQUAD map_ticks=0,unmap_ticks=0,reback_ticks=0;
    s[0]=snap(); raw=AllocMem(WINDOW_BYTES,MEMF_PUBLIC|MEMF_CLEAR|MEMF_NO_EXPUNGE); s[1]=snap();
    if(!raw) { failed=1; goto cleanup; }
    w=interior(raw); raw[0]=0x5a; raw[WINDOW_BYTES-1]=0xa5;
    gate=KrnMapGlobal(w,w,2*PAGE,MAP_FLAGS)!=0; s[2]=snap(); warm_retained=s[1].free-s[2].free;
    if(!gate) { failed=1; goto cleanup; }
    ra=AllocMem(DONOR_BYTES,MEMF_PUBLIC|MEMF_CLEAR|MEMF_NO_EXPUNGE);
    rb=AllocMem(DONOR_BYTES,MEMF_PUBLIC|MEMF_CLEAR|MEMF_NO_EXPUNGE); s[3]=snap();
    if(!ra||!rb) { failed=1; goto cleanup; }
    a=interior(ra); b=interior(rb); oldb=(IPTR)b;
    fill(a,0x11); fill(b,0x77);
    UQUAD t=ticks(); int ok=KrnMapGlobal(w,a,PAGE,MAP_FLAGS)!=0; map_ticks=ticks()-t; s[4]=snap();
    if(!ok) { failed=1; goto cleanup; }
    if(!check(w,0x11)) { failed=1; goto cleanup; }
    t=ticks(); ok=KrnMapGlobal(w+PAGE,b,PAGE,MAP_FLAGS)!=0; map_ticks+=ticks()-t; s[5]=snap();
    if(!ok) { failed=1; goto cleanup; }
    paired=check(w,0x11)&&check(w+PAGE,0x77)&&a!=b&&b!=a+PAGE;
    w[PAGE-1]=0x3a; w[PAGE]=0xc7;
    crossed=a[PAGE-1]==0x3a&&b[0]==0xc7;
    translated=(IPTR)KrnVirtualToPhysical(w);
    t=ticks(); unmapped=KrnUnmapGlobal(w+PAGE,PAGE)!=0; unmap_ticks=ticks()-t; s[6]=snap();
    if(!unmapped) { failed=1; goto cleanup; }
    /* The hole is never accessed. No task/device/engine holds a donor reference. */
    stable=w[0]==0x11&&w[PAGE-1]==0x3a;
    FreeMem(rb,DONOR_BYTES); rb=NULL; s[7]=snap(); freed_delta=s[7].free-s[6].free;
    reuse=AllocMem(DONOR_BYTES,MEMF_PUBLIC|MEMF_CLEAR|MEMF_NO_EXPUNGE); s[8]=snap();
    if(!reuse) { failed=1; goto cleanup; }
    fill(interior(reuse),0xe5);
    rb=AllocMem(DONOR_BYTES,MEMF_PUBLIC|MEMF_CLEAR|MEMF_NO_EXPUNGE); s[9]=snap();
    if(!rb) { failed=1; goto cleanup; }
    b=interior(rb); newb=(IPTR)b;
    int zero=1; for(ULONG i=0;i<PAGE;i++) if(b[i]) zero=0;
    fill(b,0x99);
    t=ticks(); rebacked=KrnMapGlobal(w+PAGE,b,PAGE,MAP_FLAGS)!=0; reback_ticks=ticks()-t; s[10]=snap();
    if(!rebacked) { failed=1; goto cleanup; }
    stable=stable&&w[0]==0x11&&w[PAGE-1]==0x3a&&check(w+PAGE,0x99)&&zero;
    witness_ok=(IPTR)interior(reuse)==oldb&&newb!=oldb&&check(interior(reuse),0xe5);
    w[PAGE]=0xb6; witness_ok=witness_ok&&b[0]==0xb6&&check(interior(reuse),0xe5);
    if(!witness_ok||!paired||!crossed||!stable||freed_delta<DONOR_BYTES||raw[0]!=0x5a||raw[WINDOW_BYTES-1]!=0xa5) failed=1;
cleanup:
    if(w) restored=KrnMapGlobal(w,w,2*PAGE,MAP_FLAGS)!=0;
    else restored=1;
    s[11]=snap();
    if(restored) { if(rb) FreeMem(rb,DONOR_BYTES); if(ra) FreeMem(ra,DONOR_BYTES); if(reuse) FreeMem(reuse,DONOR_BYTES); if(raw) FreeMem(raw,WINDOW_BYTES); }
    else failed=1; /* retain on failed restoration rather than free live aliases */
    s[12]=snap();
    emit("E_REPLACEMENT stage=%d rep=%d old_b=%p new_b=%p witness=%p distinct=%d alias_isolated=%d\n",stage,rep,(void *)oldb,(void *)newb,reuse?interior(reuse):NULL,newb!=oldb,witness_ok);
    for(int i=0;i<13;i++) emit("E_SNAPSHOT stage=%d rep=%d phase=%s free=%llu low=%llu\n",stage,rep,names[i],(unsigned long long)s[i].free,(unsigned long long)s[i].low);
    emit("E_RESULT stage=%d rep=%d window=%p phys_a=%p phys_b1=%p phys_b2=%p window_bytes=%lu donor_bytes=%lu gate=%d paired=%d crossed=%d unmapped=%d freed_delta=%llu rebacked=%d stable=%d restored=%d translation=%p translation_matches=%d warm_retained=%lld final_retained=%lld map_ticks=%llu unmap_ticks=%llu reback_ticks=%llu verdict=%s\n",stage,rep,w,a,(void *)oldb,(void *)newb,(unsigned long)WINDOW_BYTES,(unsigned long)DONOR_BYTES,gate,paired,crossed,unmapped,(unsigned long long)freed_delta,rebacked,stable,restored,(void *)translated,translated==(IPTR)a,(long long)warm_retained,(long long)(s[0].free-s[12].free),(unsigned long long)map_ticks,(unsigned long long)unmap_ticks,(unsigned long long)reback_ticks,failed?"FAIL":"PASS");
    return failed;
}
int main(int argc,char **argv) {
    if(argc>1&&!strcmp(argv[1],"done")) { emit("A2_ELASTIC_PIPELINE_COMPLETE\n"); return 0; }
    int repeats=argc>1?atoi(argv[1]):5; if(repeats!=5&&repeats!=30) return 20;
    KernelBase=OpenResource("kernel.resource");
    struct MsgPort *port=CreateMsgPort();
    struct timerequest *timer=port?(struct timerequest *)CreateIORequest(port,sizeof(*timer)):NULL;
    if(!KernelBase||!timer||OpenDevice("timer.device",UNIT_VBLANK,(struct IORequest *)timer,0)) { emit("A2_ELASTIC_BLOCKED reason=resource_timer\n"); if(timer)DeleteIORequest((struct IORequest *)timer); if(port)DeleteMsgPort(port); return 20; }
    TimerBase=timer->tr_node.io_Device; struct EClockVal v; hz=ReadEClock(&v);
    emit("A2_ELASTIC_BEGIN repeats=%d cpus=%lu hz=%lu pointer_bytes=%lu window_ownership=PHYSICALLY_CHARGED\n",repeats,(unsigned long)KrnGetCPUCount(),(unsigned long)hz,(unsigned long)sizeof(APTR));
    architecture(); int failed=0;
#if defined(__x86_64__)
    if(KrnIsSuper()) { emit("A2_ELASTIC_BLOCKED reason=requires_normal_user_mapping_context\n"); failed=1; }
#endif
    if(!failed) failed=flags_probe(repeats);
    for(int i=0;i<repeats&&!failed;i++) failed=cycle(repeats,i);
    CloseDevice((struct IORequest *)timer); DeleteIORequest((struct IORequest *)timer); DeleteMsgPort(port);
    emit("A2_ELASTIC_COMPLETE repeats=%d verdict=%s sparse_reservation=NOT_RUN\n",repeats,failed?"FAIL":"PASS"); return failed?20:0;
}
