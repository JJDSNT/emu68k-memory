/* Original internal-API integration controller; includes original A1 observer. */
#define main a1_initial_probe_main
#include "probe.c"
#undef main
#include "contracts_expected.h"

static int check_file(const char *name, const UBYTE *expected, ULONG length) {
    UBYTE bytes[300];
    BPTR file = Open(name, MODE_OLDFILE);
    if (!file) { printf("DATA missing %s\n", name); return 0; }
    LONG count = Read(file, bytes, sizeof(bytes)); Close(file);
    int ok = count == (LONG)length && !memcmp(bytes, expected, length);
    printf("DATA %s length=%ld expected=%lu equivalent=%d hex=", name, (long)count, (unsigned long)length, ok);
    for (int i=0; i<count && i<(int)sizeof(bytes); ++i) printf("%02x", bytes[i]);
    printf("\n"); DeleteFile(name);
    return ok;
}
int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    struct MsgPort *port = CreateMsgPort();
    struct timerequest *timer = port ? (struct timerequest *)CreateIORequest(port, sizeof(*timer)) : NULL;
    if (!timer || OpenDevice("timer.device", UNIT_VBLANK, (struct IORequest *)timer, 0)) return 20;
    TimerBase = timer->tr_node.io_Device;
    struct EClockVal initial; frequency = ReadEClock(&initial);
    base = (struct M68KEmuLibBase *)OpenLibrary("m68kemu.library", 1);
    if (!base) return 20;
    printf("META frequency=%lu context_size=%lu arena_size=%lu internal_fixture=contracts-v1\n",
        (unsigned long)frequency, (unsigned long)sizeof(struct M68KEmuContext), (unsigned long)M68KEMU_MEM_SIZE);
    const char *names[]={"related","cpu-stack","file-io","clipboard","async-timer","heap-reuse"};
    int failed=0;
    for (int rep=0; rep<5; ++rep) for (int i=0; i<6; ++i) {
        if (argc>1 && strcmp(argv[1],names[i])) continue;
        UBYTE image[4096]; char path[100];
        snprintf(path,sizeof(path),"SYS:Fixtures/%s",names[i]);
        BPTR file=Open(path,MODE_OLDFILE);
        LONG length=file ? Read(file,image,sizeof(image)) : -1;
        if (file) Close(file);
        if (length<=0) { printf("FAIL fixture %s\n",names[i]); failed=1; continue; }
        unsigned id=++serial;
        row(names[i],rep,1,id,"before_create",NULL,0,0);
        struct M68KEmuContext *ctx=M68KEmu_CreateContext(base);
        if (!ctx) { printf("FAIL create\n"); return 20; }
        row(names[i],rep,1,id,"after_create",ctx,0,0);
        LONG refused=m68k_engine_select(ctx);
        ULONG entry=refused<0 ? 0 : M68KEmu_LoadHunksFromMemory(ctx,image,length);
        LONG result=entry ? setup_and_execute(ctx,entry,"",0,0,names[i],BNULL,base) : -1;
        ULONG alive=ctx->alive;
        row(names[i],rep,1,id,"after_execution",ctx,0,0);
        int bytes_ok=1;
        if (i==0) {
            ULONG observed=m68k_read32(ctx,entry+RELATED_OBSERVED_OFFSET);
            bytes_ok=observed==0x11223344;
            printf("RELATED id=%u shared_observed=%08lx alive_immediate=%lu\n",id,(unsigned long)observed,(unsigned long)alive);
        }
        if (i==2) bytes_ok=check_file("RAM:a1-wire",wire_expected,sizeof(wire_expected));
        if (i==3 && result==42) bytes_ok=check_file("RAM:a1-clip",clip_expected,sizeof(clip_expected));
        for (int n=0; n<500 && ctx->alive>1; ++n) Delay(1);
        LONG expected=i==1 ? 2147450880 : 42;
        const char *status=i==3 && result==77 ? "BLOCKED" :
            result==expected && bytes_ok && ctx->alive==1 ? "PASS" : "FAIL";
        printf("CONTRACT name=%s rep=%d id=%u rc=%ld expected=%ld bytes_ok=%d alive_final=%lu engine=%d verdict=%s\n",
            names[i],rep,id,(long)result,(long)expected,bytes_ok,(unsigned long)ctx->alive,(int)ctx->eng_run,status);
        if (!strcmp(status,"FAIL")) failed=1;
        if (ctx->alive!=1) { printf("FAIL pending lifetime; stop without freeing live arena\n"); return 20; }
        m68k_context_release(ctx); row(names[i],rep,1,id,"after_teardown",NULL,0,0);
    }
    printf("A1_CONTRACTS %s (clipboard may be BLOCKED)\n",failed ? "FAIL" : "PASS");
    CloseLibrary((struct Library *)base); CloseDevice((struct IORequest *)timer);
    DeleteIORequest((struct IORequest *)timer); DeleteMsgPort(port);
    return failed ? 20 : 0;
}
