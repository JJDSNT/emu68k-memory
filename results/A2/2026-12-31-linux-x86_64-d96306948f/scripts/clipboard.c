/* Original A2 clipboard service and guest differential diagnosis. */
#include "native_common.h"
#define __M68KEMU_NOLIBBASE__
#include "m68kemu_run.c"
#include <devices/clipboard.h>
#include "clip_generated.h"

static int native_case(int rep) {
    IPTR before=AvailMem(MEMF_ANY);
    struct MsgPort *port=CreateMsgPort();
    struct IOClipReq *io=port ? (struct IOClipReq *)CreateIORequest(port,sizeof(*io)) : NULL;
    int opened=0,ok=0;
    UBYTE readbuf[sizeof(a2_clip_payload)+16],drain;
    memset(readbuf,0,sizeof(readbuf));
    if(!io) goto done;
    LONG status=OpenDevice("clipboard.device",1,(struct IORequest *)io,0);
    printf("CLIP_NATIVE rep=%d op=open status=%ld error=%d actual=%lu offset=%lu clipid=%ld\n",rep,(long)status,(int)io->io_Error,(unsigned long)io->io_Actual,(unsigned long)io->io_Offset,(long)io->io_ClipID);
    if(status) goto done;
    opened=1;
    io->io_Command=CMD_WRITE; io->io_Data=(APTR)a2_clip_payload; io->io_Length=sizeof(a2_clip_payload); io->io_Offset=0; io->io_ClipID=0;
    status=DoIO((struct IORequest *)io);
    printf("CLIP_NATIVE rep=%d op=write status=%ld error=%d actual=%lu offset=%lu clipid=%ld\n",rep,(long)status,(int)io->io_Error,(unsigned long)io->io_Actual,(unsigned long)io->io_Offset,(long)io->io_ClipID);
    if(status) goto done;
    io->io_Command=CMD_UPDATE; io->io_Data=NULL; io->io_Length=0;
    status=DoIO((struct IORequest *)io);
    printf("CLIP_NATIVE rep=%d op=update status=%ld error=%d actual=%lu offset=%lu clipid=%ld\n",rep,(long)status,(int)io->io_Error,(unsigned long)io->io_Actual,(unsigned long)io->io_Offset,(long)io->io_ClipID);
    if(status) goto done;
    io->io_Command=CMD_READ; io->io_Data=readbuf; io->io_Length=sizeof(a2_clip_payload); io->io_Offset=0; io->io_ClipID=0;
    status=DoIO((struct IORequest *)io);
    printf("CLIP_NATIVE rep=%d op=read status=%ld error=%d actual=%lu offset=%lu clipid=%ld\n",rep,(long)status,(int)io->io_Error,(unsigned long)io->io_Actual,(unsigned long)io->io_Offset,(long)io->io_ClipID);
    if(status || io->io_Actual!=sizeof(a2_clip_payload)) goto done;
    io->io_Data=&drain; io->io_Length=1;
    status=DoIO((struct IORequest *)io);
    printf("CLIP_NATIVE rep=%d op=drain status=%ld error=%d actual=%lu offset=%lu clipid=%ld\n",rep,(long)status,(int)io->io_Error,(unsigned long)io->io_Actual,(unsigned long)io->io_Offset,(long)io->io_ClipID);
    ok=!status && io->io_Actual==0 && !memcmp(readbuf,a2_clip_payload,sizeof(a2_clip_payload));
done:
    if(opened) CloseDevice((struct IORequest *)io);
    if(io) DeleteIORequest((struct IORequest *)io);
    if(port) DeleteMsgPort(port);
    printf("CLIP_NATIVE_DATA rep=%d bytes_checked=%d equivalent=%d hex=",rep,ok ? (int)sizeof(a2_clip_payload) : 0,ok);
    if(ok) for(unsigned i=0;i<sizeof(a2_clip_payload);++i) printf("%02x",readbuf[i]);
    printf("\nCLIP_NATIVE_FINAL rep=%d native_delta=%lld verdict=%s\n",rep,(long long)(before-AvailMem(MEMF_ANY)),ok ? "PASS" : "FAIL");
    return ok;
}
int main(void) {
    if(!a2_init()) return 20;
    printf("CLIP_ABI native_std_bytes=%lu native_clip_bytes=%lu guest_clip_bytes=52 unit=1\n",(unsigned long)sizeof(struct IOStdReq),(unsigned long)sizeof(struct IOClipReq));
    int native_ok=0;
    for(int rep=0;rep<5;++rep) native_ok+=native_case(rep);
    struct M68KEmuLibBase *base=(struct M68KEmuLibBase *)OpenLibrary("m68kemu.library",1);
    if(!base) { a2_done(); return 20; }
    for(int mode=0;mode<2;++mode) for(int rep=0;rep<5;++rep) {
        UBYTE image[4096]; char path[100]; snprintf(path,sizeof(path),"SYS:Fixtures/%s",a2_clip_cases[mode].name);
        BPTR file=Open(path,MODE_OLDFILE); LONG length=file ? Read(file,image,sizeof(image)) : -1; if(file) Close(file);
        if(length<=0) { printf("FAIL fixture\n"); continue; }
        IPTR before=AvailMem(MEMF_ANY);
        struct M68KEmuContext *ctx=M68KEmu_CreateContext(base);
        if(!ctx) { printf("FAIL create\n"); continue; }
        m68k_engine_select(ctx);
        ULONG entry=M68KEmu_LoadHunksFromMemory(ctx,image,length);
        LONG rc=entry ? setup_and_execute(ctx,entry,"",0,0,a2_clip_cases[mode].name,BNULL,base) : -1;
        ULONG stage=m68k_read32(ctx,entry+a2_clip_cases[mode].meta);
        printf("CLIP_GUEST rep=%d mode=%s base=%p end=%p rc=%ld stage=%lu\n",rep,a2_clip_cases[mode].name,ctx->mem,ctx->mem+ctx->mem_size,(long)rc,(unsigned long)stage);
        const char *ops[]={"open","write","update","read","drain"};
        for(ULONG i=0;i<stage && i<5;++i) {
            ULONG at=entry+a2_clip_cases[mode].records+i*20;
            printf("CLIP_GUEST_OP rep=%d mode=%s op=%s status=%ld error_byte=%lu actual=%lu offset=%lu clipid=%ld\n",rep,a2_clip_cases[mode].name,ops[i],
                (long)(LONG)m68k_read32(ctx,at),(unsigned long)m68k_read32(ctx,at+4),(unsigned long)m68k_read32(ctx,at+8),(unsigned long)m68k_read32(ctx,at+12),(long)(LONG)m68k_read32(ctx,at+16));
        }
        int bytes=rc==42 && !memcmp(ctx->mem+entry+a2_clip_cases[mode].buffer,a2_clip_payload,sizeof(a2_clip_payload));
        printf("CLIP_GUEST_DATA rep=%d mode=%s bytes_checked=%d equivalent=%d\n",rep,a2_clip_cases[mode].name,rc==42 ? (int)sizeof(a2_clip_payload) : 0,bytes);
        m68k_context_release(ctx);
        printf("CLIP_GUEST_FINAL rep=%d mode=%s native_delta=%lld verdict=%s\n",rep,a2_clip_cases[mode].name,(long long)(before-AvailMem(MEMF_ANY)),bytes ? "PASS" : "FAIL");
    }
    CloseLibrary((struct Library *)base);
    printf("A2_CLIPBOARD complete=1 native_passes=%d guest_verdicts_separate=1\n",native_ok);
    a2_done(); return 0;
}
