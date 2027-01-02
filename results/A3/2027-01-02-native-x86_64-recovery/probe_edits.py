"""Extend the reviewed A3.4 workload without modifying its frozen source."""
from pathlib import Path

here = Path(__file__).resolve().parent
code = (here.parent/'2027-01-02-native-x86_64-robustness/probe.c').read_text()


def edit(old, new):
    global code
    assert code.count(old) == 1, old
    code = code.replace(old, new)


code = code.replace('A34 ', 'A35 ')
edit('static unsigned failures, mode;', 'static unsigned failures, mode, recovery;\nstatic volatile UBYTE *witness;')
edit('static void tables(void)\n{', '''static void info(void)
{
    struct A3Request request={A3_INFO,0,0,0,0};
    int result=AROS_LC1(int,KrnA3Fixture,AROS_LCA(void *,&request,A0),
                       APTR,KernelBase,72,Kernel);
    bug("A35 META bytes=%llu\u005cn",(unsigned long long)request.metadata);
    check("private-info",result==A3_OK && request.metadata==6536);
}

static void tables(void)
{''')
edit('        check("table-cycle-completion",done==n && (wave!=1 || before==after));',
     '''        const IPTR prior[]={139264,0,131072};
        check("table-cycle-completion",done==n &&
              before-after==(recovery?0:prior[wave]));''')
edit('        if(w->bad)break;', '''        if(witness[0]!=0xa9 || witness[PAGE-1]!=0x9a) ++w->bad;
        if(w->bad)break;''')
edit('    int inputs=1;\n    for(unsigned i=0;i<2;++i)', '''    int inputs=1;
    IPTR base=A3_BASE+PAGE;
    int reserved=call(A3_RESERVE,base,PAGE,0)==A3_OK;
    int mapped=reserved && call(A3_COMMIT,base,mode,0)==A3_OK;
    check("reader-witness-setup",mapped);
    if(!mapped) return;
    witness=(volatile UBYTE *)base;
    witness[0]=0xa9;
    witness[PAGE-1]=0x9a;
    for(unsigned i=0;i<2;++i)''')
edit('    check("concurrent-callers",inputs && complete==2 && busy>0 && before==after);',
     '''    int intact=witness[0]==0xa9 && witness[PAGE-1]==0x9a;
    check("concurrent-callers",inputs && complete==2 && busy>0 && before==after && intact);
    if(complete==2)
        check("reader-witness-release",call(A3_DECOMMIT,base,0,0)==A3_OK &&
              call(A3_RELEASE,base,0,0)==A3_OK);''')
edit('static void pressure(void)', '''static void neighbors(void)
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
        bug("A35 NEIGHBOR level=%u retained=%lld\u005cn",i,(long long)held);
        check("live-neighbor",done && live[0]==0x62 && live[PAGE-1]==0x26 &&
              held==(recovery?0:expected[i]));
    }
    IPTR charged=before-AvailMem(0);
    int released=call(A3_DECOMMIT,base,0,0)==A3_OK && call(A3_RELEASE,base,0,0)==A3_OK;
    bug("A35 NEIGHBOR_END live_bytes=%llu retained=%lld\u005cn",
        (unsigned long long)charged,(long long)(before-AvailMem(0)));
    check("neighbor-recovery",released && before-AvailMem(0)==(recovery?0:24576));
}

static void fragmentation(void)
{
    struct A3Request request={6,0,0,0,0};
    IPTR before=AvailMem(0), largest=AvailMem(MEMF_LARGEST);
    int result=AROS_LC1(int,KrnA3Fixture,AROS_LCA(void *,&request,A0),
                       APTR,KernelBase,72,Kernel);
    bug("A35 FRAG largest=%llu old=%llu direct=%llu\u005cn",(unsigned long long)request.size,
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
        bug("A35 FAULT point=%llu status=%d retained=%lld\u005cn",
            (unsigned long long)faults[i],status,(long long)(before-AvailMem(0)));
        check("cold-rollback",status==A3_MMU && before==AvailMem(0));
    }
    check("cold-release",call(A3_RELEASE,base,0,0)==A3_OK);
    check("cold-retry",cycle(base) && before==AvailMem(0));
}

static void pressure(void)''')
edit('    for(unsigned i=0;i<held_count;++i)FreeMem(held[i],4*MIB);',
     '''    if(mode<2 && !failures)parallel();
    if(recovery && !failures)cold_failure();
    for(unsigned i=0;i<held_count;++i)FreeMem(held[i],4*MIB);''')
# Both arms run the same workload. A3.5 cold commit also includes three table pages.
edit('check("commit-retry",committed && charged==(mode?PAGE:2*PAGE));',
     'check("commit-retry",committed && charged==(recovery?4*PAGE:PAGE));')
edit('    mode=argc>1 && !strcmp(argv[1],"aligned")?1:argc>1 && !strcmp(argv[1],"padded")?0:2;',
     '''    mode=argc>1 && strcmp(argv[1],"baseline") ? 1 : 2;
    recovery=argc>1 && !strcmp(argv[1],"a35");''')
edit('    for(unsigned i=0;i<9;++i)ordinary(i);\n    mixed();\n    if(mode<2 && !failures)tables();',
     '''    for(unsigned i=0;i<9;++i)ordinary(i);
    mixed();
    if(mode<2 && !failures)info();
    if(mode<2 && !failures)tables();
    if(mode<2 && !failures)neighbors();
    if(recovery && !failures)fragmentation();''')
# Virtual holes were qualified in A3.4. Sparse table and physical-hole workloads replace it.
begin=code.index('static void holes(void)')
end=code.index('int main(',begin)
code=code[:begin]+code[end:]
edit('    if(mode<2 && !failures)holes();\n    if(mode<2 && !failures)parallel();\n','')
(here/'probe.c').write_text(code)
