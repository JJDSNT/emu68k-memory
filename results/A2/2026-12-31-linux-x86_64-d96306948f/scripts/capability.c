/* Original, bounded, accounted Exec allocation probes. No mapping bypass. */
#include "native_common.h"
#include <aros/kernel.h>
#include <proto/kernel.h>
#include <utility/tagitem.h>
APTR KernelBase;

int main(int argc,char **argv) {
    if (!a2_init()) return 20;
    a2_calibrate();
    int repeats=argc>1 ? atoi(argv[1]) : 5;
    if(repeats<1 || repeats>30) return 20;
    KernelBase=OpenResource("kernel.resource");
    ULONG page=0xa5a5a5a5; IPTR page_free=(IPTR)-1,page_total=(IPTR)-1;
    struct TagItem query[]={{KMS_PageSize,(IPTR)&page},{KMS_Free,(IPTR)&page_free},{KMS_Total,(IPTR)&page_total},{TAG_DONE,0}};
    ULONG stat=KernelBase ? KrnStatMemoryA(MEMF_ANY,query) : FALSE;
    if(stat) printf("PAGE_STATS available=1 page_bytes=%lu free=%llu total=%llu\n",(unsigned long)page,(unsigned long long)page_free,(unsigned long long)page_total);
    else printf("PAGE_STATS available=0 page_bytes=NA free=NA total=NA sentinel_unchanged=%d\n",page==0xa5a5a5a5 && page_free==(IPTR)-1 && page_total==(IPTR)-1);
    UBYTE *warm=AllocMem(65536,MEMF_CLEAR);
    if(!warm) return 20;
    a2_native("warm",0,"allocated",warm,65536,0); FreeMem(warm,65536);
    int failed=0;
    ULONG sizes[]={4096,65536,1048576}, flags[]={MEMF_ANY,MEMF_31BIT};
    for(int f=0;f<2;++f) for(int s=0;s<3;++s) for(int r=0;r<repeats;++r) {
        ULONG size=sizes[s]; char id[60]; snprintf(id,sizeof(id),"alloc-%lu-flags-%lu",(unsigned long)size,(unsigned long)flags[f]);
        IPTR before=AvailMem(MEMF_ANY),before_low=AvailMem(MEMF_31BIT);
        a2_native(id,r,"before",NULL,0,0);
        UQUAD start=a2_ns(); UBYTE *p=AllocMem(size,flags[f]|MEMF_CLEAR); UQUAD allocate=a2_ns()-start;
        if(!p) { printf("CHECK id=%s rep=%d verdict=FAIL reason=allocation\n",id,r); failed=1; continue; }
        a2_native(id,r,"allocated",p,size,allocate);
        int clear=1,markers=1;
        for(ULONG j=0;j<size;++j) if(p[j]) clear=0;
        for(ULONG j=0;j<size;j+=4096) p[j]=(UBYTE)((j/4096+r)%251+1);
        p[size-1]=0xc3;
        for(ULONG j=0;j<size;j+=4096) if(p[j]!=(UBYTE)((j/4096+r)%251+1)) markers=0;
        if(p[size-1]!=0xc3) markers=0;
        start=a2_ns(); FreeMem(p,size); UQUAD release=a2_ns()-start;
        IPTR after=AvailMem(MEMF_ANY),after_low=AvailMem(MEMF_31BIT);
        a2_native(id,r,"freed",NULL,0,release);
        int accounting=before==after && before_low==after_low;
        printf("CHECK id=%s rep=%d clear=%d markers=%d stable_owned_view=1 accounting=%d native_delta=%lld low_delta=%lld verdict=%s\n",
            id,r,clear,markers,accounting,(long long)(before-after),(long long)(before_low-after_low),
            clear && markers && accounting ? "PASS" : "FAIL");
        if(!clear || !markers || !accounting) failed=1;
    }
    for(int r=0;r<repeats;++r) {
        IPTR before=AvailMem(MEMF_ANY);
        UBYTE *a=AllocMem(65536,MEMF_CLEAR),*b=AllocMem(65536,MEMF_CLEAR);
        if(!a || !b) { if(a) FreeMem(a,65536); if(b) FreeMem(b,65536); failed=1; break; }
        a[32768]=0x66; b[32768]=0x77;
        a2_native("independent",r,"both_live",a,65536,0);
        FreeMem(b,65536);
        int valid=a[32768]==0x66;
        FreeMem(a,65536);
        int accounting=AvailMem(MEMF_ANY)==before;
        printf("CHECK id=independent rep=%d remaining_live_marker=%d accounting=%d verdict=%s\n",r,valid,accounting,valid && accounting ? "PASS" : "FAIL");
        if(!valid || !accounting) failed=1;
    }
    printf("CAPABILITY reserve=UNAVAILABLE incremental_common_view=UNAVAILABLE reason=no_supported_reservation_accounting_contract no_mapping_calls=1\n");
    printf("A2_CAPABILITY verdict=%s repeats=%d clock_error=%d\n",failed ? "FAIL" : "PASS",repeats,a2_clock_error);
    a2_done(); return failed ? 20 : 0;
}
