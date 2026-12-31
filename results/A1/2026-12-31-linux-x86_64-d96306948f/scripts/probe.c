/* Original A1 controller. Includes unchanged pinned setup; no emulator edits. */
#define __M68KEMU_NOLIBBASE__
#include "m68kemu_run.c"
#include <devices/timer.h>
#include <proto/timer.h>
#include <dos/dosextens.h>
#include <stdlib.h>

struct Device *TimerBase;
static struct M68KEmuLibBase *base;
static unsigned serial;
static ULONG frequency;
static UQUAD tick(void) {
    struct EClockVal v; ReadEClock(&v);
    return ((UQUAD)v.ev_hi << 32) | v.ev_lo;
}
static void row(const char *work, int rep, int count, unsigned id, const char *phase,
                struct M68KEmuContext *ctx, ULONG live, UQUAD elapsed) {
    ULONG free = AvailMem(MEMF_ANY), low = AvailMem(MEMF_31BIT);
    printf("ROW %s %d %d %u %s %p %p %p %lu %lu %lu %lu %llu",
        work, rep, count, id, phase, ctx, ctx ? ctx->mem : NULL,
        ctx ? ctx->mem + ctx->mem_size : NULL,
        (unsigned long)(ctx ? ctx->mem_size : 0), (unsigned long)free,
        (unsigned long)low, (unsigned long)live, (unsigned long long)elapsed);
    for (int i = 0; i < 3; ++i) {
        ULONG req = i == 0 ? 0 : i == 1 ? MEMF_CHIP : MEMF_FAST;
        printf(" %lu %lu %lu", (unsigned long)(ctx ? M68KEmu_HeapAvail(ctx, req) : 0),
            (unsigned long)(ctx ? M68KEmu_HeapAvail(ctx, req | MEMF_LARGEST) : 0),
            (unsigned long)(ctx ? M68KEmu_HeapAvail(ctx, req | MEMF_TOTAL) : 0));
    }
    printf("\n");
}
static const UBYTE minimal[] = {
    0,0,3,0xf3, 0,0,0,0, 0,0,0,1, 0,0,0,0, 0,0,0,0, 0,0,0,1,
    0,0,3,0xe9, 0,0,0,1, 0x70,42,0x4e,0x75, 0,0,3,0xf2
};
static int simple(int rep, int count) {
    struct M68KEmuContext *contexts[10] = {0};
    unsigned ids[10];
    ULONG available = AvailMem(MEMF_ANY);
    if ((UQUAD)count * (M68KEMU_MEM_SIZE + sizeof(*contexts[0])) > available / 2) {
        printf("SKIP B04 rep=%d count=%d reason=half-native-free available=%lu\n", rep, count, (unsigned long)available);
        return 0;
    }
    row("B04", rep, count, 0, "before_create", NULL, 0, 0);
    for (int i = 0; i < count; ++i) {
        UQUAD start = tick();
        contexts[i] = M68KEmu_CreateContext(base); ids[i] = ++serial;
        if (!contexts[i]) { printf("FAIL B04 create index=%d\n", i); return 1; }
        row("B04", rep, count, ids[i], "after_create", contexts[i], 0, tick() - start);
        for (int j = 0; j < i; ++j)
            if (contexts[i] == contexts[j] || contexts[i]->mem == contexts[j]->mem) return 1;
    }
    for (int i = 0; i < count; ++i) {
        struct M68KEmuContext *ctx = contexts[i];
        ULONG entry = M68KEmu_LoadHunksFromMemory(ctx, (UBYTE *)minimal, sizeof(minimal));
        UQUAD start = tick();
        LONG result = entry ? setup_and_execute(ctx, entry, "", 0, 0, "A1 minimal", BNULL, base) : -1;
        row("B04", rep, count, ids[i], "after_execution", ctx, 0, tick() - start);
        printf("RESULT B04 rep=%d count=%d id=%u rc=%ld expected=42 alive=%lu engine=%d external_chipset=0\n",
            rep, count, ids[i], (long)result, (unsigned long)ctx->alive,
            (int)ctx->eng_run);
        if (result != 42) return 1;
    }
    for (int i = count - 1; i >= 0; --i) {
        UQUAD start = tick();
        m68k_context_release(contexts[i]);
        row("B04", rep, count, ids[i], "after_teardown", NULL, 0, tick() - start);
    }
    return 0;
}
struct Observe {
    struct M68KEmuContext *ctx;
    struct Task *main_task;
    ULONG state, size, signal_mask;
    unsigned id;
    int rep, failed;
    volatile int done;
};
static LONG observer(void) {
    struct Process *me = (struct Process *)FindTask(NULL);
    struct Observe *o = me->pr_Task.tc_UserData;
    const char *names[] = {"before_allocate", "after_allocate", "after_touch", "after_free"};
    for (int expected = 1; expected <= 4; ++expected) {
        ULONG phase = 0;
        for (int n = 0; n < 500; ++n) {
            phase = m68k_read32(o->ctx, o->state);
            if (phase == (ULONG)expected || phase == 99) break;
            Delay(1);
        }
        if (phase != (ULONG)expected) {
            printf("FAIL B02 phase=%lu expected=%d id=%u\n", (unsigned long)phase, expected, o->id);
            o->failed = 1;
            Signal(o->main_task, o->signal_mask);
            break;
        }
        ULONG address = m68k_read32(o->ctx, o->state + 4);
        ULONG live = expected == 2 || expected == 3 ? o->size : 0;
        row("B02", o->rep, 1, o->id, names[expected - 1], o->ctx, live, 0);
        int counters_ok = 1;
        for (int i = 0; i < 6; ++i) {
            ULONG req = (i < 3 ? MEMF_CHIP : MEMF_FAST) |
                (i % 3 == 1 ? MEMF_LARGEST : i % 3 == 2 ? MEMF_TOTAL : 0);
            if (m68k_read32(o->ctx, o->state + 16 + i * 4) != M68KEmu_HeapAvail(o->ctx, req)) counters_ok = 0;
        }
        int touch_ok = 1;
        if (expected == 3) {
            if (!address || address > o->ctx->mem_size || o->size > o->ctx->mem_size - address) touch_ok = 0;
            else {
                for (ULONG j = 0; j < o->size; j += 4096)
                    if (o->ctx->mem[address + j] != 0xa5) touch_ok = 0;
                if (o->ctx->mem[address + o->size - 1] != 0x5a) touch_ok = 0;
            }
        }
        printf("CHECK B02 id=%u phase=%d address=%lu size=%lu counters_ok=%d touch_ok=%d pointer_roundtrip=%d\n",
            o->id, expected, (unsigned long)address, (unsigned long)o->size, counters_ok, touch_ok,
            address ? host_to_m68k(o->ctx, m68k_to_host(o->ctx, address)) == address : 1);
        if (!counters_ok || !touch_ok) o->failed = 1;
        Signal(o->main_task, o->signal_mask);
    }
    o->done = 1;
    return 0;
}
static int phases(int rep, ULONG size, ULONG flags, ULONG data_offset) {
    char path[100];
    snprintf(path, sizeof(path), "SYS:Fixtures/phases-%lu-%lu", (unsigned long)size, (unsigned long)flags);
    BPTR f = Open(path, MODE_OLDFILE);
    if (!f) { printf("FAIL open fixture %s\n", path); return 1; }
    UBYTE file[2048];
    LONG length = Read(f, file, sizeof(file)); Close(f);
    unsigned id = ++serial;
    row("B02", rep, 1, id, "before_create", NULL, 0, 0);
    UQUAD start = tick();
    struct M68KEmuContext *ctx = M68KEmu_CreateContext(base);
    if (!ctx) return 1;
    row("B02", rep, 1, id, "after_create", ctx, 0, tick() - start);
    ULONG entry = M68KEmu_LoadHunksFromMemory(ctx, file, length);
    if (!entry) { printf("FAIL hunk loader\n"); m68k_context_release(ctx); return 1; }
    struct Observe o = {.ctx=ctx, .main_task=FindTask(NULL), .state=entry+data_offset,
        .size=size, .id=id, .rep=rep};
    BYTE signal_bit = AllocSignal(-1);
    if (signal_bit < 0) { printf("FAIL signal unavailable\n"); m68k_context_release(ctx); return 1; }
    o.signal_mask = 1UL << signal_bit;
    m68k_write32(ctx, o.state + 8, o.signal_mask);
    struct Process *watch = CreateNewProcTags(NP_Entry, (IPTR)observer, NP_Name, (IPTR)"A1Observer",
        NP_UserData, (IPTR)&o, NP_StackSize, 131072, NP_Output, (IPTR)Output(), NP_CloseOutput, FALSE,
        NP_Error, (IPTR)Output(), NP_CloseError, FALSE, TAG_DONE);
    if (!watch) { FreeSignal(signal_bit); m68k_context_release(ctx); return 1; }
    LONG result = setup_and_execute(ctx, entry, "", 0, 0, "A1 phases", BNULL, base);
    for (int n = 0; n < 500 && (!o.done || FindTask("A1Observer")); ++n) Delay(1);
    if (!o.done || FindTask("A1Observer")) { printf("FAIL observer lifecycle\n"); return 1; }
    FreeSignal(signal_bit);
    row("B02", rep, 1, id, "after_execution", ctx, 0, 0);
    printf("RESULT B02 rep=%d id=%u size=%lu flags=%lu rc=%ld expected=42 alive=%lu observer_failed=%d\n",
        rep, id, (unsigned long)size, (unsigned long)flags, (long)result, (unsigned long)ctx->alive, o.failed);
    start = tick(); m68k_context_release(ctx);
    row("B02", rep, 1, id, "after_teardown", NULL, 0, tick() - start);
    return result != 42 || o.failed;
}
int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    struct MsgPort *port = CreateMsgPort();
    struct timerequest *timer = port ? (struct timerequest *)CreateIORequest(port, sizeof(*timer)) : NULL;
    if (!timer || OpenDevice("timer.device", UNIT_VBLANK, (struct IORequest *)timer, 0)) return 20;
    TimerBase = timer->tr_node.io_Device;
    struct EClockVal initial; frequency = ReadEClock(&initial);
    base = (struct M68KEmuLibBase *)OpenLibrary("m68kemu.library", 1);
    if (!base) return 20;
    printf("META frequency=%lu context_size=%lu arena_size=%lu internal_fixture=1\n",
        (unsigned long)frequency, (unsigned long)sizeof(struct M68KEmuContext), (unsigned long)M68KEMU_MEM_SIZE);
    int failed = 0;
    for (int r = 0; r < 5; ++r) { row("CONTROL", r, 0, 0, "warm_idle", NULL, 0, 0); Delay(1); }
    for (int r = 0; r < 5 && !failed; ++r) {
        for (int n = 1; n <= 10 && !failed; n = n == 1 ? 2 : n == 2 ? 5 : 10 + (n == 10))
            failed = simple(r, n);
        const ULONG sizes[] = {4096,4096,262144,262144,1048576,4194304};
        const ULONG flags[] = {2,4,2,4,2,4};
        /* Generator uses a fixed instruction sequence; read its emitted index. */
        BPTR index = Open("SYS:Fixtures/index.txt", MODE_OLDFILE);
        char line[100];
        for (int i = 0; i < 6 && !failed; ++i) {
            char name[80]; unsigned offset;
            if (!index || !FGets(index, line, sizeof(line)) || sscanf(line, "%79s %u", name, &offset) != 2) { failed = 1; break; }
            failed = phases(r, sizes[i], flags[i], offset);
        }
        if (index) Close(index);
    }
    printf("A1_PROBE %s\n", failed ? "FAIL" : "PASS");
    CloseLibrary((struct Library *)base);
    CloseDevice((struct IORequest *)timer); DeleteIORequest((struct IORequest *)timer); DeleteMsgPort(port);
    return failed ? 20 : 0;
}
