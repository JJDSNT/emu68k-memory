/* Eight big-endian u32 fields reported to the native pressure probe. */
    .ifndef R2_RETRY_SIZE
    .equ R2_RETRY_SIZE, 1048576
    .endif

    .text
    .globl _start
_start:
    movem.l %d2-%d7/%a2-%a6,-(%sp)
    suba.l #32,%sp
    movea.l %sp,%a5
    movea.l 4.w,%a6
    moveq #4,%d1
    jsr -216(%a6)
    move.l %d0,(%a5)
    move.l #0x20004,%d1
    jsr -216(%a6)
    move.l %d0,4(%a5)
    move.l %d0,%d6
    move.l #0x80004,%d1
    jsr -216(%a6)
    move.l %d0,8(%a5)
    clr.l 16(%a5)
    clr.l 24(%a5)
    clr.l 28(%a5)
    move.l %d6,%d0
    moveq #4,%d1
    jsr -198(%a6)
    move.l %d0,12(%a5)
    beq retry

    movea.l %d0,%a2
    movea.l %a2,%a3
    adda.l %d6,%a3
    move.b #0x6c,(%a2)
    move.b #0xa7,-(%a3)
    cmpi.b #0x6c,(%a2)
    bne failure
    cmpi.b #0xa7,(%a3)
    bne failure
    moveq #4,%d1
    jsr -216(%a6)
    move.l %d0,16(%a5)
    movea.l %a2,%a1
    move.l %d6,%d0
    jsr -210(%a6)
    moveq #1,%d0
    move.l %d0,28(%a5)
    bra report

retry:
    move.l #R2_RETRY_SIZE,%d0
    moveq #4,%d1
    jsr -198(%a6)
    move.l %d0,24(%a5)
    beq report
    movea.l %d0,%a1
    move.l #R2_RETRY_SIZE,%d0
    jsr -210(%a6)

report:
    move.l #0x20004,%d1
    jsr -216(%a6)
    move.l %d0,20(%a5)
    lea dos_name(%pc),%a1
    moveq #0,%d0
    jsr -552(%a6)
    tst.l %d0
    beq failure
    movea.l %d0,%a6
    move.l %d0,%d7
    lea result_name(%pc),%a0
    move.l %a0,%d1
    move.l #1006,%d2
    jsr -30(%a6)
    tst.l %d0
    beq failure
    move.l %d0,%d5
    move.l %d0,%d1
    move.l %a5,%d2
    moveq #32,%d3
    jsr -48(%a6)
    move.l %d0,%d4
    move.l %d5,%d1
    jsr -36(%a6)
    movea.l 4.w,%a6
    movea.l %d7,%a1
    jsr -414(%a6)
    cmpi.l #32,%d4
    bne failure
    moveq #42,%d0
    bra return
failure:
    moveq #20,%d0
return:
    adda.l #32,%sp
    movem.l (%sp)+,%d2-%d7/%a2-%a6
    rts
dos_name:
    .asciz "dos.library"
result_name:
    .asciz "RAM:r2-avail.out"
