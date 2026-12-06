	.file	"output.c"
	.text
	.globl	list_push                       // -- Begin function list_push
	.p2align	2
	.type	list_push,@function
list_push:                              // @list_push
	.cfi_startproc
// %bb.0:
	stp	x29, x30, [sp, #-32]!           // 16-byte Folded Spill
	.cfi_def_cfa_offset 32
	stp	x20, x19, [sp, #16]             // 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 32
	.cfi_offset w19, -8
	.cfi_offset w20, -16
	.cfi_offset w30, -24
	.cfi_offset w29, -32
	ldp	w8, w9, [x0, #8]
	mov	x19, x0
	ldr	x0, [x0]
	mov	w20, w1
	cmp	w8, w9
	b.lt	.LBB0_2
// %bb.1:
	lsl	w8, w9, #1
	cmp	w9, #0
	mov	w9, #4                          // =0x4
	csel	w8, w9, w8, eq
	sbfiz	x1, x8, #2, #32
	str	w8, [x19, #12]
	bl	realloc
	ldr	w8, [x19, #8]
	str	x0, [x19]
.LBB0_2:
	add	w9, w8, #1
	str	w9, [x19, #8]
	str	w20, [x0, w8, sxtw #2]
	.cfi_def_cfa wsp, 32
	ldp	x20, x19, [sp, #16]             // 16-byte Folded Reload
	ldp	x29, x30, [sp], #32             // 16-byte Folded Reload
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end0:
	.size	list_push, .Lfunc_end0-list_push
	.cfi_endproc
                                        // -- End function
	.globl	vec_dot                         // -- Begin function vec_dot
	.p2align	2
	.type	vec_dot,@function
vec_dot:                                // @vec_dot
	.cfi_startproc
// %bb.0:
	movi	d0, #0000000000000000
	ldp	d1, d4, [x1]
	ldp	d2, d3, [x0]
	fmadd	d0, d2, d1, d0
	ldr	d1, [x0, #16]
	ldr	d2, [x1, #16]
	fmadd	d0, d3, d4, d0
	fmadd	d0, d1, d2, d0
	ret
.Lfunc_end1:
	.size	vec_dot, .Lfunc_end1-vec_dot
	.cfi_endproc
                                        // -- End function
	.globl	vec_magnitude                   // -- Begin function vec_magnitude
	.p2align	2
	.type	vec_magnitude,@function
vec_magnitude:                          // @vec_magnitude
	.cfi_startproc
// %bb.0:
	movi	d0, #0000000000000000
	ldp	d1, d2, [x0]
	fmadd	d0, d1, d1, d0
	ldr	d1, [x0, #16]
	fmadd	d0, d2, d2, d0
	fmadd	d0, d1, d1, d0
	fsqrt	d0, d0
	ret
.Lfunc_end2:
	.size	vec_magnitude, .Lfunc_end2-vec_magnitude
	.cfi_endproc
                                        // -- End function
	.globl	vec_similarity                  // -- Begin function vec_similarity
	.p2align	2
	.type	vec_similarity,@function
vec_similarity:                         // @vec_similarity
	.cfi_startproc
// %bb.0:
	movi	d0, #0000000000000000
	ldp	d1, d2, [x0]
	ldp	d5, d6, [x1]
	ldr	d4, [x0, #16]
	ldr	d16, [x1, #16]
	fmadd	d3, d1, d1, d0
	fmadd	d7, d5, d5, d0
	fmadd	d0, d1, d5, d0
	fmadd	d3, d2, d2, d3
	fmadd	d7, d6, d6, d7
	fmadd	d0, d2, d6, d0
	fmadd	d3, d4, d4, d3
	fmadd	d7, d16, d16, d7
	fmadd	d0, d4, d16, d0
	fsqrt	d3, d3
	fsqrt	d7, d7
	fmul	d1, d3, d7
	fdiv	d0, d0, d1
	ret
.Lfunc_end3:
	.size	vec_similarity, .Lfunc_end3-vec_similarity
	.cfi_endproc
                                        // -- End function
	.globl	file_read                       // -- Begin function file_read
	.p2align	2
	.type	file_read,@function
file_read:                              // @file_read
	.cfi_startproc
// %bb.0:
	stp	x29, x30, [sp, #-48]!           // 16-byte Folded Spill
	.cfi_def_cfa_offset 48
	str	x21, [sp, #16]                  // 8-byte Folded Spill
	stp	x20, x19, [sp, #32]             // 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 48
	.cfi_offset w19, -8
	.cfi_offset w20, -16
	.cfi_offset w21, -32
	.cfi_offset w30, -40
	.cfi_offset w29, -48
	adrp	x1, .L.str
	add	x1, x1, :lo12:.L.str
	bl	fopen
	cbz	x0, .LBB4_2
// %bb.1:
	mov	x1, xzr
	mov	w2, #2                          // =0x2
	mov	x20, x0
	bl	fseek
	mov	x0, x20
	bl	ftell
	mov	x21, x0
	mov	x0, x20
	bl	rewind
	add	x0, x21, #1
	bl	malloc
	mov	w1, #1                          // =0x1
	mov	x2, x21
	mov	x3, x20
	mov	x19, x0
	bl	fread
	mov	x0, x20
	strb	wzr, [x19, x21]
	bl	fclose
	b	.LBB4_3
.LBB4_2:
	mov	x19, xzr
.LBB4_3:
	mov	x0, x19
	.cfi_def_cfa wsp, 48
	ldp	x20, x19, [sp, #32]             // 16-byte Folded Reload
	ldr	x21, [sp, #16]                  // 8-byte Folded Reload
	ldp	x29, x30, [sp], #48             // 16-byte Folded Reload
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w21
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end4:
	.size	file_read, .Lfunc_end4-file_read
	.cfi_endproc
                                        // -- End function
	.globl	file_write                      // -- Begin function file_write
	.p2align	2
	.type	file_write,@function
file_write:                             // @file_write
	.cfi_startproc
// %bb.0:
	stp	x29, x30, [sp, #-32]!           // 16-byte Folded Spill
	.cfi_def_cfa_offset 32
	stp	x20, x19, [sp, #16]             // 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 32
	.cfi_offset w19, -8
	.cfi_offset w20, -16
	.cfi_offset w30, -24
	.cfi_offset w29, -32
	.cfi_remember_state
	mov	x19, x1
	adrp	x1, .L.str.1
	add	x1, x1, :lo12:.L.str.1
	bl	fopen
	cbz	x0, .LBB5_2
// %bb.1:
	mov	x20, x0
	mov	x0, x19
	mov	x1, x20
	bl	fputs
	mov	x0, x20
	.cfi_def_cfa wsp, 32
	ldp	x20, x19, [sp, #16]             // 16-byte Folded Reload
	ldp	x29, x30, [sp], #32             // 16-byte Folded Reload
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w30
	.cfi_restore w29
	b	fclose
.LBB5_2:
	.cfi_restore_state
	.cfi_def_cfa wsp, 32
	ldp	x20, x19, [sp, #16]             // 16-byte Folded Reload
	ldp	x29, x30, [sp], #32             // 16-byte Folded Reload
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end5:
	.size	file_write, .Lfunc_end5-file_write
	.cfi_endproc
                                        // -- End function
	.globl	hcode_throw                     // -- Begin function hcode_throw
	.p2align	2
	.type	hcode_throw,@function
hcode_throw:                            // @hcode_throw
	.cfi_startproc
// %bb.0:
	stp	x29, x30, [sp, #-16]!           // 16-byte Folded Spill
	.cfi_def_cfa_offset 16
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	adrp	x8, hcode_exception_msg
	mov	w1, #1                          // =0x1
	str	x0, [x8, :lo12:hcode_exception_msg]
	adrp	x0, _hcode_env
	add	x0, x0, :lo12:_hcode_env
	bl	longjmp
.Lfunc_end6:
	.size	hcode_throw, .Lfunc_end6-hcode_throw
	.cfi_endproc
                                        // -- End function
	.globl	net_get                         // -- Begin function net_get
	.p2align	2
	.type	net_get,@function
net_get:                                // @net_get
	.cfi_startproc
// %bb.0:
	stp	x29, x30, [sp, #-48]!           // 16-byte Folded Spill
	.cfi_def_cfa_offset 48
	str	x28, [sp, #16]                  // 8-byte Folded Spill
	stp	x20, x19, [sp, #32]             // 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 48
	.cfi_offset w19, -8
	.cfi_offset w20, -16
	.cfi_offset w28, -32
	.cfi_offset w30, -40
	.cfi_offset w29, -48
	sub	sp, sp, #512
	mov	x3, x0
	adrp	x2, .L.str.2
	add	x2, x2, :lo12:.L.str.2
	mov	x0, sp
	mov	w1, #512                        // =0x200
	bl	snprintf
	adrp	x1, .L.str
	add	x1, x1, :lo12:.L.str
	mov	x0, sp
	bl	popen
	cbz	x0, .LBB7_3
// %bb.1:
	mov	x19, x0
	mov	w0, #4096                       // =0x1000
	bl	malloc
	mov	w1, #1                          // =0x1
	mov	w2, #4095                       // =0xfff
	mov	x3, x19
	mov	x20, x0
	bl	fread
	cbz	x0, .LBB7_4
// %bb.2:
	strb	wzr, [x20, #4095]
	b	.LBB7_5
.LBB7_3:
	adrp	x20, .L.str.3
	add	x20, x20, :lo12:.L.str.3
	b	.LBB7_6
.LBB7_4:
	strb	wzr, [x20]
.LBB7_5:
	mov	x0, x19
	bl	pclose
.LBB7_6:
	mov	x0, x20
	add	sp, sp, #512
	.cfi_def_cfa wsp, 48
	ldp	x20, x19, [sp, #32]             // 16-byte Folded Reload
	ldr	x28, [sp, #16]                  // 8-byte Folded Reload
	ldp	x29, x30, [sp], #48             // 16-byte Folded Reload
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w28
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end7:
	.size	net_get, .Lfunc_end7-net_get
	.cfi_endproc
                                        // -- End function
	.globl	net_listen                      // -- Begin function net_listen
	.p2align	2
	.type	net_listen,@function
net_listen:                             // @net_listen
	.cfi_startproc
// %bb.0:
	sub	sp, sp, #80
	.cfi_def_cfa_offset 80
	stp	x29, x30, [sp, #32]             // 16-byte Folded Spill
	stp	x22, x21, [sp, #48]             // 16-byte Folded Spill
	stp	x20, x19, [sp, #64]             // 16-byte Folded Spill
	add	x29, sp, #32
	.cfi_def_cfa w29, 48
	.cfi_offset w19, -8
	.cfi_offset w20, -16
	.cfi_offset w21, -24
	.cfi_offset w22, -32
	.cfi_offset w30, -40
	.cfi_offset w29, -48
	mov	w20, w0
	mov	w2, wzr
	mov	w0, #2                          // =0x2
	mov	w1, #1                          // =0x1
	mov	w21, #2                         // =0x2
	mov	w22, #1                         // =0x1
	bl	socket
	tbnz	w0, #31, .LBB8_4
// %bb.1:
	sub	x3, x29, #4
	mov	w1, #1                          // =0x1
	mov	w2, #2                          // =0x2
	mov	w4, #4                          // =0x4
	mov	w19, w0
	stur	w22, [x29, #-4]
	bl	setsockopt
	rev	w8, w20
	add	x1, sp, #12
	mov	w0, w19
	lsr	w8, w8, #16
	mov	w2, #16                         // =0x10
	strh	w21, [sp, #12]
	str	wzr, [sp, #16]
	strh	w8, [sp, #14]
	bl	bind
	tbnz	w0, #31, .LBB8_3
// %bb.2:
	mov	w0, w19
	mov	w1, #5                          // =0x5
	bl	listen
	tbz	w0, #31, .LBB8_5
.LBB8_3:
	mov	w0, w19
	bl	close
.LBB8_4:
	mov	w19, #-1                        // =0xffffffff
.LBB8_5:
	mov	w0, w19
	.cfi_def_cfa wsp, 80
	ldp	x20, x19, [sp, #64]             // 16-byte Folded Reload
	ldp	x22, x21, [sp, #48]             // 16-byte Folded Reload
	ldp	x29, x30, [sp, #32]             // 16-byte Folded Reload
	add	sp, sp, #80
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w21
	.cfi_restore w22
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end8:
	.size	net_listen, .Lfunc_end8-net_listen
	.cfi_endproc
                                        // -- End function
	.globl	net_accept                      // -- Begin function net_accept
	.p2align	2
	.type	net_accept,@function
net_accept:                             // @net_accept
	.cfi_startproc
// %bb.0:
	sub	sp, sp, #48
	.cfi_def_cfa_offset 48
	stp	x29, x30, [sp, #32]             // 16-byte Folded Spill
	add	x29, sp, #32
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	mov	w8, #16                         // =0x10
	add	x1, sp, #16
	add	x2, sp, #12
	str	w8, [sp, #12]
	bl	accept
	.cfi_def_cfa wsp, 48
	ldp	x29, x30, [sp, #32]             // 16-byte Folded Reload
	add	sp, sp, #48
	.cfi_def_cfa_offset 0
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end9:
	.size	net_accept, .Lfunc_end9-net_accept
	.cfi_endproc
                                        // -- End function
	.globl	net_connect                     // -- Begin function net_connect
	.p2align	2
	.type	net_connect,@function
net_connect:                            // @net_connect
	.cfi_startproc
// %bb.0:
	sub	sp, sp, #64
	.cfi_def_cfa_offset 64
	stp	x29, x30, [sp, #16]             // 16-byte Folded Spill
	stp	x22, x21, [sp, #32]             // 16-byte Folded Spill
	stp	x20, x19, [sp, #48]             // 16-byte Folded Spill
	add	x29, sp, #16
	.cfi_def_cfa w29, 48
	.cfi_offset w19, -8
	.cfi_offset w20, -16
	.cfi_offset w21, -24
	.cfi_offset w22, -32
	.cfi_offset w30, -40
	.cfi_offset w29, -48
	mov	w21, w1
	mov	x20, x0
	mov	w0, #2                          // =0x2
	mov	w1, #1                          // =0x1
	mov	w2, wzr
	mov	w22, #2                         // =0x2
	bl	socket
	tbnz	w0, #31, .LBB10_3
// %bb.1:
	rev	w8, w21
	mov	w19, w0
	mov	w0, #2                          // =0x2
	lsr	w8, w8, #16
	mov	x1, x20
	strh	w22, [sp]
	strh	w8, [sp, #2]
	mov	x8, sp
	add	x2, x8, #4
	bl	inet_pton
	mov	x1, sp
	mov	w0, w19
	mov	w2, #16                         // =0x10
	bl	connect
	tbz	w0, #31, .LBB10_4
// %bb.2:
	mov	w0, w19
	bl	close
.LBB10_3:
	mov	w19, #-1                        // =0xffffffff
.LBB10_4:
	mov	w0, w19
	.cfi_def_cfa wsp, 64
	ldp	x20, x19, [sp, #48]             // 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             // 16-byte Folded Reload
	ldp	x29, x30, [sp, #16]             // 16-byte Folded Reload
	add	sp, sp, #64
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w21
	.cfi_restore w22
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end10:
	.size	net_connect, .Lfunc_end10-net_connect
	.cfi_endproc
                                        // -- End function
	.globl	net_send                        // -- Begin function net_send
	.p2align	2
	.type	net_send,@function
net_send:                               // @net_send
	.cfi_startproc
// %bb.0:
	stp	x29, x30, [sp, #-32]!           // 16-byte Folded Spill
	.cfi_def_cfa_offset 32
	stp	x20, x19, [sp, #16]             // 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 32
	.cfi_offset w19, -8
	.cfi_offset w20, -16
	.cfi_offset w30, -24
	.cfi_offset w29, -32
	mov	w20, w0
	mov	x0, x1
	mov	x19, x1
	bl	strlen
	mov	x2, x0
	mov	w0, w20
	mov	x1, x19
	mov	w3, wzr
	bl	send
                                        // kill: def $w0 killed $w0 killed $x0
	.cfi_def_cfa wsp, 32
	ldp	x20, x19, [sp, #16]             // 16-byte Folded Reload
	ldp	x29, x30, [sp], #32             // 16-byte Folded Reload
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end11:
	.size	net_send, .Lfunc_end11-net_send
	.cfi_endproc
                                        // -- End function
	.globl	net_recv                        // -- Begin function net_recv
	.p2align	2
	.type	net_recv,@function
net_recv:                               // @net_recv
	.cfi_startproc
// %bb.0:
	stp	x29, x30, [sp, #-32]!           // 16-byte Folded Spill
	.cfi_def_cfa_offset 32
	stp	x20, x19, [sp, #16]             // 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 32
	.cfi_offset w19, -8
	.cfi_offset w20, -16
	.cfi_offset w30, -24
	.cfi_offset w29, -32
	mov	w20, w0
	mov	w0, #4096                       // =0x1000
	bl	malloc
	mov	x19, x0
	mov	w0, w20
	mov	w2, #4095                       // =0xfff
	mov	x1, x19
	mov	w3, wzr
	bl	recv
	cmp	w0, #0
	b.le	.LBB12_2
// %bb.1:
	and	x8, x0, #0x7fffffff
	strb	wzr, [x19, x8]
	b	.LBB12_3
.LBB12_2:
	strb	wzr, [x19]
.LBB12_3:
	mov	x0, x19
	.cfi_def_cfa wsp, 32
	ldp	x20, x19, [sp, #16]             // 16-byte Folded Reload
	ldp	x29, x30, [sp], #32             // 16-byte Folded Reload
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end12:
	.size	net_recv, .Lfunc_end12-net_recv
	.cfi_endproc
                                        // -- End function
	.globl	net_close                       // -- Begin function net_close
	.p2align	2
	.type	net_close,@function
net_close:                              // @net_close
	.cfi_startproc
// %bb.0:
	b	close
.Lfunc_end13:
	.size	net_close, .Lfunc_end13-net_close
	.cfi_endproc
                                        // -- End function
	.globl	par_dot                         // -- Begin function par_dot
	.p2align	2
	.type	par_dot,@function
par_dot:                                // @par_dot
	.cfi_startproc
// %bb.0:
	sub	sp, sp, #416
	.cfi_def_cfa_offset 416
	stp	x29, x30, [sp, #320]            // 16-byte Folded Spill
	stp	x28, x27, [sp, #336]            // 16-byte Folded Spill
	stp	x26, x25, [sp, #352]            // 16-byte Folded Spill
	stp	x24, x23, [sp, #368]            // 16-byte Folded Spill
	stp	x22, x21, [sp, #384]            // 16-byte Folded Spill
	stp	x20, x19, [sp, #400]            // 16-byte Folded Spill
	add	x29, sp, #320
	.cfi_def_cfa w29, 96
	.cfi_offset w19, -8
	.cfi_offset w20, -16
	.cfi_offset w21, -24
	.cfi_offset w22, -32
	.cfi_offset w23, -40
	.cfi_offset w24, -48
	.cfi_offset w25, -56
	.cfi_offset w26, -64
	.cfi_offset w27, -72
	.cfi_offset w28, -80
	.cfi_offset w30, -88
	.cfi_offset w29, -96
	add	w8, w2, #7
	cmp	w2, #0
	mov	w19, w2
	csel	w8, w8, w2, lt
	mov	x20, x1
	mov	x21, x0
	asr	w8, w8, #3
	stp	x0, x1, [sp]
	cmp	w8, #1
	csinc	w22, w8, wzr, gt
	stp	wzr, w22, [sp, #16]
	tbz	w2, #31, .LBB14_2
// %bb.1:
	str	w19, [sp, #16]
.LBB14_2:
	mov	x1, xzr
	adrp	x2, par_dot_worker
	add	x2, x2, :lo12:par_dot_worker
	sub	x0, x29, #64
	mov	x3, sp
	sxtw	x23, w19
	str	xzr, [sp, #24]
	sub	x24, x29, #64
	mov	x25, sp
	bl	pthread_create
	lsl	w8, w22, #1
	cmp	w22, w19
	stp	x21, x20, [sp, #32]
	stp	w22, w8, [sp, #48]
	b.le	.LBB14_4
// %bb.3:
	str	w19, [sp, #48]
.LBB14_4:
	adrp	x2, par_dot_worker
	add	x2, x2, :lo12:par_dot_worker
	add	x0, x24, #8
	add	x3, x25, #32
	mov	x1, xzr
	str	xzr, [sp, #56]
	bl	pthread_create
	lsl	x8, x22, #1
	add	w24, w22, w22, lsl #1
	stp	x21, x20, [sp, #64]
	cmp	x8, x23
	stp	w8, w24, [sp, #80]
	b.le	.LBB14_6
// %bb.5:
	str	w19, [sp, #80]
.LBB14_6:
	sub	x27, x29, #64
	adrp	x2, par_dot_worker
	add	x2, x2, :lo12:par_dot_worker
	add	x0, x27, #16
	add	x3, x25, #64
	mov	x1, xzr
	str	xzr, [sp, #88]
	bl	pthread_create
	add	x25, x22, x22, lsl #1
	lsl	w8, w22, #2
	mov	x26, sp
	stp	x21, x20, [sp, #96]
	cmp	x25, x23
	stp	w25, w8, [sp, #112]
	b.le	.LBB14_8
// %bb.7:
	str	w19, [sp, #112]
.LBB14_8:
	adrp	x2, par_dot_worker
	add	x2, x2, :lo12:par_dot_worker
	add	x0, x27, #24
	add	x3, x26, #96
	mov	x1, xzr
	str	xzr, [sp, #120]
	bl	pthread_create
	lsl	x8, x22, #2
	add	w9, w22, w22, lsl #2
	stp	x21, x20, [sp, #128]
	cmp	x8, x23
	stp	w8, w9, [sp, #144]
	b.le	.LBB14_10
// %bb.9:
	str	w19, [sp, #144]
.LBB14_10:
	adrp	x2, par_dot_worker
	add	x2, x2, :lo12:par_dot_worker
	add	x0, x27, #32
	add	x3, x26, #128
	mov	x1, xzr
	str	xzr, [sp, #152]
	bl	pthread_create
	add	x8, x22, x22, lsl #2
	lsl	w9, w24, #1
	mov	x24, sp
	stp	x21, x20, [sp, #160]
	cmp	x8, x23
	stp	w8, w9, [sp, #176]
	b.le	.LBB14_12
// %bb.11:
	str	w19, [sp, #176]
.LBB14_12:
	adrp	x2, par_dot_worker
	add	x2, x2, :lo12:par_dot_worker
	add	x0, x27, #40
	add	x3, x24, #160
	mov	x1, xzr
	str	xzr, [sp, #184]
	bl	pthread_create
	lsl	x8, x25, #1
	lsl	w9, w22, #3
	stp	x21, x20, [sp, #192]
	sub	w9, w9, w22
	cmp	x8, x23
	stp	w8, w9, [sp, #208]
	b.le	.LBB14_14
// %bb.13:
	str	w19, [sp, #208]
.LBB14_14:
	sub	x25, x29, #64
	adrp	x2, par_dot_worker
	add	x2, x2, :lo12:par_dot_worker
	add	x0, x25, #48
	add	x3, x24, #192
	mov	x1, xzr
	str	xzr, [sp, #216]
	bl	pthread_create
	lsl	x8, x22, #3
	stp	x21, x20, [sp, #224]
	sub	x8, x8, x22
	stp	w8, w19, [sp, #240]
	cmp	x8, x23
	mov	x8, sp
	b.le	.LBB14_16
// %bb.15:
	str	w19, [sp, #240]
.LBB14_16:
	adrp	x2, par_dot_worker
	add	x2, x2, :lo12:par_dot_worker
	add	x0, x25, #56
	add	x3, x8, #224
	mov	x1, xzr
	str	xzr, [sp, #248]
	bl	pthread_create
	ldur	x0, [x29, #-64]
	mov	x1, xzr
	bl	pthread_join
	ldur	x0, [x29, #-56]
	ldr	x19, [sp, #24]
	mov	x1, xzr
	bl	pthread_join
	ldr	x8, [sp, #56]
	ldur	x0, [x29, #-48]
	mov	x1, xzr
	add	x19, x8, x19
	bl	pthread_join
	ldur	x0, [x29, #-40]
	ldr	x20, [sp, #88]
	mov	x1, xzr
	bl	pthread_join
	ldr	x8, [sp, #120]
	ldur	x0, [x29, #-32]
	mov	x1, xzr
	add	x8, x8, x20
	add	x19, x8, x19
	bl	pthread_join
	ldur	x0, [x29, #-24]
	ldr	x20, [sp, #152]
	mov	x1, xzr
	bl	pthread_join
	ldr	x8, [sp, #184]
	ldur	x0, [x29, #-16]
	mov	x1, xzr
	add	x20, x8, x20
	bl	pthread_join
	ldr	x8, [sp, #216]
	ldur	x0, [x29, #-8]
	mov	x1, xzr
	add	x8, x8, x20
	add	x19, x8, x19
	bl	pthread_join
	ldr	x8, [sp, #248]
	add	x0, x8, x19
	.cfi_def_cfa wsp, 416
	ldp	x20, x19, [sp, #400]            // 16-byte Folded Reload
	ldp	x22, x21, [sp, #384]            // 16-byte Folded Reload
	ldp	x24, x23, [sp, #368]            // 16-byte Folded Reload
	ldp	x26, x25, [sp, #352]            // 16-byte Folded Reload
	ldp	x28, x27, [sp, #336]            // 16-byte Folded Reload
	ldp	x29, x30, [sp, #320]            // 16-byte Folded Reload
	add	sp, sp, #416
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w21
	.cfi_restore w22
	.cfi_restore w23
	.cfi_restore w24
	.cfi_restore w25
	.cfi_restore w26
	.cfi_restore w27
	.cfi_restore w28
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end14:
	.size	par_dot, .Lfunc_end14-par_dot
	.cfi_endproc
                                        // -- End function
	.p2align	2                               // -- Begin function par_dot_worker
	.type	par_dot_worker,@function
par_dot_worker:                         // @par_dot_worker
	.cfi_startproc
// %bb.0:
	ldpsw	x13, x9, [x0, #16]
	mov	x8, x0
	cmp	w13, w9
	b.ge	.LBB15_3
// %bb.1:
	ldp	x11, x10, [x8]
	sub	x12, x9, x13
	cmp	x12, #8
	b.hs	.LBB15_4
// %bb.2:
	mov	x12, xzr
	b	.LBB15_7
.LBB15_3:
	mov	x12, xzr
	b	.LBB15_9
.LBB15_4:
	lsl	x15, x13, #2
	movi	v0.2d, #0000000000000000
	movi	v1.2d, #0000000000000000
	movi	v2.2d, #0000000000000000
	movi	v3.2d, #0000000000000000
	and	x14, x12, #0xfffffffffffffff8
	add	x16, x15, #16
	add	x13, x14, x13
	mov	x17, x14
	add	x15, x10, x16
	add	x16, x11, x16
.LBB15_5:                               // =>This Inner Loop Header: Depth=1
	ldp	q4, q7, [x15, #-16]
	subs	x17, x17, #8
	ldp	q5, q6, [x16, #-16]
	add	x15, x15, #32
	add	x16, x16, #32
	smlal2	v1.2d, v4.4s, v5.4s
	smlal	v0.2d, v4.2s, v5.2s
	smlal2	v3.2d, v7.4s, v6.4s
	smlal	v2.2d, v7.2s, v6.2s
	b.ne	.LBB15_5
// %bb.6:
	add	v0.2d, v2.2d, v0.2d
	add	v1.2d, v3.2d, v1.2d
	cmp	x12, x14
	add	v0.2d, v0.2d, v1.2d
	addp	d0, v0.2d
	fmov	x12, d0
	b.eq	.LBB15_9
.LBB15_7:
	lsl	x14, x13, #2
	sub	x9, x9, x13
	add	x11, x11, x14
	add	x10, x10, x14
.LBB15_8:                               // =>This Inner Loop Header: Depth=1
	ldrsw	x13, [x11], #4
	subs	x9, x9, #1
	ldrsw	x14, [x10], #4
	nop
	smaddl	x12, w14, w13, x12
	b.ne	.LBB15_8
.LBB15_9:
	mov	x0, xzr
	str	x12, [x8, #24]
	ret
.Lfunc_end15:
	.size	par_dot_worker, .Lfunc_end15-par_dot_worker
	.cfi_endproc
                                        // -- End function
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	4, 0x0                          // -- Begin function bench_dot
.LCPI16_0:
	.word	0                               // 0x0
	.word	1                               // 0x1
	.word	2                               // 0x2
	.word	3                               // 0x3
	.text
	.globl	bench_dot
	.p2align	2
	.type	bench_dot,@function
bench_dot:                              // @bench_dot
	.cfi_startproc
// %bb.0:
	sub	sp, sp, #128
	.cfi_def_cfa_offset 128
	str	d8, [sp, #48]                   // 8-byte Folded Spill
	stp	x29, x30, [sp, #56]             // 16-byte Folded Spill
	str	x25, [sp, #72]                  // 8-byte Folded Spill
	stp	x24, x23, [sp, #80]             // 16-byte Folded Spill
	stp	x22, x21, [sp, #96]             // 16-byte Folded Spill
	stp	x20, x19, [sp, #112]            // 16-byte Folded Spill
	add	x29, sp, #56
	.cfi_def_cfa w29, 72
	.cfi_offset w19, -8
	.cfi_offset w20, -16
	.cfi_offset w21, -24
	.cfi_offset w22, -32
	.cfi_offset w23, -40
	.cfi_offset w24, -48
	.cfi_offset w25, -56
	.cfi_offset w30, -64
	.cfi_offset w29, -72
	.cfi_offset b8, -80
	mov	w21, w0
	sbfiz	x20, x21, #2, #32
	mov	x0, x20
	bl	malloc
	mov	x19, x0
	mov	x0, x20
	bl	malloc
	cbz	x19, .LBB16_5
// %bb.1:
	mov	x20, x0
	cbz	x0, .LBB16_5
// %bb.2:
	cmp	w21, #1
	mov	w22, w21
	b.lt	.LBB16_11
// %bb.3:
	cmp	w21, #4
	b.hs	.LBB16_6
// %bb.4:
	mov	x8, xzr
	b	.LBB16_9
.LBB16_5:
	adrp	x0, .Lstr
	add	x0, x0, :lo12:.Lstr
	bl	puts
	mov	w0, #1                          // =0x1
	b	.LBB16_21
.LBB16_6:
	mov	w8, #34079                      // =0x851f
	movi	v0.4s, #100
	movi	v1.4s, #50
	movk	w8, #20971, lsl #16
	movi	v2.4s, #1
	movi	v3.4s, #4
	adrp	x9, .LCPI16_0
	dup	v4.4s, w8
	and	x8, x22, #0x7ffffffc
	ldr	q5, [x9, :lo12:.LCPI16_0]
	mov	x9, x19
	mov	x10, x20
	mov	x11, x8
.LBB16_7:                               // =>This Inner Loop Header: Depth=1
	umull2	v6.2d, v5.4s, v4.4s
	umull	v7.2d, v5.2s, v4.2s
	subs	x11, x11, #4
	mov	v16.16b, v5.16b
	add	v17.4s, v5.4s, v3.4s
	uzp2	v6.4s, v7.4s, v6.4s
	ushr	v7.4s, v6.4s, #4
	ushr	v6.4s, v6.4s, #5
	mls	v5.4s, v7.4s, v1.4s
	mls	v16.4s, v6.4s, v0.4s
	add	v5.4s, v5.4s, v2.4s
	str	q16, [x9], #16
	str	q5, [x10], #16
	mov	v5.16b, v17.16b
	b.ne	.LBB16_7
// %bb.8:
	cmp	x8, x22
	b.eq	.LBB16_11
.LBB16_9:
	lsl	x12, x8, #2
	mov	w13, #34079                     // =0x851f
	add	w9, w8, #1
	sub	x10, x22, x8
	movk	w13, #20971, lsl #16
	mov	w14, #50                        // =0x32
	add	x11, x20, x12
	add	x12, x19, x12
	mov	w15, #100                       // =0x64
.LBB16_10:                              // =>This Inner Loop Header: Depth=1
	umull	x16, w8, w13
	subs	x10, x10, #1
	lsr	x17, x16, #37
	lsr	x16, x16, #36
	msub	w17, w17, w15, w8
	add	w8, w8, #1
	msub	w16, w16, w14, w9
	add	w9, w9, #1
	str	w17, [x12], #4
	str	w16, [x11], #4
	b.ne	.LBB16_10
.LBB16_11:
	sub	x1, x29, #24
	mov	w0, #1                          // =0x1
	bl	clock_gettime
	ldur	d0, [x29, #-16]
	mov	x23, #145685290680320           // =0x848000000000
	mov	x24, #70368744177664            // =0x400000000000
	movk	x23, #16686, lsl #48
	movk	x24, #16527, lsl #48
	cmp	w21, #1
	scvtf	d0, d0
	fmov	d1, x23
	fmov	d2, x24
	fdiv	d0, d0, d1
	ldur	d1, [x29, #-24]
	scvtf	d1, d1
	fmadd	d0, d1, d2, d0
	str	q0, [sp, #16]                   // 16-byte Folded Spill
	b.lt	.LBB16_14
// %bb.12:
	cmp	w21, #8
	b.hs	.LBB16_15
// %bb.13:
	mov	x8, xzr
	mov	x25, xzr
	b	.LBB16_18
.LBB16_14:
	mov	x25, xzr
	b	.LBB16_20
.LBB16_15:
	movi	v0.2d, #0000000000000000
	movi	v1.2d, #0000000000000000
	and	x8, x22, #0x7ffffff8
	movi	v2.2d, #0000000000000000
	movi	v3.2d, #0000000000000000
	add	x9, x20, #16
	add	x10, x19, #16
	mov	x11, x8
.LBB16_16:                              // =>This Inner Loop Header: Depth=1
	ldp	q4, q7, [x9, #-16]
	subs	x11, x11, #8
	ldp	q5, q6, [x10, #-16]
	add	x9, x9, #32
	add	x10, x10, #32
	smlal2	v1.2d, v4.4s, v5.4s
	smlal	v0.2d, v4.2s, v5.2s
	smlal2	v3.2d, v7.4s, v6.4s
	smlal	v2.2d, v7.2s, v6.2s
	b.ne	.LBB16_16
// %bb.17:
	add	v0.2d, v2.2d, v0.2d
	add	v1.2d, v3.2d, v1.2d
	cmp	x8, x22
	add	v0.2d, v0.2d, v1.2d
	addp	d0, v0.2d
	fmov	x25, d0
	b.eq	.LBB16_20
.LBB16_18:
	lsl	x10, x8, #2
	sub	x8, x22, x8
	add	x9, x20, x10
	add	x10, x19, x10
.LBB16_19:                              // =>This Inner Loop Header: Depth=1
	ldrsw	x11, [x10], #4
	subs	x8, x8, #1
	ldrsw	x12, [x9], #4
	nop
	smaddl	x25, w12, w11, x25
	b.ne	.LBB16_19
.LBB16_20:
	sub	x1, x29, #24
	mov	w0, #1                          // =0x1
	bl	clock_gettime
	ldur	q0, [x29, #-24]
	mov	x0, x19
	mov	x1, x20
	mov	w2, w21
	str	q0, [sp]                        // 16-byte Folded Spill
	bl	par_dot
	mov	x22, x0
	sub	x1, x29, #24
	mov	w0, #1                          // =0x1
	bl	clock_gettime
	ldur	q0, [x29, #-24]
	ldr	q3, [sp]                        // 16-byte Folded Reload
	dup	v2.2d, x23
	adrp	x0, .L.str.5
	add	x0, x0, :lo12:.L.str.5
	mov	w1, w21
	zip2	v1.2d, v3.2d, v0.2d
	zip1	v0.2d, v3.2d, v0.2d
	scvtf	v1.2d, v1.2d
	scvtf	v0.2d, v0.2d
	fdiv	v2.2d, v1.2d, v2.2d
	dup	v1.2d, x24
	fmla	v2.2d, v1.2d, v0.2d
	str	q2, [sp]                        // 16-byte Folded Spill
	bl	printf
	ldp	q2, q1, [sp]                    // 32-byte Folded Reload
	adrp	x0, .L.str.6
	add	x0, x0, :lo12:.L.str.6
	dup	v0.2d, v2.d[0]
	mov	v0.d[0], v1.d[0]
	fsub	v0.2d, v2.2d, v0.2d
	str	q0, [sp, #16]                   // 16-byte Folded Spill
                                        // kill: def $d0 killed $d0 killed $q0
	bl	printf
	ldr	q0, [sp, #16]                   // 16-byte Folded Reload
	adrp	x0, .L.str.7
	add	x0, x0, :lo12:.L.str.7
	mov	d8, v0.d[1]
	fmov	d0, d8
	bl	printf
	ldr	q0, [sp, #16]                   // 16-byte Folded Reload
	adrp	x0, .L.str.8
	add	x0, x0, :lo12:.L.str.8
	fdiv	d0, d0, d8
	bl	printf
	adrp	x8, .L.str.11
	add	x8, x8, :lo12:.L.str.11
	cmp	x25, x22
	adrp	x9, .L.str.10
	add	x9, x9, :lo12:.L.str.10
	adrp	x0, .L.str.9
	add	x0, x0, :lo12:.L.str.9
	csel	x1, x9, x8, eq
	bl	printf
	mov	x0, x19
	bl	free
	mov	x0, x20
	bl	free
	mov	w0, wzr
.LBB16_21:
	.cfi_def_cfa wsp, 128
	ldp	x20, x19, [sp, #112]            // 16-byte Folded Reload
	ldr	x25, [sp, #72]                  // 8-byte Folded Reload
	ldp	x22, x21, [sp, #96]             // 16-byte Folded Reload
	ldr	d8, [sp, #48]                   // 8-byte Folded Reload
	ldp	x24, x23, [sp, #80]             // 16-byte Folded Reload
	ldp	x29, x30, [sp, #56]             // 16-byte Folded Reload
	add	sp, sp, #128
	.cfi_def_cfa_offset 0
	.cfi_restore w19
	.cfi_restore w20
	.cfi_restore w21
	.cfi_restore w22
	.cfi_restore w23
	.cfi_restore w24
	.cfi_restore w25
	.cfi_restore w30
	.cfi_restore w29
	.cfi_restore b8
	ret
.Lfunc_end16:
	.size	bench_dot, .Lfunc_end16-bench_dot
	.cfi_endproc
                                        // -- End function
	.globl	main                            // -- Begin function main
	.p2align	2
	.type	main,@function
main:                                   // @main
	.cfi_startproc
// %bb.0:
	stp	x29, x30, [sp, #-16]!           // 16-byte Folded Spill
	.cfi_def_cfa_offset 16
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	adrp	x0, .Lstr.17
	add	x0, x0, :lo12:.Lstr.17
	bl	puts
	adrp	x0, .Lstr.18
	add	x0, x0, :lo12:.Lstr.18
	bl	puts
	mov	w0, #33920                      // =0x8480
	movk	w0, #30, lsl #16
	bl	bench_dot
	adrp	x0, .Lstr.19
	add	x0, x0, :lo12:.Lstr.19
	bl	puts
	mov	w0, #11520                      // =0x2d00
	movk	w0, #305, lsl #16
	bl	bench_dot
	adrp	x0, .Lstr.20
	add	x0, x0, :lo12:.Lstr.20
	bl	puts
	mov	w0, wzr
	.cfi_def_cfa wsp, 16
	ldp	x29, x30, [sp], #16             // 16-byte Folded Reload
	.cfi_def_cfa_offset 0
	.cfi_restore w30
	.cfi_restore w29
	ret
.Lfunc_end17:
	.size	main, .Lfunc_end17-main
	.cfi_endproc
                                        // -- End function
	.type	.L.str,@object                  // @.str
	.section	.rodata.str1.1,"aMS",@progbits,1
.L.str:
	.asciz	"r"
	.size	.L.str, 2

	.type	.L.str.1,@object                // @.str.1
.L.str.1:
	.asciz	"w"
	.size	.L.str.1, 2

	.type	hcode_exception_msg,@object     // @hcode_exception_msg
	.data
	.p2align	3, 0x0
hcode_exception_msg:
	.xword	.L.str.16
	.size	hcode_exception_msg, 8

	.type	_hcode_env,@object              // @_hcode_env
	.local	_hcode_env
	.comm	_hcode_env,256,8
	.type	.L.str.2,@object                // @.str.2
	.section	.rodata.str1.1,"aMS",@progbits,1
.L.str.2:
	.asciz	"curl -s '%s'"
	.size	.L.str.2, 13

	.type	.L.str.3,@object                // @.str.3
.L.str.3:
	.asciz	"Error: Could not execute curl"
	.size	.L.str.3, 30

	.type	.L.str.5,@object                // @.str.5
.L.str.5:
	.asciz	"elements      : %d\n"
	.size	.L.str.5, 20

	.type	.L.str.6,@object                // @.str.6
.L.str.6:
	.asciz	"sequential    : %.2f ms\n"
	.size	.L.str.6, 25

	.type	.L.str.7,@object                // @.str.7
.L.str.7:
	.asciz	"parallel x8   : %.2f ms\n"
	.size	.L.str.7, 25

	.type	.L.str.8,@object                // @.str.8
.L.str.8:
	.asciz	"speedup       : %.2fx\n"
	.size	.L.str.8, 23

	.type	.L.str.9,@object                // @.str.9
.L.str.9:
	.asciz	"results match : %s\n"
	.size	.L.str.9, 20

	.type	.L.str.10,@object               // @.str.10
.L.str.10:
	.asciz	"YES"
	.size	.L.str.10, 4

	.type	.L.str.11,@object               // @.str.11
.L.str.11:
	.asciz	"NO"
	.size	.L.str.11, 3

	.type	.L.str.16,@object               // @.str.16
.L.str.16:
	.zero	1
	.size	.L.str.16, 1

	.type	.Lstr,@object                   // @str
	.section	.rodata.str1.4,"aMS",@progbits,1
	.p2align	2, 0x0
.Lstr:
	.asciz	"alloc failed"
	.size	.Lstr, 13

	.type	.Lstr.17,@object                // @str.17
	.p2align	2, 0x0
.Lstr.17:
	.asciz	"=== H-Code Parallel Compute: scaling test ==="
	.size	.Lstr.17, 46

	.type	.Lstr.18,@object                // @str.18
	.p2align	2, 0x0
.Lstr.18:
	.asciz	"--- n = 2,000,000 (overhead dominates) ---"
	.size	.Lstr.18, 43

	.type	.Lstr.19,@object                // @str.19
	.p2align	2, 0x0
.Lstr.19:
	.asciz	"--- n = 20,000,000 (work dominates) ---"
	.size	.Lstr.19, 40

	.type	.Lstr.20,@object                // @str.20
	.p2align	2, 0x0
.Lstr.20:
	.asciz	"=== same kernel, different workload ==="
	.size	.Lstr.20, 40

	.ident	"clang version 21.1.8"
	.section	".note.GNU-stack","",@progbits
