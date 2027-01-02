#include <aros/debug.h>
#include <aros/kernel.h>
#include <aros/libcall.h>
#include <devices/timer.h>
#include <exec/memory.h>
#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/kernel.h>
#include <proto/timer.h>
#include <string.h>
#include "../2027-01-02-native-x86_64/private.h"

APTR KernelBase;
struct Device *TimerBase;
static unsigned failures, mode, recovery;
static volatile UBYTE *witness;
static const ULONG flags = MEMF_PUBLIC | MEMF_CLEAR | MEMF_NO_EXPUNGE;
#define GIB (1UL << 30)
#define MIB (1UL << 20)
#define PAGE 4096UL

static UQUAD tick(void)
{
    struct EClockVal v;
    ReadEClock(&v);
    return ((UQUAD)v.ev_hi << 32) | v.ev_lo;
}

static void check(const char *label, int ok)
{
    failures += !ok;
    bug("A35 CHECK %s %s\n",label,ok?"PASS":"FAIL");
}

static int call(IPTR op, IPTR base, IPTR size, IPTR offset)
{
    struct A3Request request={op,base,size,offset,0};
    return AROS_LC1(int,KrnA3Fixture,AROS_LCA(void *,&request,A0),
                    APTR,KernelBase,72,Kernel);
}

static void ordinary(unsigned group)
{
    IPTR before=AvailMem(0), largest=AvailMem(MEMF_LARGEST);
    const IPTR sizes[]={128,4096,65536,MIB};
    unsigned bad=0;
    UQUAD t=tick();
    for(unsigned i=0;i<256;++i) {
        IPTR n=sizes[i%4];
        volatile UBYTE *p=AllocMem(n,flags);
        if(!p) {++bad;continue;}
        if(p[0]||p[n-1]) ++bad;
        p[0]=p[n-1]=0xa3;
        FreeMem((APTR)p,n);
    }
    UQUAD elapsed=tick()-t;
    IPTR after=AvailMem(0), last=AvailMem(MEMF_LARGEST);
    failures += bad || before!=after || largest!=last;
    bug("A35 ORD group=%u n=256 bad=%u ticks=%llu free_before=%llu free_after=%llu largest_before=%llu largest_after=%llu\n",
        group,bad,(unsigned long long)elapsed,(unsigned long long)before,(unsigned long long)after,
        (unsigned long long)largest,(unsigned long long)last);
}

static IPTR mixed_size(unsigned i)
{
    const IPTR sizes[]={4096,64*1024,256*1024,2*MIB,3*MIB};
    return sizes[i%5]+(i%3)*64;
}

static void mixed(void)
{
    APTR entries[60]={0};
    IPTR initial=AvailMem(0), largest=AvailMem(MEMF_LARGEST);
    unsigned want=0, got=0, bad=0;
    for(unsigned wave=0;wave<20;++wave) {
        for(unsigned i=0;i<60;++i) if(entries[i] && (i+wave)%3==0) {
            UBYTE *p=entries[i];
            if(p[0]!=(UBYTE)(i+1) || p[mixed_size(i)-1]!=0x9e) ++bad;
            FreeMem(p,mixed_size(i)); entries[i]=NULL;
        }
        for(unsigned i=0;i<60;++i) if(!entries[i]) {
            ++want;
            UBYTE *p=AllocMem(mixed_size(i),flags);
            if(!p) continue;
            ++got;
            p[0]=(UBYTE)(i+1); p[mixed_size(i)-1]=0x9e; entries[i]=p;
        }
        bug("A35 MIX wave=%u free=%llu largest=%llu cumulative_alloc=%u\n",wave,
            (unsigned long long)AvailMem(0),(unsigned long long)AvailMem(MEMF_LARGEST),got);
    }
    for(unsigned i=0;i<60;++i) if(entries[i]) {
        UBYTE *p=entries[i];
        if(p[0]!=(UBYTE)(i+1) || p[mixed_size(i)-1]!=0x9e) ++bad;
        FreeMem(p,mixed_size(i));
    }
    bug("A35 MIX_END want=%u got=%u bad=%u free_before=%llu free_after=%llu largest_before=%llu largest_after=%llu\n",
        want,got,bad,(unsigned long long)initial,(unsigned long long)AvailMem(0),
        (unsigned long long)largest,(unsigned long long)AvailMem(MEMF_LARGEST));
    check("mixed-recovery",want==got && !bad && initial==AvailMem(0) && largest==AvailMem(MEMF_LARGEST));
}

static int cycle(IPTR base)
{
    if(call(A3_RESERVE,base,PAGE,0)!=A3_OK || call(A3_COMMIT,base,mode,0)!=A3_OK) return 0;
    volatile UBYTE *bytes=(volatile UBYTE *)base;
    if(bytes[0] || bytes[PAGE-1]) return 0;
    bytes[0]=0xa5; bytes[PAGE-1]=0x5a;
    return bytes[0]==0xa5 && bytes[PAGE-1]==0x5a &&
           call(A3_DECOMMIT,base,0,0)==A3_OK && call(A3_RELEASE,base,0,0)==A3_OK;
}

static void info(void)
{
    struct A3Request request={A3_INFO,0,0,0,0};
    int result=AROS_LC1(int,KrnA3Fixture,AROS_LCA(void *,&request,A0),
                       APTR,KernelBase,72,Kernel);
    bug("A35 META bytes=%llu\n",(unsigned long long)request.metadata);
    check("private-info",result==A3_OK && request.metadata==6536);
}

static void tables(void)
{
    for(unsigned wave=0;wave<3;++wave) {
        IPTR before=AvailMem(0);
        UQUAD t=tick();
        unsigned n=wave==1?256:8, done=0;
        for(;done<n;++done) {
            IPTR base=A3_BASE+((wave==2?8:0)+(done%8))*GIB;
            if(!cycle(base))break;
        }
        IPTR after=AvailMem(0);
        bug("A35 TABLE wave=%u cycles=%u before=%llu after=%llu retained=%lld ticks=%llu\n",
            wave,done,(unsigned long long)before,(unsigned long long)after,
            (long long)(before-after),(unsigned long long)(tick()-t));
        const IPTR prior[]={139264,0,131072};
        check("table-cycle-completion",done==n &&
              before-after==(recovery?0:prior[wave]));
        if(failures)return;
    }
}

struct Worker {
    struct Task *task;
    IPTR base;
    unsigned done, bad, busy, cpu, ready, exit;
};
static struct Worker workers[2];
static unsigned worker_start;

static int attempt(struct Worker *w,IPTR op, IPTR size)
{
    for(unsigned tries=0;tries<2000000;++tries) {
        int r=call(op,w->base,size,0);
        if(r!=A3_BUSY)return r;
        ++w->busy;
        __asm__ volatile("pause" ::: "memory");
    }
    return A3_BUSY;
}

static void worker(void)
{
    struct Worker *w=FindTask(NULL)->tc_UserData;
    w->cpu=KrnGetCPUNumber();
    __atomic_store_n(&w->ready,1,__ATOMIC_RELEASE);
    while(!__atomic_load_n(&worker_start,__ATOMIC_ACQUIRE))
        __asm__ volatile("pause" ::: "memory");
    for(unsigned i=0;i<128;++i) {
        APTR ordinary_block=AllocMem(65536,flags);
        if(!ordinary_block) {++w->bad;break;}
        int reserved=attempt(w,A3_RESERVE,PAGE)==A3_OK;
        int mapped=reserved && attempt(w,A3_COMMIT,mode)==A3_OK;
        int removed=0;
        if(mapped) {
            volatile UBYTE *alias=(volatile UBYTE *)w->base;
            if(alias[0]!=0) ++w->bad;
            alias[0]=0x41;
            removed=attempt(w,A3_DECOMMIT,0)==A3_OK;
        }
        if(!mapped || !removed || attempt(w,A3_RELEASE,0)!=A3_OK) ++w->bad;
        FreeMem(ordinary_block,65536);
        if(witness[0]!=0xa9 || witness[PAGE-1]!=0x9a) ++w->bad;
        if(w->bad)break;
        ++w->done;
    }
    __atomic_store_n(&w->exit,1,__ATOMIC_RELEASE);
    Wait(0);
}

static void parallel(void)
{
    int inputs=1;
    IPTR base=A3_BASE+PAGE;
    int reserved=call(A3_RESERVE,base,PAGE,0)==A3_OK;
    int mapped=reserved && call(A3_COMMIT,base,mode,0)==A3_OK;
    check("reader-witness-setup",mapped);
    if(!mapped) return;
    witness=(volatile UBYTE *)base;
    witness[0]=0xa9;
    witness[PAGE-1]=0x9a;
    for(unsigned i=0;i<2;++i) {
        cpumask_t *mask=KrnAllocCPUMask();
        if(!mask){ inputs=0;break; }
        KrnClearCPUMask(mask);
        KrnGetCPUMask(i,mask);
        workers[i].base=A3_BASE+i*GIB;
        workers[i].task=NewCreateTask(TASKTAG_NAME,(IPTR)"a34-worker",TASKTAG_PC,(IPTR)worker,
            TASKTAG_USERDATA,(IPTR)&workers[i],TASKTAG_STACKSIZE,(IPTR)16384,
            TASKTAG_AFFINITY,(IPTR)mask,TAG_DONE);
        if(!workers[i].task) {KrnFreeCPUMask(mask);inputs=0;break;}
    }
    for(unsigned i=0;inputs && i<100 && (!__atomic_load_n(&workers[0].ready,__ATOMIC_ACQUIRE)
         || !__atomic_load_n(&workers[1].ready,__ATOMIC_ACQUIRE));++i) Delay(1);
    IPTR before=AvailMem(0);
    __atomic_store_n(&worker_start,1,__ATOMIC_RELEASE);
    for(unsigned i=0;i<500;++i) {
        if((!workers[0].task || __atomic_load_n(&workers[0].exit,__ATOMIC_ACQUIRE)) &&
           (!workers[1].task || __atomic_load_n(&workers[1].exit,__ATOMIC_ACQUIRE))) break;
        Delay(1);
    }
    IPTR after=AvailMem(0);
    unsigned busy=0, complete=0;
    for(unsigned i=0;i<2;++i) {
        struct Worker *w=&workers[i];
        if(__atomic_load_n(&w->exit,__ATOMIC_ACQUIRE)) {
            bug("A35 WORK id=%u cpu=%u done=%u bad=%u busy=%u\n",i,w->cpu,w->done,w->bad,w->busy);
            complete += w->done==128 && !w->bad && w->cpu==i;
            busy+=w->busy;
            RemTask(w->task);
        }
    }
    int intact=witness[0]==0xa9 && witness[PAGE-1]==0x9a;
    check("concurrent-callers",inputs && complete==2 && busy>0 && before==after && intact);
    if(complete==2)
        check("reader-witness-release",call(A3_DECOMMIT,base,0,0)==A3_OK &&
              call(A3_RELEASE,base,0,0)==A3_OK);
}

static void neighbors(void)
{
    IPTR base=A3_BASE;
    IPTR before=AvailMem(0);
    int ok=call(A3_RESERVE,base,PAGE,0)==A3_OK && call(A3_COMMIT,base,mode,0)==A3_OK;
    if(!ok) { check("neighbor-setup",ok); return; }
    volatile UBYTE *live=(volatile UBYTE *)base;
    live[0]=0x62;
    live[PAGE-1]=0x26;
    const IPTR offsets[]={PAGE,2*MIB,32*GIB};
    IPTR expected[]={0,8192,16384};
    for(unsigned i=0;i<3;++i) {
        IPTR initial=AvailMem(0);
        int done=cycle(base+offsets[i]);
        IPTR held=initial-AvailMem(0);
        bug("A35 NEIGHBOR level=%u retained=%lld\n",i,(long long)held);
        check("live-neighbor",done && live[0]==0x62 && live[PAGE-1]==0x26 &&
              held==(recovery?0:expected[i]));
    }
    IPTR charged=before-AvailMem(0);
    int released=call(A3_DECOMMIT,base,0,0)==A3_OK && call(A3_RELEASE,base,0,0)==A3_OK;
    bug("A35 NEIGHBOR_END live_bytes=%llu retained=%lld\n",
        (unsigned long long)charged,(long long)(before-AvailMem(0)));
    check("neighbor-recovery",released && before-AvailMem(0)==(recovery?0:24576));
}

static void fragmentation(void)
{
    struct A3Request request={6,0,0,0,0};
    IPTR before=AvailMem(0), largest=AvailMem(MEMF_LARGEST);
    int result=AROS_LC1(int,KrnA3Fixture,AROS_LCA(void *,&request,A0),
                       APTR,KernelBase,72,Kernel);
    bug("A35 FRAG largest=%llu old=%llu direct=%llu\n",(unsigned long long)request.size,
        (unsigned long long)request.offset,(unsigned long long)request.metadata);
    check("fragmented-fit",result==A3_OK && request.size==4608 &&
          request.offset==0 && request.metadata==256 &&
          before==AvailMem(0) && largest==AvailMem(MEMF_LARGEST));
}

static void cold_failure(void)
{
    IPTR base=A3_BASE+48*GIB;
    IPTR before=AvailMem(0);
    int reserved=call(A3_RESERVE,base,PAGE,0)==A3_OK;
    check("cold-reserve",reserved);
    if(!reserved)return;
    const IPTR faults[]={16,8,4};
    for(unsigned i=0;i<3;++i) {
        int status=call(A3_COMMIT,base,mode|faults[i],0);
        bug("A35 FAULT point=%llu status=%d retained=%lld\n",
            (unsigned long long)faults[i],status,(long long)(before-AvailMem(0)));
        check("cold-rollback",status==A3_MMU && before==AvailMem(0));
    }
    check("cold-release",call(A3_RELEASE,base,0,0)==A3_OK);
    check("cold-retry",cycle(base) && before==AvailMem(0));
}

static void pressure(void)
{
    APTR held[48]={0};
    unsigned held_count=0;
    IPTR before=AvailMem(0), largest=AvailMem(MEMF_LARGEST);
    for(;held_count<48;++held_count) {
        held[held_count]=AllocMem(4*MIB, flags);
        if(!held[held_count])break;
    }
    IPTR pressured=AvailMem(0), plargest=AvailMem(MEMF_LARGEST);
    ordinary(20);
    /* Real native rejection at a deterministic bound without exhaustion. */
    IPTR excess=pressured+PAGE;
    APTR impossible=AllocMem(excess,MEMF_NO_EXPUNGE);
    check("native-oversized-rejected",!impossible);
    if(impossible)FreeMem(impossible,excess);
    if(mode<2 && !failures) {
        IPTR base=A3_BASE;
        int reserved=call(A3_RESERVE,base,PAGE,0)==A3_OK;
        IPTR saved=AvailMem(0);
        check("pressure-reserve",reserved);
        if(reserved) {
            check("injected-no-memory",call(A3_COMMIT,base,mode|2,0)==A3_NOMEM && AvailMem(0)==saved);
            check("injected-post-map-rollback",call(A3_COMMIT,base,mode|4,0)==A3_MMU && AvailMem(0)==saved);
            int committed=call(A3_COMMIT,base,mode,0)==A3_OK;
            IPTR charged=saved-AvailMem(0);
            bug("A35 CHARGE mode=%u before=%llu charged=%lld\n",mode,
                (unsigned long long)saved,(long long)charged);
            check("commit-retry",committed && charged==(recovery?4*PAGE:PAGE));
            if(committed) {
                volatile UBYTE *alias=(volatile UBYTE *)base;
                check("clear-after-retry",alias[0]==0 && alias[PAGE-1]==0);
                check("unmap-retry",call(A3_DECOMMIT,base,0,0)==A3_OK);
            }
            check("pressure-release",call(A3_RELEASE,base,0,0)==A3_OK && AvailMem(0)==saved);
        }
    }
    if(mode<2 && !failures)parallel();
    if(recovery && !failures)cold_failure();
    for(unsigned i=0;i<held_count;++i)FreeMem(held[i],4*MIB);
    bug("A35 PRESS held=%u native_before=%llu native_pressure=%llu largest_before=%llu largest_pressure=%llu native_after=%llu largest_after=%llu\n",
        held_count,(unsigned long long)before,(unsigned long long)pressured,
        (unsigned long long)largest,(unsigned long long)plargest,
        (unsigned long long)AvailMem(0),(unsigned long long)AvailMem(MEMF_LARGEST));
    check("pressure-recovery",held_count==48 && before==AvailMem(0));
}

int main(int argc,char **argv)
{
    mode=argc>1 && strcmp(argv[1],"baseline") ? 1 : 2;
    recovery=argc>1 && !strcmp(argv[1],"a35");
    KernelBase=OpenResource("kernel.resource");
    struct MsgPort *port=CreateMsgPort();
    struct timerequest *timer=port?(struct timerequest *)CreateIORequest(port,sizeof(*timer)):NULL;
    if(!KernelBase || !timer || OpenDevice("timer.device",UNIT_VBLANK,(struct IORequest *)timer,0)) {
        bug("A35 DONE unavailable\n"); return 20;
    }
    TimerBase=timer->tr_node.io_Device;
    struct EClockVal value;
    unsigned hz=ReadEClock(&value);
    bug("A35 BEGIN mode=%u hz=%u cpus=%u\n",mode,hz,KrnGetCPUCount());
    for(unsigned i=0;i<9;++i)ordinary(i);
    mixed();
    if(mode<2 && !failures)info();
    if(mode<2 && !failures)tables();
    if(mode<2 && !failures)neighbors();
    if(recovery && !failures)fragmentation();
    if(!failures)pressure();
    for(unsigned i=9;i<18;++i)ordinary(i);
    CloseDevice((struct IORequest *)timer);
    DeleteIORequest((struct IORequest *)timer);
    DeleteMsgPort(port);
    bug("A35 DONE failures=%u\n",failures);
    return failures?20:0;
}
