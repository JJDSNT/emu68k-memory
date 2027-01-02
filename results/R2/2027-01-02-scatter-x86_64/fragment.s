/* Original 68000 hunk payload, entry at offset zero. */
    .text
    .globl _start
_start:
    movem.l %d2-%d7/%a2-%a6,-(%sp)
    movea.l 4.w,%a6
    move.l #2,%d1
    jsr -216(%a6)
    move.l %d0,%d5
    beq failure
    move.l #4,%d1
    jsr -216(%a6)
    move.l %d0,%d6
    move.l #0x20004,%d1
    jsr -216(%a6)
    cmp.l %d6,%d0
    bhi failure
    move.l #0x80004,%d1
    jsr -216(%a6)
    cmp.l %d6,%d0
    blo failure

    moveq #64,%d0
    move.l #0x10002,%d1
    jsr -198(%a6)
    tst.l %d0
    beq failure
    movea.l %d0,%a2
    cmpa.l #0x200000,%a2
    bhs failure
    move.l #0x12345678,(%a2)

    move.l #41943040,%d0
    move.l #0x10004,%d1
    jsr -198(%a6)
    tst.l %d0
    beq fixed_limit
    movea.l %d0,%a3
    movea.l %a3,%a5
    adda.l #41943036,%a5
    tst.l (%a3)
    bne failure
    tst.l (%a5)
    bne failure
    move.l #0x70494e75,(%a5)
    jsr (%a5)
    cmp.l #73,%d0
    bne failure

    /* Exercise every virtual page, including donor boundaries. */
    movea.l %a3,%a0
    move.w #10239,%d4
fill_pages:
    move.l #0x2a5e4561,(%a0)
    lea 4096(%a0),%a0
    dbra %d4,fill_pages

    move.l #734003200,%d0
    moveq #4,%d1
    jsr -198(%a6)
    tst.l %d0
    bne failure
    movea.l %a3,%a0
    move.w #10239,%d4
check_pages:
    cmpi.l #0x2a5e4561,(%a0)
    bne failure
    lea 4096(%a0),%a0
    dbra %d4,check_pages

    move.l #36700160,%d0
    move.l #0x10004,%d1
    jsr -684(%a6)
    tst.l %d0
    beq failure
    movea.l %d0,%a4
    tst.l (%a4)
    bne failure
    move.l #0xa55a1234,(%a4)
    cmpi.l #0x12345678,(%a2)
    bne failure
    cmpi.l #0x70494e75,(%a5)
    bne failure

    lea dosname(%pc),%a1
    moveq #0,%d0
    jsr -552(%a6)
    tst.l %d0
    beq failure
    move.l %d0,%d7
    movea.l %d0,%a6
    lea filename(%pc),%a0
    move.l %a0,%d1
    move.l #1006,%d2
    jsr -30(%a6)
    tst.l %d0
    beq failure
    move.l %d0,%d4
    move.l %d4,%d1
    move.l %a4,%d2
    moveq #4,%d3
    jsr -48(%a6)
    cmp.l #4,%d0
    bne failure
    move.l %d4,%d1
    jsr -36(%a6)
    movea.l 4.w,%a6
    movea.l %d7,%a1
    jsr -414(%a6)

    movea.l %a3,%a1
    move.l #41943040,%d0
    jsr -210(%a6)
    movea.l %a4,%a1
    jsr -690(%a6)
    cmpi.l #0x12345678,(%a2)
    bne failure
    movea.l %a2,%a1
    moveq #64,%d0
    jsr -210(%a6)
    moveq #42,%d0
    bra return
fixed_limit:
    movea.l %a2,%a1
    moveq #64,%d0
    jsr -210(%a6)
    moveq #7,%d0
    bra return
failure:
    moveq #20,%d0
return:
    movem.l (%sp)+,%d2-%d7/%a2-%a6
    rts
dosname:
    .asciz "dos.library"
filename:
    .asciz "RAM:r2-wire"
