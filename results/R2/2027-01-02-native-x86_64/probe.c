#include <aros/debug.h>
#include <dos/var.h>
#include <devices/timer.h>
#include <exec/memory.h>
#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/m68kemu.h>
#include <proto/timer.h>
#include <string.h>

struct Library *M68KEmuBase;
struct Device *TimerBase;

static UQUAD stamp(void)
{
    struct EClockVal t;
    ReadEClock(&t);
    return ((UQUAD)t.ev_hi << 32) | t.ev_lo;
}

static LONG run(const char *label,const char *path, BOOL wire)
{
    const char *file="RAM:r2-wire";
    if(wire) DeleteFile((CONST_STRPTR)file);
    IPTR before=AvailMem(0), largest=AvailMem(MEMF_LARGEST);
    UQUAD start=stamp();
    LONG rc=RunFile((CONST_STRPTR)path,0,(CONST_STRPTR)"",0);
    UQUAD elapsed=stamp()-start;
    IPTR after=AvailMem(0), last=AvailMem(MEMF_LARGEST);
    int match=0;
    if(wire) {
        BPTR f=Open((CONST_STRPTR)file,MODE_OLDFILE);
        UBYTE expected[]={0xa5,0x5a,0x12,0x34}, got[4];
        if(f) {
            match=Read(f,got,4)==4 && !memcmp(got,expected,4);
            Close(f);
        }
    }
    bug("R2 RUN %s exit=%ld wire=%d ticks=%llu free_before=%llu free_after=%llu largest_before=%llu largest_after=%llu\n",
        label,(long)rc,match,(unsigned long long)elapsed,(unsigned long long)before,(unsigned long long)after,
        (unsigned long long)largest,(unsigned long long)last);
    return rc;
}

int main(int argc,char **argv)
{
    struct MsgPort *port=CreateMsgPort();
    struct timerequest *timer=port?(struct timerequest *)CreateIORequest(port,sizeof(*timer)):NULL;
    if(!timer || OpenDevice("timer.device",UNIT_VBLANK,(struct IORequest *)timer,0)) {
        bug("R2 DONE timer-unavailable\n");return 20;
    }
    TimerBase=timer->tr_node.io_Device;
    const char *cpu=argc>1?argv[1]:"interpreter";
    const char *elastic=argc>2?argv[2]:"0";
    SetVar("M68KEMU_CPU",cpu,strlen(cpu),GVF_GLOBAL_ONLY);
    SetVar("M68KEMU_ELASTIC",elastic,1,GVF_GLOBAL_ONLY);
    M68KEmuBase=OpenLibrary("m68kemu.library",0);
    if(!M68KEmuBase) {
        const char *names[]={"stdc.library","stdcio.library","posixc.library","m68kjit.library"};
        for(unsigned i=0;i<sizeof(names)/sizeof(names[0]);++i) {
            struct Library *base=OpenLibrary((CONST_STRPTR)names[i],0);
            bug("R2 DEP name=%s base=%p error=%ld\n",names[i],base,(long)IoErr());
            if(base) CloseLibrary(base);
        }
        BPTR seg=LoadSeg("SYS:Libs/m68kemu.library");
        bug("R2 LOAD seg=%p error=%ld\n",(APTR)(IPTR)seg,(long)IoErr());
        if(seg)UnLoadSeg(seg);
    }
    if(!M68KEmuBase) { bug("R2 DONE library-unavailable\n");return 20; }
    struct EClockVal t;
    unsigned hz=ReadEClock(&t);
    bug("R2 BEGIN cpu=%s elastic=%s hz=%u\n",cpu,elastic,hz);
    SetVar("M68KEMU_TRACE","end",3,GVF_GLOBAL_ONLY);
    run("cpu-stack","SYS:C/R2Stack",FALSE);
    run("memory-traced","SYS:C/R2Mem",TRUE);
    DeleteVar("M68KEMU_TRACE",GVF_GLOBAL_ONLY);
    for(unsigned i=0;i<3;++i)run("memory","SYS:C/R2Mem",TRUE);
    APTR held[48];
    unsigned n=0;
    for(;n<48;++n) {
        held[n]=AllocMem(4*1024*1024,MEMF_PUBLIC | MEMF_NO_EXPUNGE);
        if(!held[n]) break;
    }
    bug("R2 PRESS held=%u free=%llu largest=%llu\n",n,(unsigned long long)AvailMem(0),
        (unsigned long long)AvailMem(MEMF_LARGEST));
    run("pressed","SYS:C/R2Mem",TRUE);
    while(n)FreeMem(held[--n],4*1024*1024);
    run("file","SYS:C/R2File",FALSE);
    CloseLibrary(M68KEmuBase);
    CloseDevice((struct IORequest *)timer);
    DeleteIORequest((struct IORequest *)timer);
    DeleteMsgPort(port);
    bug("R2 DONE complete\n");
    return 0;
}
