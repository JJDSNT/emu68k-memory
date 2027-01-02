#include <aros/debug.h>
#include <aros/kernel.h>
#include <aros/libcall.h>
#include <exec/memory.h>
#include <devices/timer.h>
#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/kernel.h>
#include <proto/timer.h>
#include <string.h>
#include "private.h"

APTR KernelBase;
struct Device *TimerBase;
static unsigned failures;

static int invoke(IPTR op, IPTR base, IPTR size, IPTR offset)
{
    struct A3Request req = {op, base, size, offset, 0};
    return AROS_LC1(int, KrnA3Fixture, AROS_LCA(void *, &req, A0),
                    APTR, KernelBase, 72, Kernel);
}

static void expect(const char *name, int ok)
{
    if (!ok) ++failures;
    bug("A3 CHECK %s %s\n", name, ok ? "PASS" : "FAIL");
}

static UQUAD tick(void)
{
    struct EClockVal v;
    ReadEClock(&v);
    return ((UQUAD)v.ev_hi << 32) | v.ev_lo;
}

static void ordinary(unsigned sample)
{
    static const IPTR sizes[] = {128, 4096, 65536, 1048576};
    IPTR before = AvailMem(0), largest = AvailMem(MEMF_LARGEST);
    unsigned bad = 0;
    UQUAD start = tick();
    for (unsigned i = 0; i < 256; ++i) {
        IPTR n = sizes[i % 4];
        volatile UBYTE *p = AllocMem(n, MEMF_CLEAR | MEMF_NO_EXPUNGE);
        if (!p) { ++bad; continue; }
        if (p[0] || p[n-1]) ++bad;
        p[0] = p[n-1] = 91;
        FreeMem((APTR)p, n);
    }
    UQUAD elapsed = tick() - start;
    bug("A3 ORD sample=%u n=256 bad=%u ticks=%llu before=%llu after=%llu largest_before=%llu largest_after=%llu\n",
        sample, bad, (unsigned long long)elapsed, (unsigned long long)before,
        (unsigned long long)AvailMem(0), (unsigned long long)largest,
        (unsigned long long)AvailMem(MEMF_LARGEST));
    if (bad) ++failures;
}

static volatile ULONG worker_ready, worker_stop, worker_done;
static ULONG worker_result, worker_cpu;
#define COMPETING (A3_BASE + (16UL << 30))

static void reserve_worker(void)
{
    worker_cpu = KrnGetCPUNumber();
    worker_result = invoke(A3_RESERVE, COMPETING, A3_PAGE, 0);
    __atomic_store_n(&worker_ready, 1, __ATOMIC_RELEASE);
    while (!__atomic_load_n(&worker_stop, __ATOMIC_ACQUIRE)) Wait(1UL << 15);
    if (worker_result == A3_OK)
        worker_result = invoke(A3_RELEASE, COMPETING, 0, 0);
    __atomic_store_n(&worker_done, 1, __ATOMIC_RELEASE);
    Wait(0);
}

static void concurrency(void)
{
    if (KrnGetCPUCount() < 2) { expect("A3.4-two-cpus",0); return; }
    cpumask_t *mask = KrnAllocCPUMask();
    if (!mask) { expect("A3.4-worker-mask",0); return; }
    KrnClearCPUMask(mask);
    KrnGetCPUMask(1, mask);
    struct Task *worker = NewCreateTask(TASKTAG_NAME, (IPTR)"a3-competitor",
        TASKTAG_PC, (IPTR)reserve_worker, TASKTAG_STACKSIZE, (IPTR)16384,
        TASKTAG_AFFINITY, (IPTR)mask, TAG_DONE);
    if (!worker) { KrnFreeCPUMask(mask); expect("A3.4-worker",0); return; }
    for (unsigned i=0; i<100 && !__atomic_load_n(&worker_ready,__ATOMIC_ACQUIRE); ++i) Delay(1);
    int ready = __atomic_load_n(&worker_ready,__ATOMIC_ACQUIRE);
    bug("A3 TASK ready=%d caller_cpu=%u worker_cpu=%u\n",
        ready,KrnGetCPUNumber(), ready ? worker_cpu : 0);
    expect("A3.4-competing-task-overlap",
           ready && worker_result == A3_OK &&
           invoke(A3_RESERVE, COMPETING, A3_PAGE, 0) == A3_COLLISION);
    int independent = invoke(A3_RESERVE, COMPETING+A3_PAGE, A3_PAGE, 0) == A3_OK;
    expect("A3.4-independent-task-adjacent", independent);
    if (independent) expect("A3.4-main-release", invoke(A3_RELEASE,COMPETING+A3_PAGE,0,0)==A3_OK);
    __atomic_store_n(&worker_stop,1,__ATOMIC_RELEASE);
    Signal(worker,1UL<<15);
    for (unsigned i=0; i<100 && !__atomic_load_n(&worker_done,__ATOMIC_ACQUIRE); ++i) Delay(1);
    int done=__atomic_load_n(&worker_done,__ATOMIC_ACQUIRE);
    expect("A3.4-worker-release", done && worker_result==A3_OK);
    if (done) {
        RemTask(worker);
        int acquired = invoke(A3_RESERVE,COMPETING,A3_PAGE,0)==A3_OK;
        expect("A3.4-reuse-competing-va",acquired);
        if (acquired) expect("A3.4-reuse-release",invoke(A3_RELEASE,COMPETING,0,0)==A3_OK);
    }
}

static void churn(void)
{
    IPTR before=AvailMem(0), largest=AvailMem(MEMF_LARGEST);
    UQUAD start=tick();
    unsigned cycles=0;
    for (;cycles<30;++cycles) {
        if(invoke(A3_RESERVE,A3_BASE,A3_PAGE,0)!=A3_OK ||
           invoke(A3_COMMIT,A3_BASE,0,0)!=A3_OK) break;
        volatile UBYTE *p=(volatile UBYTE *)A3_BASE;
        if(p[0] || p[A3_PAGE-1]) break;
        p[0]=91;
        if(invoke(A3_DECOMMIT,A3_BASE,0,0)!=A3_OK ||
           invoke(A3_RELEASE,A3_BASE,0,0)!=A3_OK) break;
    }
    UQUAD elapsed=tick()-start;
    expect("A3.4-repeated-recovery",cycles==30 && AvailMem(0)==before);
    bug("A3 CHURN n=%u ticks=%llu before=%llu after=%llu largest_before=%llu largest_after=%llu\n",
        cycles,(unsigned long long)elapsed,(unsigned long long)before,
        (unsigned long long)AvailMem(0),(unsigned long long)largest,
        (unsigned long long)AvailMem(MEMF_LARGEST));
}

static void elasticity(void)
{
    struct A3Request info = {0};
    int status = AROS_LC1(int, KrnA3Fixture, AROS_LCA(void *, &info, A0),
                         APTR, KernelBase, 72, Kernel);
    expect("A3.1-private-registry",status==A3_OK && info.base==A3_BASE);
    if (failures) return;
    bug("A3 INFO static_bytes=%llu free=%llu native_total=%llu\n",
        (unsigned long long)info.metadata, (unsigned long long)AvailMem(0),
        (unsigned long long)AvailMem(MEMF_TOTAL));
    IPTR initial = AvailMem(0), low=AvailMem(MEMF_31BIT);
    UQUAD start=tick();
    expect("A3.1-small", invoke(A3_RESERVE,A3_BASE,2*A3_PAGE,0)==A3_OK);
    expect("A3.1-medium",invoke(A3_RESERVE,A3_BASE+(1UL<<30),64UL<<20,0)==A3_OK);
    expect("A3.1-above-native-total",AvailMem(MEMF_TOTAL)<(2UL<<30) &&
           invoke(A3_RESERVE,A3_BASE+(2UL<<30),2UL<<30,0)==A3_OK);
    UQUAD reserve_ticks=tick()-start;
    expect("A3.1-overlap",invoke(A3_RESERVE,A3_BASE+A3_PAGE,A3_PAGE,0)==A3_COLLISION);
    expect("A3.1-outside",invoke(A3_RESERVE,A3_LIMIT,A3_PAGE,0)==A3_BAD);
    APTR donor=AllocMem(A3_RAW,MEMF_PUBLIC|MEMF_CLEAR);
    if (donor) {
        APTR aligned=(APTR)(((IPTR)donor+A3_PAGE-1)&~(A3_PAGE-1));
        expect("A3.1-legacy-map-refused",!KrnMapGlobal((APTR)A3_BASE,aligned,A3_PAGE,MAP_Readable));
        expect("A3.1-legacy-unmap-refused",!KrnUnmapGlobal((APTR)A3_BASE,A3_PAGE));
        FreeMem(donor,A3_RAW);
    } else expect("A3.1-negative-control-donor",0);
    expect("A3.1-no-payload-charge",initial==AvailMem(0) && low==AvailMem(MEMF_31BIT));
    bug("A3 RESERVE capacities=8192,67108864,2147483648 ticks=%llu before=%llu after=%llu\n",
        (unsigned long long)reserve_ticks,(unsigned long long)initial,
        (unsigned long long)AvailMem(0));
    if(failures) return;
    volatile UBYTE *first=(volatile UBYTE *)A3_BASE, *second=first+A3_PAGE;
    start=tick();
    if(invoke(A3_COMMIT,A3_BASE,0,0)!=A3_OK) {expect("A3.2-first-commit",0);return;}
    UQUAD cold=tick()-start;
    IPTR coldfree=AvailMem(0);
    expect("A3.2-first-clear",first[0]==0 && first[A3_PAGE-1]==0);
    first[0]=83;
    start=tick();
    if(invoke(A3_COMMIT,A3_BASE,0,A3_PAGE)!=A3_OK) {expect("A3.2-second-commit",0);return;}
    UQUAD warm=tick()-start;
    IPTR warmfree=AvailMem(0);
    expect("A3.2-incremental",coldfree-warmfree==A3_RAW && second[0]==0 && first[0]==83);
    second[0]=41;
    expect("A3.2-live-release-busy",invoke(A3_RELEASE,A3_BASE,0,0)==A3_BUSY);
    expect("A3.2-unmap-free",invoke(A3_DECOMMIT,A3_BASE,0,A3_PAGE)==A3_OK);
    expect("A3.2-return-and-marker",AvailMem(0)==coldfree && first[0]==83);
    bug("A3 BACKING before=%llu cold=%llu warm=%llu decommit=%llu cold_ticks=%llu warm_ticks=%llu\n",
        (unsigned long long)initial,(unsigned long long)coldfree,
        (unsigned long long)warmfree,(unsigned long long)AvailMem(0),
        (unsigned long long)cold,(unsigned long long)warm);
    if(failures) return;
    expect("A3.3-grow",invoke(A3_RESIZE,A3_BASE,4*A3_PAGE,0)==A3_OK);
    expect("A3.3-grow-marker",first[0]==83);
    IPTR blocked=A3_BASE+4*A3_PAGE, alternate=A3_BASE+8*A3_PAGE;
    expect("A3.3-adjacent-owner",invoke(A3_RESERVE,blocked,A3_PAGE,0)==A3_OK);
    expect("A3.3-growth-collision",invoke(A3_RESIZE,A3_BASE,5*A3_PAGE,0)==A3_COLLISION);
    expect("A3.3-alternate-owner",invoke(A3_RESERVE,alternate,A3_PAGE,0)==A3_OK);
    int mapped=invoke(A3_COMMIT,alternate,0,0)==A3_OK;
    expect("A3.3-alternate-commit",mapped);
    if (!mapped) return;
    volatile UBYTE *other=(volatile UBYTE *)alternate;
    other[0]=59;
    expect("A3.3-trim-live-refusal",invoke(A3_RESIZE,A3_BASE,A3_PAGE-1,0)==A3_BAD);
    int tail=invoke(A3_COMMIT,A3_BASE,0,3*A3_PAGE)==A3_OK;
    expect("A3.3-tail-commit",tail);
    if (!tail) return;
    expect("A3.3-trim-backed-busy",invoke(A3_RESIZE,A3_BASE,A3_PAGE,0)==A3_BUSY);
    expect("A3.3-tail-decommit",invoke(A3_DECOMMIT,A3_BASE,0,3*A3_PAGE)==A3_OK);
    expect("A3.3-trim-empty",invoke(A3_RESIZE,A3_BASE,A3_PAGE,0)==A3_OK);
    expect("A3.3-trimmed-va-reuse",invoke(A3_RESERVE,A3_BASE+A3_PAGE,3*A3_PAGE,0)==A3_OK);
    expect("A3.3-stable-both-extents",first[0]==83 && other[0]==59);
    expect("A3.3-release-secondary-backing",invoke(A3_DECOMMIT,alternate,0,0)==A3_OK);
    expect("A3.3-release-primary-backing",invoke(A3_DECOMMIT,A3_BASE,0,0)==A3_OK);
    const IPTR starts[]={A3_BASE,blocked,alternate,A3_BASE+A3_PAGE,A3_BASE+(1UL<<30),A3_BASE+(2UL<<30)};
    for(unsigned i=0;i<sizeof(starts)/sizeof(starts[0]);++i)
        expect("A3.3-release-reservation",invoke(A3_RELEASE,starts[i],0,0)==A3_OK);
    expect("A3.4-payload-recovery",AvailMem(0)==coldfree+A3_RAW);
    bug("A3 END before=%llu after=%llu retained=%llu extent_capacity=20480 largest_gap_between_blocker_and_alternate=12288\n",
        (unsigned long long)initial,(unsigned long long)AvailMem(0),
        (unsigned long long)(initial-AvailMem(0)));
    if(!failures) churn();
    if(!failures) concurrency();
}

int main(int argc, char **argv)
{
    KernelBase=OpenResource("kernel.resource");
    struct MsgPort *port=CreateMsgPort();
    struct timerequest *timer=port?(struct timerequest *)CreateIORequest(port,sizeof(*timer)):NULL;
    if (!KernelBase || !timer || OpenDevice("timer.device",UNIT_VBLANK,(struct IORequest *)timer,0)){
        bug("A3 DONE unavailable\n"); return 20;
    }
    TimerBase=timer->tr_node.io_Device;
    struct EClockVal value;
    unsigned hz=ReadEClock(&value);
    int candidate=argc>1 && strcmp(argv[1],"candidate")==0;
    bug("A3 BEGIN candidate=%d hz=%u cpus=%u\n",candidate,hz,KrnGetCPUCount());
    for(unsigned i=0;i<9;++i) ordinary(i);
    if (candidate) elasticity();
    for(unsigned i=9;i<18;++i) ordinary(i);
    CloseDevice((struct IORequest *)timer);
    DeleteIORequest((struct IORequest *)timer);
    DeleteMsgPort(port);
    bug("A3 DONE failures=%u\n",failures);
    return failures ? 20 : 0;
}
