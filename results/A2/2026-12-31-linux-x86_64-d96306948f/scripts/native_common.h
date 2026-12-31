/* Original A2 measurement support. Host clock ABI is explicitly Linux x86_64. */
#ifndef A2_NATIVE_COMMON_H
#define A2_NATIVE_COMMON_H
#include <exec/types.h>
#include <exec/memory.h>
#include <devices/timer.h>
#include <proto/exec.h>
#include <proto/dos.h>
#include <proto/timer.h>
#include <proto/hostlib.h>
#include <aros/cpu.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct Device *TimerBase;
APTR HostLibBase;
static struct MsgPort *a2_timer_port;
static struct timerequest *a2_timer_req;
static void *a2_libc;
struct a2_host_timespec { int64_t sec, nsec; };
static int (*a2_clock_read)(int,struct a2_host_timespec *);
static int (*a2_clock_res)(int,struct a2_host_timespec *);
static int (*a2_page_size)(void);
static int a2_clock_error;
static UQUAD a2_ns(void) {
    struct a2_host_timespec v={0};
    if (!a2_clock_read) return 0;
    int r=a2_clock_read(1,&v); /* Linux CLOCK_MONOTONIC */
    AROS_HOST_BARRIER
    if (r) { a2_clock_error=1; return 0; }
    return (UQUAD)v.sec*1000000000ULL+(UQUAD)v.nsec;
}
static int a2_init(void) {
    setvbuf(stdout,NULL,_IONBF,0);
    a2_timer_port=CreateMsgPort();
    a2_timer_req=a2_timer_port ? (struct timerequest *)CreateIORequest(a2_timer_port,sizeof(*a2_timer_req)) : NULL;
    if (!a2_timer_req || OpenDevice("timer.device",UNIT_VBLANK,(struct IORequest *)a2_timer_req,0)) return 0;
    TimerBase=a2_timer_req->tr_node.io_Device;
    HostLibBase=OpenResource("hostlib.resource");
    if (HostLibBase) {
        a2_libc=HostLib_Open("libc.so.6",NULL);
        if (a2_libc) {
            a2_clock_read=(void *)HostLib_GetPointer(a2_libc,"clock_gettime",NULL);
            a2_clock_res=(void *)HostLib_GetPointer(a2_libc,"clock_getres",NULL);
            a2_page_size=(void *)HostLib_GetPointer(a2_libc,"getpagesize",NULL);
        }
    }
    struct EClockVal e;
    ULONG hz=ReadEClock(&e);
    printf("META clock=hostlib_libc_CLOCK_MONOTONIC host_abi=Linux_x86_64_timespec_i64_i64 eclock_hz=%lu pointer_bytes=%lu host_pagesize=%d\n",
        (unsigned long)hz,(unsigned long)sizeof(void *),a2_page_size ? a2_page_size() : -1);
    return 1;
}
static void a2_done(void) {
    if (a2_libc) HostLib_Close(a2_libc,NULL);
    if (a2_timer_req) { CloseDevice((struct IORequest *)a2_timer_req); DeleteIORequest((struct IORequest *)a2_timer_req); }
    if (a2_timer_port) DeleteMsgPort(a2_timer_port);
}
static void a2_native(const char *id,int rep,const char *phase,APTR base,ULONG size,UQUAD elapsed) {
    IPTR free=AvailMem(MEMF_ANY),low=AvailMem(MEMF_31BIT);
    UQUAD stamp=a2_ns();
    printf("NATIVE id=%s rep=%d phase=%s base=%p end=%p requested=%lu free=%llu low_free=%llu elapsed_ns=%llu t_ns=%llu\n",
        id,rep,phase,base,base ? (UBYTE *)base+size : NULL,(unsigned long)size,
        (unsigned long long)free,(unsigned long long)low,(unsigned long long)elapsed,(unsigned long long)stamp);
}
static void a2_calibrate(void) {
    const int n=20000;
    UQUAD last=a2_ns(),min=~(UQUAD)0,max=0,start=last;
    int zero=0,backward=0;
    for (int i=0;i<n;++i) {
        UQUAD now=a2_ns();
        if (now<last) ++backward;
        else if (now==last) ++zero;
        else { UQUAD d=now-last; if (d<min) min=d; if (d>max) max=d; }
        last=now;
    }
    struct a2_host_timespec res={0};
    int available=a2_clock_res && !a2_clock_res(1,&res);
    AROS_HOST_BARRIER
    printf("CALIBRATION reads=%d available=%d zero=%d backward=%d min_positive_ns=%llu max_increment_ns=%llu total_ns=%llu declared_res_ns=%llu clock_error=%d\n",
        n,a2_clock_read!=NULL,zero,backward,(unsigned long long)(min==~(UQUAD)0 ? 0 : min),
        (unsigned long long)max,(unsigned long long)(last-start),
        (unsigned long long)(available ? res.sec*1000000000ULL+res.nsec : 0),a2_clock_error);
    struct timeval up,prev;
    GetUpTime(&prev);
    ULONG upzero=0,upmin=~(ULONG)0;
    for(int i=0;i<n;++i) {
        GetUpTime(&up);
        ULONG delta=(up.tv_secs-prev.tv_secs)*1000000+up.tv_micro-prev.tv_micro;
        if(!delta) ++upzero; else if(delta<upmin) upmin=delta;
        prev=up;
    }
    printf("CALIBRATION_AROS reads=%d zero=%lu min_positive_us=%lu\n",n,(unsigned long)upzero,(unsigned long)(upmin==~(ULONG)0 ? 0 : upmin));
}
#endif
