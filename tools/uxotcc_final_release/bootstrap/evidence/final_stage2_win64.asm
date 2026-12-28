bits 64
default rel
extern uxp_init
extern uxp_source_len
extern uxp_source_byte
extern uxp_putc
extern uxp_puti
extern uxp_putfrag
extern uxp_finish
extern uxp_report
extern parse_expression
extern parse_statement
section .bss
source_length: resd 1
source_pos: resd 1
source_line: resd 1
source_col: resd 1
tok_kind: resd 1
tok_value: resd 1
tok_name: resd 1
tok_line: resd 1
tok_col: resd 1
peek_ready: resd 1
peek_kind_value: resd 1
peek_value_value: resd 1
peek_name_value: resd 1
peek_line_value: resd 1
peek_col_value: resd 1
raw_kind: resd 1
raw_value: resd 1
raw_name: resd 1
raw_line: resd 1
raw_col: resd 1
name_data: resd 65536
name_start: resd 1024
name_length: resd 1024
name_count: resd 1
name_data_count: resd 1
mir_op: resd 16384
mir_a: resd 16384
mir_b: resd 16384
mir_text: resd 16384
mir_count: resd 1
local_name: resd 256
local_count: resd 1
parameter_count: resd 1
function_name: resd 1
global_name: resd 256
global_size: resd 256
global_offset: resd 256
global_count: resd 1
global_bytes: resd 1
extern_name: resd 64
extern_arity: resd 64
extern_count: resd 1
temporary_param: resd 4
temporary_param_count: resd 1
loop_stack: resd 64
loop_depth: resd 1
next_control_id: resd 1
function_count: resd 1
found_main: resd 1
failed: resd 1
outputs_started: resd 1
section .text

global fail
fail:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, dword [rel failed]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_fail_else_1
    mov eax, 1
    push rax
    pop rax
    mov dword [rel failed], eax
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel tok_line]
    push rax
    mov eax, dword [rel tok_col]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call uxp_report
    add rsp, 32
    push rax
    add rsp, 8
.L_fail_else_1:
    mov eax, 1
    push rax
    pop rax
    neg eax
    push rax
    pop rax
    jmp .L_fail_return
    xor eax, eax
.L_fail_return:
    mov rsp, rbp
    pop rbp
    ret

global char_at
char_at:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_char_at_else_2
    mov eax, 0
    push rax
    pop rax
    jmp .L_char_at_return
.L_char_at_else_2:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel source_length]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_char_at_else_3
    mov eax, 0
    push rax
    pop rax
    jmp .L_char_at_return
.L_char_at_else_3:
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call uxp_source_byte
    add rsp, 32
    push rax
    pop rax
    jmp .L_char_at_return
    xor eax, eax
.L_char_at_return:
    mov rsp, rbp
    pop rbp
    ret

global current_char
current_char:
    push rbp
    mov rbp, rsp
    mov eax, dword [rel source_pos]
    push rax
    pop rcx
    sub rsp, 32
    call char_at
    add rsp, 32
    push rax
    pop rax
    jmp .L_current_char_return
    xor eax, eax
.L_current_char_return:
    mov rsp, rbp
    pop rbp
    ret

global next_char
next_char:
    push rbp
    mov rbp, rsp
    mov eax, dword [rel source_pos]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rcx
    sub rsp, 32
    call char_at
    add rsp, 32
    push rax
    pop rax
    jmp .L_next_char_return
    xor eax, eax
.L_next_char_return:
    mov rsp, rbp
    pop rbp
    ret

global advance_char
advance_char:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_advance_char_else_4
    mov eax, 0
    push rax
    pop rax
    jmp .L_advance_char_return
.L_advance_char_else_4:
    mov eax, dword [rel source_pos]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel source_pos], eax
    mov eax, dword [rbp-4]
    push rax
    mov eax, 10
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_advance_char_else_5
    mov eax, dword [rel source_line]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel source_line], eax
    mov eax, 1
    push rax
    pop rax
    mov dword [rel source_col], eax
    jmp .L_advance_char_ifend_5
.L_advance_char_else_5:
    mov eax, dword [rel source_col]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel source_col], eax
.L_advance_char_ifend_5:
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_advance_char_return
    xor eax, eax
.L_advance_char_return:
    mov rsp, rbp
    pop rbp
    ret

global is_digit
is_digit:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, dword [rbp-4]
    push rax
    mov eax, 48
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_digit_else_6
    mov eax, 0
    push rax
    pop rax
    jmp .L_is_digit_return
.L_is_digit_else_6:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 57
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setg al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_digit_else_7
    mov eax, 0
    push rax
    pop rax
    jmp .L_is_digit_return
.L_is_digit_else_7:
    mov eax, 1
    push rax
    pop rax
    jmp .L_is_digit_return
    xor eax, eax
.L_is_digit_return:
    mov rsp, rbp
    pop rbp
    ret

global is_alpha
is_alpha:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, dword [rbp-4]
    push rax
    mov eax, 97
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_alpha_else_8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 122
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_alpha_else_9
    mov eax, 1
    push rax
    pop rax
    jmp .L_is_alpha_return
.L_is_alpha_else_9:
.L_is_alpha_else_8:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 65
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_alpha_else_10
    mov eax, dword [rbp-4]
    push rax
    mov eax, 90
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_alpha_else_11
    mov eax, 1
    push rax
    pop rax
    jmp .L_is_alpha_return
.L_is_alpha_else_11:
.L_is_alpha_else_10:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 95
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_alpha_else_12
    mov eax, 1
    push rax
    pop rax
    jmp .L_is_alpha_return
.L_is_alpha_else_12:
    mov eax, 0
    push rax
    pop rax
    jmp .L_is_alpha_return
    xor eax, eax
.L_is_alpha_return:
    mov rsp, rbp
    pop rbp
    ret

global name_char
name_char:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel name_start]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rcx
    lea r10, [rel name_data]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    jmp .L_name_char_return
    xor eax, eax
.L_name_char_return:
    mov rsp, rbp
    pop rbp
    ret

global same_source_name
same_source_name:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov dword [rbp-12], r8d
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel name_length]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, dword [rbp-12]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_same_source_name_else_13
    mov eax, 0
    push rax
    pop rax
    jmp .L_same_source_name_return
.L_same_source_name_else_13:
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_same_source_name_loop_14:
    mov eax, dword [rbp-16]
    push rax
    mov eax, dword [rbp-12]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_same_source_name_break_14
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rbp-16]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, dword [rbp-8]
    push rax
    mov eax, dword [rbp-16]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rcx
    sub rsp, 40
    call char_at
    add rsp, 40
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_same_source_name_else_15
    mov eax, 0
    push rax
    pop rax
    jmp .L_same_source_name_return
.L_same_source_name_else_15:
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_same_source_name_loop_14
.L_same_source_name_break_14:
    mov eax, 1
    push rax
    pop rax
    jmp .L_same_source_name_return
    xor eax, eax
.L_same_source_name_return:
    mov rsp, rbp
    pop rbp
    ret

global intern_range
intern_range:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_intern_range_else_16
    mov eax, 9001
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_intern_range_return
.L_intern_range_else_16:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 64
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_intern_range_else_17
    mov eax, 9002
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_intern_range_return
.L_intern_range_else_17:
    mov eax, 1
    push rax
    pop rax
    mov dword [rbp-12], eax
.L_intern_range_loop_18:
    mov eax, dword [rbp-12]
    push rax
    mov eax, dword [rel name_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_intern_range_break_18
    mov eax, dword [rbp-12]
    push rax
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call same_source_name
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_intern_range_else_19
    mov eax, dword [rbp-12]
    push rax
    pop rax
    jmp .L_intern_range_return
.L_intern_range_else_19:
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    jmp .L_intern_range_loop_18
.L_intern_range_break_18:
    mov eax, dword [rel name_count]
    push rax
    mov eax, 1024
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_intern_range_else_20
    mov eax, 9003
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_intern_range_return
.L_intern_range_else_20:
    mov eax, dword [rel name_data_count]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    mov eax, 65536
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_intern_range_else_21
    mov eax, 9004
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_intern_range_return
.L_intern_range_else_21:
    mov eax, dword [rel name_count]
    push rax
    mov eax, dword [rel name_data_count]
    push rax
    pop rax
    pop rcx
    lea r10, [rel name_start]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rel name_count]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rax
    pop rcx
    lea r10, [rel name_length]
    mov dword [r10+rcx*4], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_intern_range_loop_22:
    mov eax, dword [rbp-16]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_intern_range_break_22
    mov eax, dword [rel name_data_count]
    push rax
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rbp-16]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rcx
    sub rsp, 40
    call char_at
    add rsp, 40
    push rax
    pop rax
    pop rcx
    lea r10, [rel name_data]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rel name_data_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel name_data_count], eax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_intern_range_loop_22
.L_intern_range_break_22:
    mov eax, dword [rel name_count]
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rel name_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel name_count], eax
    mov eax, dword [rbp-12]
    push rax
    pop rax
    jmp .L_intern_range_return
    xor eax, eax
.L_intern_range_return:
    mov rsp, rbp
    pop rbp
    ret

global keyword_kind
keyword_kind:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel name_length]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 3
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_23
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 105
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_24
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 110
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_25
    mov eax, dword [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 116
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_26
    mov eax, 258
    push rax
    pop rax
    jmp .L_keyword_kind_return
.L_keyword_kind_else_26:
.L_keyword_kind_else_25:
.L_keyword_kind_else_24:
.L_keyword_kind_else_23:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 6
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_27
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 114
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_28
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 101
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_29
    mov eax, dword [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 116
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_30
    mov eax, dword [rbp-4]
    push rax
    mov eax, 3
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 117
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_31
    mov eax, dword [rbp-4]
    push rax
    mov eax, 4
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 114
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_32
    mov eax, dword [rbp-4]
    push rax
    mov eax, 5
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 110
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_33
    mov eax, 259
    push rax
    pop rax
    jmp .L_keyword_kind_return
.L_keyword_kind_else_33:
.L_keyword_kind_else_32:
.L_keyword_kind_else_31:
.L_keyword_kind_else_30:
.L_keyword_kind_else_29:
.L_keyword_kind_else_28:
.L_keyword_kind_else_27:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_34
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 105
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_35
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 102
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_36
    mov eax, 260
    push rax
    pop rax
    jmp .L_keyword_kind_return
.L_keyword_kind_else_36:
.L_keyword_kind_else_35:
.L_keyword_kind_else_34:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_37
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 101
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_38
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 108
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_39
    mov eax, dword [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 115
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_40
    mov eax, dword [rbp-4]
    push rax
    mov eax, 3
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 101
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_41
    mov eax, 261
    push rax
    pop rax
    jmp .L_keyword_kind_return
.L_keyword_kind_else_41:
.L_keyword_kind_else_40:
.L_keyword_kind_else_39:
.L_keyword_kind_else_38:
.L_keyword_kind_else_37:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 5
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_42
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 119
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_43
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 104
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_44
    mov eax, dword [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 105
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_45
    mov eax, dword [rbp-4]
    push rax
    mov eax, 3
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 108
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_46
    mov eax, dword [rbp-4]
    push rax
    mov eax, 4
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 101
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_47
    mov eax, 262
    push rax
    pop rax
    jmp .L_keyword_kind_return
.L_keyword_kind_else_47:
.L_keyword_kind_else_46:
.L_keyword_kind_else_45:
.L_keyword_kind_else_44:
.L_keyword_kind_else_43:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 98
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_48
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 114
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_49
    mov eax, dword [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 101
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_50
    mov eax, dword [rbp-4]
    push rax
    mov eax, 3
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 97
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_51
    mov eax, dword [rbp-4]
    push rax
    mov eax, 4
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 107
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_keyword_kind_else_52
    mov eax, 263
    push rax
    pop rax
    jmp .L_keyword_kind_return
.L_keyword_kind_else_52:
.L_keyword_kind_else_51:
.L_keyword_kind_else_50:
.L_keyword_kind_else_49:
.L_keyword_kind_else_48:
.L_keyword_kind_else_42:
    mov eax, 256
    push rax
    pop rax
    jmp .L_keyword_kind_return
    xor eax, eax
.L_keyword_kind_return:
    mov rsp, rbp
    pop rbp
    ret

global skip_space_comments
skip_space_comments:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
.L_skip_space_comments_loop_53:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_break_53
    mov eax, 1
    push rax
    pop rax
    mov dword [rbp-8], eax
.L_skip_space_comments_loop_54:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_break_54
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rbp-4]
    push rax
    mov eax, 32
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_55
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rax
    mov dword [rbp-8], eax
    jmp .L_skip_space_comments_ifend_55
.L_skip_space_comments_else_55:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 9
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_56
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rax
    mov dword [rbp-8], eax
    jmp .L_skip_space_comments_ifend_56
.L_skip_space_comments_else_56:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 13
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_57
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rax
    mov dword [rbp-8], eax
    jmp .L_skip_space_comments_ifend_57
.L_skip_space_comments_else_57:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 10
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_58
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rax
    mov dword [rbp-8], eax
.L_skip_space_comments_else_58:
.L_skip_space_comments_ifend_57:
.L_skip_space_comments_ifend_56:
.L_skip_space_comments_ifend_55:
    jmp .L_skip_space_comments_loop_54
.L_skip_space_comments_break_54:
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    mov eax, 47
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_59
    sub rsp, 32
    call next_char
    add rsp, 32
    push rax
    mov eax, 47
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_60
.L_skip_space_comments_loop_61:
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_break_61
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    mov eax, 10
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_62
    jmp .L_skip_space_comments_break_61
.L_skip_space_comments_else_62:
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_skip_space_comments_loop_61
.L_skip_space_comments_break_61:
    jmp .L_skip_space_comments_ifend_60
.L_skip_space_comments_else_60:
    sub rsp, 32
    call next_char
    add rsp, 32
    push rax
    mov eax, 42
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_63
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
.L_skip_space_comments_loop_64:
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_break_64
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    mov eax, 42
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_65
    sub rsp, 32
    call next_char
    add rsp, 32
    push rax
    mov eax, 47
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_66
    jmp .L_skip_space_comments_break_64
.L_skip_space_comments_else_66:
.L_skip_space_comments_else_65:
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_skip_space_comments_loop_64
.L_skip_space_comments_break_64:
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_else_67
    mov eax, 9005
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_skip_space_comments_return
.L_skip_space_comments_else_67:
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_skip_space_comments_ifend_63
.L_skip_space_comments_else_63:
    mov eax, 0
    push rax
    pop rax
    jmp .L_skip_space_comments_return
.L_skip_space_comments_ifend_63:
.L_skip_space_comments_ifend_60:
    jmp .L_skip_space_comments_ifend_59
.L_skip_space_comments_else_59:
    mov eax, 0
    push rax
    pop rax
    jmp .L_skip_space_comments_return
.L_skip_space_comments_ifend_59:
    jmp .L_skip_space_comments_loop_53
.L_skip_space_comments_break_53:
    mov eax, 0
    push rax
    pop rax
    jmp .L_skip_space_comments_return
    xor eax, eax
.L_skip_space_comments_return:
    mov rsp, rbp
    pop rbp
    ret

global lex_raw
lex_raw:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rel source_line]
    push rax
    pop rax
    mov dword [rel raw_line], eax
    mov eax, dword [rel source_col]
    push rax
    pop rax
    mov dword [rel raw_col], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel raw_value], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel raw_name], eax
    sub rsp, 32
    call skip_space_comments
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel source_line]
    push rax
    pop rax
    mov dword [rel raw_line], eax
    mov eax, dword [rel source_col]
    push rax
    pop rax
    mov dword [rel raw_col], eax
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_68
    mov eax, 0
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, 0
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_68:
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call is_alpha
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_69
    mov eax, dword [rel source_pos]
    push rax
    pop rax
    mov dword [rbp-8], eax
.L_lex_raw_loop_70:
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    pop rcx
    sub rsp, 32
    call is_alpha
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_break_70
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_lex_raw_loop_70
.L_lex_raw_break_70:
.L_lex_raw_loop_71:
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    pop rcx
    sub rsp, 32
    call is_digit
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_break_71
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
.L_lex_raw_loop_72:
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    pop rcx
    sub rsp, 32
    call is_alpha
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_break_72
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_lex_raw_loop_72
.L_lex_raw_break_72:
    jmp .L_lex_raw_loop_71
.L_lex_raw_break_71:
    mov eax, dword [rbp-8]
    push rax
    mov eax, dword [rel source_pos]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call intern_range
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    pop rax
    mov dword [rel raw_name], eax
    mov eax, dword [rbp-12]
    push rax
    pop rcx
    sub rsp, 32
    call keyword_kind
    add rsp, 32
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rel raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_69:
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call is_digit
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_73
    mov eax, 0
    push rax
    pop rax
    mov dword [rel raw_value], eax
.L_lex_raw_loop_74:
    sub rsp, 32
    call current_char
    add rsp, 32
    push rax
    pop rcx
    sub rsp, 32
    call is_digit
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_break_74
    mov eax, dword [rel raw_value]
    push rax
    mov eax, 10
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    sub rsp, 40
    call current_char
    add rsp, 40
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    mov eax, 48
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rel raw_value], eax
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_lex_raw_loop_74
.L_lex_raw_break_74:
    mov eax, 257
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rel raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_73:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 61
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_75
    sub rsp, 32
    call next_char
    add rsp, 32
    push rax
    mov eax, 61
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_76
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 264
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rel raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_76:
.L_lex_raw_else_75:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 33
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_77
    sub rsp, 32
    call next_char
    add rsp, 32
    push rax
    mov eax, 61
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_78
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 265
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rel raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_78:
.L_lex_raw_else_77:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 60
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_79
    sub rsp, 32
    call next_char
    add rsp, 32
    push rax
    mov eax, 61
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_80
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 266
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rel raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_80:
.L_lex_raw_else_79:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 62
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_81
    sub rsp, 32
    call next_char
    add rsp, 32
    push rax
    mov eax, 61
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_82
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 267
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rel raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_82:
.L_lex_raw_else_81:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 43
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_83
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_83:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 45
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_84
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_84:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 42
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_85
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_85:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 47
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_86
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_86:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 37
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_87
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_87:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 40
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_88
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_88:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 41
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_89
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_89:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 123
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_90
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_90:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 125
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_91
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_91:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 91
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_92
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_92:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 93
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_93
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_93:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 59
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_94
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_94:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 44
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_95
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_95:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 61
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_96
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_96:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 60
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_97
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_97:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 62
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_98
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_98:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 33
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_lex_raw_else_99
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel raw_kind], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_99:
    sub rsp, 32
    call advance_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 9006
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_lex_raw_return
    xor eax, eax
.L_lex_raw_return:
    mov rsp, rbp
    pop rbp
    ret

global copy_raw_current
copy_raw_current:
    push rbp
    mov rbp, rsp
    mov eax, dword [rel raw_kind]
    push rax
    pop rax
    mov dword [rel tok_kind], eax
    mov eax, dword [rel raw_value]
    push rax
    pop rax
    mov dword [rel tok_value], eax
    mov eax, dword [rel raw_name]
    push rax
    pop rax
    mov dword [rel tok_name], eax
    mov eax, dword [rel raw_line]
    push rax
    pop rax
    mov dword [rel tok_line], eax
    mov eax, dword [rel raw_col]
    push rax
    pop rax
    mov dword [rel tok_col], eax
    mov eax, dword [rel tok_kind]
    push rax
    pop rax
    jmp .L_copy_raw_current_return
    xor eax, eax
.L_copy_raw_current_return:
    mov rsp, rbp
    pop rbp
    ret

global advance_token
advance_token:
    push rbp
    mov rbp, rsp
    mov eax, dword [rel peek_ready]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_advance_token_else_100
    mov eax, dword [rel peek_kind_value]
    push rax
    pop rax
    mov dword [rel tok_kind], eax
    mov eax, dword [rel peek_value_value]
    push rax
    pop rax
    mov dword [rel tok_value], eax
    mov eax, dword [rel peek_name_value]
    push rax
    pop rax
    mov dword [rel tok_name], eax
    mov eax, dword [rel peek_line_value]
    push rax
    pop rax
    mov dword [rel tok_line], eax
    mov eax, dword [rel peek_col_value]
    push rax
    pop rax
    mov dword [rel tok_col], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel peek_ready], eax
    mov eax, dword [rel tok_kind]
    push rax
    pop rax
    jmp .L_advance_token_return
.L_advance_token_else_100:
    sub rsp, 32
    call lex_raw
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call copy_raw_current
    add rsp, 32
    push rax
    pop rax
    jmp .L_advance_token_return
    xor eax, eax
.L_advance_token_return:
    mov rsp, rbp
    pop rbp
    ret

global peek_token
peek_token:
    push rbp
    mov rbp, rsp
    mov eax, dword [rel peek_ready]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_peek_token_else_101
    sub rsp, 32
    call lex_raw
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel raw_kind]
    push rax
    pop rax
    mov dword [rel peek_kind_value], eax
    mov eax, dword [rel raw_value]
    push rax
    pop rax
    mov dword [rel peek_value_value], eax
    mov eax, dword [rel raw_name]
    push rax
    pop rax
    mov dword [rel peek_name_value], eax
    mov eax, dword [rel raw_line]
    push rax
    pop rax
    mov dword [rel peek_line_value], eax
    mov eax, dword [rel raw_col]
    push rax
    pop rax
    mov dword [rel peek_col_value], eax
    mov eax, 1
    push rax
    pop rax
    mov dword [rel peek_ready], eax
.L_peek_token_else_101:
    mov eax, dword [rel peek_kind_value]
    push rax
    pop rax
    jmp .L_peek_token_return
    xor eax, eax
.L_peek_token_return:
    mov rsp, rbp
    pop rbp
    ret

global expect
expect:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_expect_else_102
    mov eax, 9100
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_expect_return
.L_expect_else_102:
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_expect_return
    xor eax, eax
.L_expect_return:
    mov rsp, rbp
    pop rbp
    ret

global is_main_name
is_main_name:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel name_length]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_main_name_else_103
    mov eax, 0
    push rax
    pop rax
    jmp .L_is_main_name_return
.L_is_main_name_else_103:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 109
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_main_name_else_104
    mov eax, 0
    push rax
    pop rax
    jmp .L_is_main_name_return
.L_is_main_name_else_104:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 97
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_main_name_else_105
    mov eax, 0
    push rax
    pop rax
    jmp .L_is_main_name_return
.L_is_main_name_else_105:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 105
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_main_name_else_106
    mov eax, 0
    push rax
    pop rax
    jmp .L_is_main_name_return
.L_is_main_name_else_106:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 3
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call name_char
    add rsp, 32
    push rax
    mov eax, 110
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_is_main_name_else_107
    mov eax, 0
    push rax
    pop rax
    jmp .L_is_main_name_return
.L_is_main_name_else_107:
    mov eax, 1
    push rax
    pop rax
    jmp .L_is_main_name_return
    xor eax, eax
.L_is_main_name_return:
    mov rsp, rbp
    pop rbp
    ret

global find_global
find_global:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
.L_find_global_loop_108:
    mov eax, dword [rbp-8]
    push rax
    mov eax, dword [rel global_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_find_global_break_108
    mov eax, dword [rbp-8]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_find_global_else_109
    mov eax, dword [rbp-8]
    push rax
    pop rax
    jmp .L_find_global_return
.L_find_global_else_109:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-8], eax
    jmp .L_find_global_loop_108
.L_find_global_break_108:
    mov eax, 1
    push rax
    pop rax
    neg eax
    push rax
    pop rax
    jmp .L_find_global_return
    xor eax, eax
.L_find_global_return:
    mov rsp, rbp
    pop rbp
    ret

global add_global
add_global:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rel outputs_started]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_add_global_else_110
    mov eax, 9201
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_add_global_return
.L_add_global_else_110:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_add_global_else_111
    mov eax, 9202
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_add_global_return
.L_add_global_else_111:
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call find_global
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_add_global_else_112
    mov eax, 9203
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_add_global_return
.L_add_global_else_112:
    mov eax, dword [rel global_count]
    push rax
    mov eax, 256
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_add_global_else_113
    mov eax, 9204
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_add_global_return
.L_add_global_else_113:
    mov eax, dword [rel global_count]
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    pop rcx
    lea r10, [rel global_name]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rax
    pop rcx
    lea r10, [rel global_size]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, dword [rel global_bytes]
    push rax
    pop rax
    pop rcx
    lea r10, [rel global_offset]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rel global_bytes]
    push rax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel global_bytes], eax
    mov eax, dword [rel global_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel global_count], eax
    mov eax, dword [rbp-12]
    push rax
    pop rax
    jmp .L_add_global_return
    xor eax, eax
.L_add_global_return:
    mov rsp, rbp
    pop rbp
    ret

global find_extern
find_extern:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
.L_find_extern_loop_114:
    mov eax, dword [rbp-8]
    push rax
    mov eax, dword [rel extern_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_find_extern_break_114
    mov eax, dword [rbp-8]
    push rax
    pop rcx
    lea r10, [rel extern_name]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_find_extern_else_115
    mov eax, dword [rbp-8]
    push rax
    pop rax
    jmp .L_find_extern_return
.L_find_extern_else_115:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-8], eax
    jmp .L_find_extern_loop_114
.L_find_extern_break_114:
    mov eax, 1
    push rax
    pop rax
    neg eax
    push rax
    pop rax
    jmp .L_find_extern_return
    xor eax, eax
.L_find_extern_return:
    mov rsp, rbp
    pop rbp
    ret

global add_extern
add_extern:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rel outputs_started]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_add_extern_else_116
    mov eax, 9210
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_add_extern_return
.L_add_extern_else_116:
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call find_extern
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_add_extern_else_117
    mov eax, dword [rbp-12]
    push rax
    pop rcx
    lea r10, [rel extern_arity]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_add_extern_else_118
    mov eax, 9211
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_add_extern_return
.L_add_extern_else_118:
    mov eax, dword [rbp-12]
    push rax
    pop rax
    jmp .L_add_extern_return
.L_add_extern_else_117:
    mov eax, dword [rel extern_count]
    push rax
    mov eax, 64
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_add_extern_else_119
    mov eax, 9212
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_add_extern_return
.L_add_extern_else_119:
    mov eax, dword [rel extern_count]
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    pop rcx
    lea r10, [rel extern_name]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rax
    pop rcx
    lea r10, [rel extern_arity]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rel extern_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel extern_count], eax
    mov eax, dword [rbp-12]
    push rax
    pop rax
    jmp .L_add_extern_return
    xor eax, eax
.L_add_extern_return:
    mov rsp, rbp
    pop rbp
    ret

global find_local
find_local:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
.L_find_local_loop_120:
    mov eax, dword [rbp-8]
    push rax
    mov eax, dword [rel local_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_find_local_break_120
    mov eax, dword [rbp-8]
    push rax
    pop rcx
    lea r10, [rel local_name]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_find_local_else_121
    mov eax, dword [rbp-8]
    push rax
    pop rax
    jmp .L_find_local_return
.L_find_local_else_121:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-8], eax
    jmp .L_find_local_loop_120
.L_find_local_break_120:
    mov eax, 1
    push rax
    pop rax
    neg eax
    push rax
    pop rax
    jmp .L_find_local_return
    xor eax, eax
.L_find_local_return:
    mov rsp, rbp
    pop rbp
    ret

global add_local
add_local:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call find_local
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_add_local_else_122
    mov eax, 9220
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_add_local_return
.L_add_local_else_122:
    mov eax, dword [rel local_count]
    push rax
    mov eax, 256
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_add_local_else_123
    mov eax, 9221
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_add_local_return
.L_add_local_else_123:
    mov eax, dword [rel local_count]
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rbp-8]
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    pop rcx
    lea r10, [rel local_name]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rel local_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel local_count], eax
    mov eax, dword [rbp-8]
    push rax
    pop rax
    jmp .L_add_local_return
    xor eax, eax
.L_add_local_return:
    mov rsp, rbp
    pop rbp
    ret

global emit_mir
emit_mir:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov dword [rbp-12], r8d
    mov dword [rbp-16], r9d
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-20], eax
    mov eax, dword [rel mir_count]
    push rax
    mov eax, 16384
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_mir_else_124
    mov eax, 9230
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_emit_mir_return
.L_emit_mir_else_124:
    mov eax, dword [rel mir_count]
    push rax
    pop rax
    mov dword [rbp-20], eax
    mov eax, dword [rbp-20]
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    pop rcx
    lea r10, [rel mir_op]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rbp-20]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rax
    pop rcx
    lea r10, [rel mir_a]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rbp-20]
    push rax
    mov eax, dword [rbp-12]
    push rax
    pop rax
    pop rcx
    lea r10, [rel mir_b]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rbp-20]
    push rax
    mov eax, dword [rbp-16]
    push rax
    pop rax
    pop rcx
    lea r10, [rel mir_text]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rel mir_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel mir_count], eax
    mov eax, dword [rbp-20]
    push rax
    pop rax
    jmp .L_emit_mir_return
    xor eax, eax
.L_emit_mir_return:
    mov rsp, rbp
    pop rbp
    ret

global patch_mir_b
patch_mir_b:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_patch_mir_b_else_125
    mov eax, 9231
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_patch_mir_b_return
.L_patch_mir_b_else_125:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel mir_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_patch_mir_b_else_126
    mov eax, 9232
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_patch_mir_b_return
.L_patch_mir_b_else_126:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rax
    pop rcx
    lea r10, [rel mir_b]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rbp-8]
    push rax
    pop rax
    jmp .L_patch_mir_b_return
    xor eax, eax
.L_patch_mir_b_return:
    mov rsp, rbp
    pop rbp
    ret

global new_control
new_control:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rel next_control_id]
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rel next_control_id]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel next_control_id], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_new_control_return
    xor eax, eax
.L_new_control_return:
    mov rsp, rbp
    pop rbp
    ret

global output_char
output_char:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call uxp_putc
    add rsp, 32
    push rax
    pop rax
    jmp .L_output_char_return
    xor eax, eax
.L_output_char_return:
    mov rsp, rbp
    pop rbp
    ret

global output_fragment
output_fragment:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call uxp_putfrag
    add rsp, 32
    push rax
    pop rax
    jmp .L_output_fragment_return
    xor eax, eax
.L_output_fragment_return:
    mov rsp, rbp
    pop rbp
    ret

global output_integer
output_integer:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call uxp_puti
    add rsp, 32
    push rax
    pop rax
    jmp .L_output_integer_return
    xor eax, eax
.L_output_integer_return:
    mov rsp, rbp
    pop rbp
    ret

global output_name
output_name:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
.L_output_name_loop_127:
    mov eax, dword [rbp-12]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rcx
    lea r10, [rel name_length]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_output_name_break_127
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rbp-8]
    push rax
    mov eax, dword [rbp-12]
    push rax
    pop rdx
    pop rcx
    sub rsp, 40
    call name_char
    add rsp, 40
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    jmp .L_output_name_loop_127
.L_output_name_break_127:
    mov eax, 0
    push rax
    pop rax
    jmp .L_output_name_return
    xor eax, eax
.L_output_name_return:
    mov rsp, rbp
    pop rbp
    ret

global output_newline
output_newline:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, dword [rbp-4]
    push rax
    mov eax, 10
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    pop rax
    jmp .L_output_newline_return
    xor eax, eax
.L_output_newline_return:
    mov rsp, rbp
    pop rbp
    ret

global output_indent
output_indent:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
.L_output_indent_loop_128:
    mov eax, dword [rbp-12]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_output_indent_break_128
    mov eax, dword [rbp-4]
    push rax
    mov eax, 32
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 32
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    jmp .L_output_indent_loop_128
.L_output_indent_break_128:
    mov eax, 0
    push rax
    pop rax
    jmp .L_output_indent_return
    xor eax, eax
.L_output_indent_return:
    mov rsp, rbp
    pop rbp
    ret

global line_fragment
line_fragment:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    pop rax
    jmp .L_line_fragment_return
    xor eax, eax
.L_line_fragment_return:
    mov rsp, rbp
    pop rbp
    ret

global put_condition
put_condition:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, dword [rbp-8]
    push rax
    mov eax, 11
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_put_condition_else_129
    mov eax, dword [rbp-4]
    push rax
    mov eax, 101
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
.L_put_condition_else_129:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 12
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_put_condition_else_130
    mov eax, dword [rbp-4]
    push rax
    mov eax, 110
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 101
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
.L_put_condition_else_130:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 13
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_put_condition_else_131
    mov eax, dword [rbp-4]
    push rax
    mov eax, 108
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
.L_put_condition_else_131:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 14
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_put_condition_else_132
    mov eax, dword [rbp-4]
    push rax
    mov eax, 108
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 101
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
.L_put_condition_else_132:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 15
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_put_condition_else_133
    mov eax, dword [rbp-4]
    push rax
    mov eax, 103
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
.L_put_condition_else_133:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 103
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 101
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
    xor eax, eax
.L_put_condition_return:
    mov rsp, rbp
    pop rbp
    ret

global begin_outputs
begin_outputs:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rel outputs_started]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_begin_outputs_else_134
    mov eax, 0
    push rax
    pop rax
    jmp .L_begin_outputs_return
.L_begin_outputs_else_134:
    mov eax, 1
    push rax
    pop rax
    mov dword [rel outputs_started], eax
    mov eax, 1
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 2
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_begin_outputs_loop_135:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel extern_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_begin_outputs_break_135
    mov eax, 1
    push rax
    mov eax, 3
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel extern_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_begin_outputs_loop_135
.L_begin_outputs_break_135:
    mov eax, 1
    push rax
    mov eax, 4
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_begin_outputs_loop_136:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel global_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_begin_outputs_break_136
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 5
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel global_size]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_begin_outputs_loop_136
.L_begin_outputs_break_136:
    mov eax, 1
    push rax
    mov eax, 6
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 64
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_begin_outputs_loop_137:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel extern_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_begin_outputs_break_137
    mov eax, 2
    push rax
    mov eax, 65
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel extern_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_begin_outputs_loop_137
.L_begin_outputs_break_137:
    mov eax, 2
    push rax
    mov eax, 66
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 67
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_begin_outputs_loop_138:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel global_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_begin_outputs_break_138
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 68
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel global_size]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_begin_outputs_loop_138
.L_begin_outputs_break_138:
    mov eax, 2
    push rax
    mov eax, 69
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 82
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_begin_outputs_loop_139:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel extern_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_begin_outputs_break_139
    mov eax, 3
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_indent
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 83
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel extern_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 84
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel extern_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov dword [rel temporary_param_count], eax
.L_begin_outputs_loop_140:
    mov eax, dword [rel temporary_param_count]
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel extern_arity]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_begin_outputs_break_140
    mov eax, 3
    push rax
    mov eax, 85
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel temporary_param_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel temporary_param_count], eax
    jmp .L_begin_outputs_loop_140
.L_begin_outputs_break_140:
    mov eax, 3
    push rax
    mov eax, 86
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_begin_outputs_loop_139
.L_begin_outputs_break_139:
    mov eax, 3
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_indent
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 87
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_begin_outputs_return
    xor eax, eax
.L_begin_outputs_return:
    mov rsp, rbp
    pop rbp
    ret

global local_offset
local_offset:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    pop rax
    jmp .L_local_offset_return
    xor eax, eax
.L_local_offset_return:
    mov rsp, rbp
    pop rbp
    ret

global round_frame
round_frame:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_round_frame_else_141
    mov eax, 0
    push rax
    pop rax
    jmp .L_round_frame_return
.L_round_frame_else_141:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 15
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    mov eax, 16
    push rax
    pop r10
    pop rax
    cdq
    idiv r10d
    push rax
    mov eax, 16
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    pop rax
    jmp .L_round_frame_return
    xor eax, eax
.L_round_frame_return:
    mov rsp, rbp
    pop rbp
    ret

global emit_win_function
emit_win_function:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-20], eax
    mov eax, dword [rel local_count]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    pop rcx
    sub rsp, 32
    call round_frame
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 7
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 9
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 10
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setg al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_142
    mov eax, 1
    push rax
    mov eax, 11
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-12]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_win_function_else_142:
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_emit_win_function_loop_143:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel parameter_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_break_143
    mov eax, 1
    push rax
    mov eax, 12
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 40
    call local_offset
    add rsp, 40
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_144
    mov eax, 1
    push rax
    mov eax, 13
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_144
.L_emit_win_function_else_144:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_145
    mov eax, 1
    push rax
    mov eax, 14
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_145
.L_emit_win_function_else_145:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_146
    mov eax, 1
    push rax
    mov eax, 15
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_146
.L_emit_win_function_else_146:
    mov eax, 1
    push rax
    mov eax, 16
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_win_function_ifend_146:
.L_emit_win_function_ifend_145:
.L_emit_win_function_ifend_144:
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_emit_win_function_loop_143
.L_emit_win_function_break_143:
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_emit_win_function_loop_147:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel mir_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_break_147
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_op]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_148
    mov eax, 1
    push rax
    mov eax, 17
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_148
.L_emit_win_function_else_148:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_149
    mov eax, 1
    push rax
    mov eax, 19
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    sub rsp, 40
    call local_offset
    add rsp, 40
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 20
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_149
.L_emit_win_function_else_149:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 3
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_150
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 22
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    sub rsp, 40
    call local_offset
    add rsp, 40
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 23
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_150
.L_emit_win_function_else_150:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_151
    mov eax, dword [rbp-8]
    push rax
    mov eax, 8
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_152
    mov eax, 1
    push rax
    mov eax, 24
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_153
    mov eax, 1
    push rax
    mov eax, 25
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_153
.L_emit_win_function_else_153:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 5
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_154
    mov eax, 1
    push rax
    mov eax, 26
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_154
.L_emit_win_function_else_154:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 6
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_155
    mov eax, 1
    push rax
    mov eax, 27
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_155
.L_emit_win_function_else_155:
    mov eax, 1
    push rax
    mov eax, 28
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 29
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-8]
    push rax
    mov eax, 8
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_156
    mov eax, 1
    push rax
    mov eax, 30
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_win_function_else_156:
.L_emit_win_function_ifend_155:
.L_emit_win_function_ifend_154:
.L_emit_win_function_ifend_153:
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_152
.L_emit_win_function_else_152:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 9
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_157
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 31
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_157
.L_emit_win_function_else_157:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 10
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_158
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 32
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 33
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 34
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_158
.L_emit_win_function_else_158:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 11
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_159
    mov eax, dword [rbp-8]
    push rax
    mov eax, 16
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_160
    mov eax, 1
    push rax
    mov eax, 24
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 35
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 36
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call put_condition
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 37
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 34
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_160
.L_emit_win_function_else_160:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 17
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_161
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    mov dword [rbp-20], eax
    mov eax, dword [rbp-20]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_162
    mov eax, 1
    push rax
    mov eax, 38
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_emit_win_function_else_162:
    mov eax, dword [rbp-20]
    push rax
    mov eax, 3
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_163
    mov eax, 1
    push rax
    mov eax, 39
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_emit_win_function_else_163:
    mov eax, dword [rbp-20]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_164
    mov eax, 1
    push rax
    mov eax, 40
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_emit_win_function_else_164:
    mov eax, dword [rbp-20]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_165
    mov eax, 1
    push rax
    mov eax, 41
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_emit_win_function_else_165:
    mov eax, dword [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cdq
    idiv r10d
    mov eax, edx
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_166
    mov eax, 1
    push rax
    mov eax, 131
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_166
.L_emit_win_function_else_166:
    mov eax, 1
    push rax
    mov eax, 132
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_win_function_ifend_166:
    mov eax, 1
    push rax
    mov eax, 42
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_text]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cdq
    idiv r10d
    mov eax, edx
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_167
    mov eax, 1
    push rax
    mov eax, 133
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_167
.L_emit_win_function_else_167:
    mov eax, 1
    push rax
    mov eax, 134
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_win_function_ifend_167:
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_161
.L_emit_win_function_else_161:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 18
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_168
    mov eax, 1
    push rax
    mov eax, 44
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_168
.L_emit_win_function_else_168:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 19
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_169
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 45
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 46
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_169
.L_emit_win_function_else_169:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 20
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_170
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 32
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 47
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 48
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_170
.L_emit_win_function_else_170:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 21
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_171
    mov eax, 1
    push rax
    mov eax, 45
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 49
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 50
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 48
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_171
.L_emit_win_function_else_171:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 22
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_172
    mov eax, 1
    push rax
    mov eax, 50
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_b]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_173
    mov eax, 1
    push rax
    mov eax, 49
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_173
.L_emit_win_function_else_173:
    mov eax, 1
    push rax
    mov eax, 48
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_win_function_ifend_173:
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_172
.L_emit_win_function_else_172:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 23
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_174
    mov eax, 1
    push rax
    mov eax, 50
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 51
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_174
.L_emit_win_function_else_174:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 24
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_175
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 32
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 47
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 52
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_175
.L_emit_win_function_else_175:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 25
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_176
    mov eax, 1
    push rax
    mov eax, 45
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 51
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 50
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 52
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_176
.L_emit_win_function_else_176:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 26
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_177
    mov eax, 1
    push rax
    mov eax, 45
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 52
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_177
.L_emit_win_function_else_177:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 27
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_178
    mov eax, 1
    push rax
    mov eax, 59
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 58
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_178
.L_emit_win_function_else_178:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 28
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_179
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 60
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 61
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_win_function_ifend_179
.L_emit_win_function_else_179:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 29
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_180
    mov eax, 1
    push rax
    mov eax, 41
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 57
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 58
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 62
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_180
.L_emit_win_function_else_180:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 30
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_181
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 41
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 57
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 58
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 63
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_emit_win_function_else_181:
.L_emit_win_function_ifend_180:
.L_emit_win_function_ifend_179:
.L_emit_win_function_ifend_178:
.L_emit_win_function_ifend_177:
.L_emit_win_function_ifend_176:
.L_emit_win_function_ifend_175:
.L_emit_win_function_ifend_174:
.L_emit_win_function_ifend_172:
.L_emit_win_function_ifend_171:
.L_emit_win_function_ifend_170:
.L_emit_win_function_ifend_169:
.L_emit_win_function_ifend_168:
.L_emit_win_function_ifend_161:
.L_emit_win_function_ifend_160:
.L_emit_win_function_else_159:
.L_emit_win_function_ifend_158:
.L_emit_win_function_ifend_157:
.L_emit_win_function_ifend_152:
.L_emit_win_function_else_151:
.L_emit_win_function_ifend_150:
.L_emit_win_function_ifend_149:
.L_emit_win_function_ifend_148:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_emit_win_function_loop_147
.L_emit_win_function_break_147:
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_win_function_else_182
    mov eax, 9301
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_win_function_else_182:
    mov eax, 1
    push rax
    mov eax, 53
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 50
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 46
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 54
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 55
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 56
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_emit_win_function_return
    xor eax, eax
.L_emit_win_function_return:
    mov rsp, rbp
    pop rbp
    ret

global emit_host_function
emit_host_function:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-20], eax
    mov eax, dword [rel local_count]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    pop rcx
    sub rsp, 32
    call round_frame
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 70
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 78
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 79
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 9
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 10
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setg al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_183
    mov eax, 2
    push rax
    mov eax, 11
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-12]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_host_function_else_183:
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_emit_host_function_loop_184:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel parameter_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_break_184
    mov eax, 2
    push rax
    mov eax, 72
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 40
    call local_offset
    add rsp, 40
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 20
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 44
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 32
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_char
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 135
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_emit_host_function_loop_184
.L_emit_host_function_break_184:
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_emit_host_function_loop_185:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel mir_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_break_185
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_op]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_186
    mov eax, 2
    push rax
    mov eax, 17
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_186
.L_emit_host_function_else_186:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_187
    mov eax, 2
    push rax
    mov eax, 71
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    sub rsp, 40
    call local_offset
    add rsp, 40
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 20
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_187
.L_emit_host_function_else_187:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 3
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_188
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 72
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    sub rsp, 40
    call local_offset
    add rsp, 40
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 23
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_188
.L_emit_host_function_else_188:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_189
    mov eax, dword [rbp-8]
    push rax
    mov eax, 8
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_190
    mov eax, 2
    push rax
    mov eax, 24
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_191
    mov eax, 2
    push rax
    mov eax, 25
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_191
.L_emit_host_function_else_191:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 5
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_192
    mov eax, 2
    push rax
    mov eax, 26
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_192
.L_emit_host_function_else_192:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 6
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_193
    mov eax, 2
    push rax
    mov eax, 27
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_193
.L_emit_host_function_else_193:
    mov eax, 2
    push rax
    mov eax, 28
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 29
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-8]
    push rax
    mov eax, 8
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_194
    mov eax, 2
    push rax
    mov eax, 30
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_host_function_else_194:
.L_emit_host_function_ifend_193:
.L_emit_host_function_ifend_192:
.L_emit_host_function_ifend_191:
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_190
.L_emit_host_function_else_190:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 9
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_195
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 31
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_195
.L_emit_host_function_else_195:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 10
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_196
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 32
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 33
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 34
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_196
.L_emit_host_function_else_196:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 11
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_197
    mov eax, dword [rbp-8]
    push rax
    mov eax, 16
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_198
    mov eax, 2
    push rax
    mov eax, 24
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 35
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 36
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call put_condition
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 37
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 34
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_198
.L_emit_host_function_else_198:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 17
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_199
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    mov dword [rbp-20], eax
    mov eax, dword [rbp-20]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_200
    mov eax, 2
    push rax
    mov eax, 153
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 146
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_emit_host_function_else_200:
    mov eax, dword [rbp-20]
    push rax
    mov eax, 3
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_201
    mov eax, 2
    push rax
    mov eax, 153
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 145
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_emit_host_function_else_201:
    mov eax, dword [rbp-20]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_202
    mov eax, 2
    push rax
    mov eax, 153
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 144
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_emit_host_function_else_202:
    mov eax, dword [rbp-20]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_203
    mov eax, 2
    push rax
    mov eax, 153
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 143
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_emit_host_function_else_203:
    mov eax, dword [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cdq
    idiv r10d
    mov eax, edx
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_204
    mov eax, 2
    push rax
    mov eax, 154
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_host_function_else_204:
    mov eax, 2
    push rax
    mov eax, 151
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 42
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_text]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cdq
    idiv r10d
    mov eax, edx
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_205
    mov eax, 2
    push rax
    mov eax, 44
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_host_function_else_205:
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_199
.L_emit_host_function_else_199:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 18
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_206
    mov eax, 2
    push rax
    mov eax, 44
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_206
.L_emit_host_function_else_206:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 19
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_207
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 45
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 46
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_207
.L_emit_host_function_else_207:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 20
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_208
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 32
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 47
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 48
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_208
.L_emit_host_function_else_208:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 21
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_209
    mov eax, 2
    push rax
    mov eax, 45
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 49
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 50
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 48
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_209
.L_emit_host_function_else_209:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 22
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_210
    mov eax, 2
    push rax
    mov eax, 50
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_b]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_211
    mov eax, 2
    push rax
    mov eax, 49
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_211
.L_emit_host_function_else_211:
    mov eax, 2
    push rax
    mov eax, 48
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_host_function_ifend_211:
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_210
.L_emit_host_function_else_210:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 23
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_212
    mov eax, 2
    push rax
    mov eax, 50
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 51
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_212
.L_emit_host_function_else_212:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 24
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_213
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 32
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 47
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 52
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_213
.L_emit_host_function_else_213:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 25
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_214
    mov eax, 2
    push rax
    mov eax, 45
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 51
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 50
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 52
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_214
.L_emit_host_function_else_214:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 26
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_215
    mov eax, 2
    push rax
    mov eax, 45
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 52
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_215
.L_emit_host_function_else_215:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 27
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_216
    mov eax, 2
    push rax
    mov eax, 74
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 58
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_216
.L_emit_host_function_else_216:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 28
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_217
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 75
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 61
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
    jmp .L_emit_host_function_ifend_217
.L_emit_host_function_else_217:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 29
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_218
    mov eax, 2
    push rax
    mov eax, 41
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 73
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 58
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 76
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_218
.L_emit_host_function_else_218:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 30
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_219
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 41
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 73
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rel global_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 58
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 77
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-16], eax
.L_emit_host_function_else_219:
.L_emit_host_function_ifend_218:
.L_emit_host_function_ifend_217:
.L_emit_host_function_ifend_216:
.L_emit_host_function_ifend_215:
.L_emit_host_function_ifend_214:
.L_emit_host_function_ifend_213:
.L_emit_host_function_ifend_212:
.L_emit_host_function_ifend_210:
.L_emit_host_function_ifend_209:
.L_emit_host_function_ifend_208:
.L_emit_host_function_ifend_207:
.L_emit_host_function_ifend_206:
.L_emit_host_function_ifend_199:
.L_emit_host_function_ifend_198:
.L_emit_host_function_else_197:
.L_emit_host_function_ifend_196:
.L_emit_host_function_ifend_195:
.L_emit_host_function_ifend_190:
.L_emit_host_function_else_189:
.L_emit_host_function_ifend_188:
.L_emit_host_function_ifend_187:
.L_emit_host_function_ifend_186:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_emit_host_function_loop_185
.L_emit_host_function_break_185:
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_host_function_else_220
    mov eax, 9302
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_host_function_else_220:
    mov eax, 2
    push rax
    mov eax, 53
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 50
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 46
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 54
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 55
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 56
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 80
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 81
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_emit_host_function_return
    xor eax, eax
.L_emit_host_function_return:
    mov rsp, rbp
    pop rbp
    ret

global wat_line_fragment
wat_line_fragment:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov eax, 3
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_indent
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    pop rax
    jmp .L_wat_line_fragment_return
    xor eax, eax
.L_wat_line_fragment_return:
    mov rsp, rbp
    pop rbp
    ret

global wat_line_number
wat_line_number:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov dword [rbp-12], r8d
    mov eax, 3
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_indent
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rbp-12]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_integer
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    pop rax
    jmp .L_wat_line_number_return
    xor eax, eax
.L_wat_line_number_return:
    mov rsp, rbp
    pop rbp
    ret

global wat_line_name
wat_line_name:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov dword [rbp-8], edx
    mov dword [rbp-12], r8d
    mov eax, 3
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_indent
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rbp-12]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    pop rax
    jmp .L_wat_line_name_return
    xor eax, eax
.L_wat_line_name_return:
    mov rsp, rbp
    pop rbp
    ret

global emit_wat_function
emit_wat_function:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, 2
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 3
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_indent
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 88
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rel function_name]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel function_name]
    push rax
    pop rcx
    sub rsp, 32
    call is_main_name
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_221
    mov eax, 3
    push rax
    mov eax, 89
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_wat_function_else_221:
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_emit_wat_function_loop_222:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel parameter_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_break_222
    mov eax, 3
    push rax
    mov eax, 90
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel local_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 91
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_emit_wat_function_loop_222
.L_emit_wat_function_break_222:
    mov eax, 3
    push rax
    mov eax, 92
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel parameter_count]
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_emit_wat_function_loop_223:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel local_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_break_223
    mov eax, 3
    push rax
    mov eax, dword [rbp-12]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_indent
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 93
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel local_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_name
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 91
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_emit_wat_function_loop_223
.L_emit_wat_function_break_223:
    mov eax, dword [rbp-12]
    push rax
    mov eax, 94
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 95
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
.L_emit_wat_function_loop_224:
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel mir_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_break_224
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_op]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_225
    mov eax, dword [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_225
.L_emit_wat_function_else_225:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_226
    mov eax, dword [rbp-12]
    push rax
    mov eax, 97
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rel local_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_name
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_226
.L_emit_wat_function_else_226:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 3
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_227
    mov eax, dword [rbp-12]
    push rax
    mov eax, 98
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rel local_name]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_name
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_227
.L_emit_wat_function_else_227:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_228
    mov eax, dword [rbp-12]
    push rax
    mov eax, 99
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_228
.L_emit_wat_function_else_228:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 5
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_229
    mov eax, dword [rbp-12]
    push rax
    mov eax, 100
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_229
.L_emit_wat_function_else_229:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 6
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_230
    mov eax, dword [rbp-12]
    push rax
    mov eax, 101
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_230
.L_emit_wat_function_else_230:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 7
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_231
    mov eax, dword [rbp-12]
    push rax
    mov eax, 102
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_231
.L_emit_wat_function_else_231:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 8
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_232
    mov eax, dword [rbp-12]
    push rax
    mov eax, 103
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_232
.L_emit_wat_function_else_232:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 9
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_233
    mov eax, dword [rbp-12]
    push rax
    mov eax, 104
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 101
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_233
.L_emit_wat_function_else_233:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 10
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_234
    mov eax, dword [rbp-12]
    push rax
    mov eax, 105
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_234
.L_emit_wat_function_else_234:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 11
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_235
    mov eax, dword [rbp-12]
    push rax
    mov eax, 106
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_235
.L_emit_wat_function_else_235:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 12
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_236
    mov eax, dword [rbp-12]
    push rax
    mov eax, 107
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_236
.L_emit_wat_function_else_236:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 13
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_237
    mov eax, dword [rbp-12]
    push rax
    mov eax, 108
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_237
.L_emit_wat_function_else_237:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 14
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_238
    mov eax, dword [rbp-12]
    push rax
    mov eax, 109
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_238
.L_emit_wat_function_else_238:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 15
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_239
    mov eax, dword [rbp-12]
    push rax
    mov eax, 110
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_239
.L_emit_wat_function_else_239:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 16
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_240
    mov eax, dword [rbp-12]
    push rax
    mov eax, 111
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_240
.L_emit_wat_function_else_240:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 17
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_241
    mov eax, dword [rbp-12]
    push rax
    mov eax, 112
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_text]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_name
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_241
.L_emit_wat_function_else_241:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 18
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_242
    mov eax, dword [rbp-12]
    push rax
    mov eax, 113
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_242
.L_emit_wat_function_else_242:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 19
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_243
    mov eax, dword [rbp-12]
    push rax
    mov eax, 114
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_243
.L_emit_wat_function_else_243:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 20
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_244
    mov eax, dword [rbp-12]
    push rax
    mov eax, 115
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    jmp .L_emit_wat_function_ifend_244
.L_emit_wat_function_else_244:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 21
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_245
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 116
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    jmp .L_emit_wat_function_ifend_245
.L_emit_wat_function_else_245:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 22
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_246
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 117
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_246
.L_emit_wat_function_else_246:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 23
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_247
    mov eax, dword [rbp-12]
    push rax
    mov eax, 118
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 119
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    jmp .L_emit_wat_function_ifend_247
.L_emit_wat_function_else_247:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 24
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_248
    mov eax, dword [rbp-12]
    push rax
    mov eax, 105
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 120
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_248
.L_emit_wat_function_else_248:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 25
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_249
    mov eax, dword [rbp-12]
    push rax
    mov eax, 121
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 117
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 117
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_249
.L_emit_wat_function_else_249:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 26
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_250
    mov eax, dword [rbp-12]
    push rax
    mov eax, 122
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_250
.L_emit_wat_function_else_250:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 27
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_251
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, dword [rbp-16]
    push rax
    pop rcx
    lea r10, [rel global_offset]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 123
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_251
.L_emit_wat_function_else_251:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 28
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_252
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 125
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, dword [rbp-16]
    push rax
    pop rcx
    lea r10, [rel global_offset]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 128
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 124
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_252
.L_emit_wat_function_else_252:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 29
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_253
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 130
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 101
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, dword [rbp-16]
    push rax
    pop rcx
    lea r10, [rel global_offset]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 99
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 123
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_253
.L_emit_wat_function_else_253:
    mov eax, dword [rbp-8]
    push rax
    mov eax, 30
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_wat_function_else_254
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    lea r10, [rel mir_a]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 125
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 126
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 127
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 130
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 101
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, dword [rbp-16]
    push rax
    pop rcx
    lea r10, [rel global_offset]
    mov eax, dword [r10+rcx*4]
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 99
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 128
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 124
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
.L_emit_wat_function_else_254:
.L_emit_wat_function_ifend_253:
.L_emit_wat_function_ifend_252:
.L_emit_wat_function_ifend_251:
.L_emit_wat_function_ifend_250:
.L_emit_wat_function_ifend_249:
.L_emit_wat_function_ifend_248:
.L_emit_wat_function_ifend_247:
.L_emit_wat_function_ifend_246:
.L_emit_wat_function_ifend_245:
.L_emit_wat_function_ifend_244:
.L_emit_wat_function_ifend_243:
.L_emit_wat_function_ifend_242:
.L_emit_wat_function_ifend_241:
.L_emit_wat_function_ifend_240:
.L_emit_wat_function_ifend_239:
.L_emit_wat_function_ifend_238:
.L_emit_wat_function_ifend_237:
.L_emit_wat_function_ifend_236:
.L_emit_wat_function_ifend_235:
.L_emit_wat_function_ifend_234:
.L_emit_wat_function_ifend_233:
.L_emit_wat_function_ifend_232:
.L_emit_wat_function_ifend_231:
.L_emit_wat_function_ifend_230:
.L_emit_wat_function_ifend_229:
.L_emit_wat_function_ifend_228:
.L_emit_wat_function_ifend_227:
.L_emit_wat_function_ifend_226:
.L_emit_wat_function_ifend_225:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-4], eax
    jmp .L_emit_wat_function_loop_224
.L_emit_wat_function_break_224:
    mov eax, dword [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, 0
    push rax
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_number
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 129
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call wat_line_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_emit_wat_function_return
    xor eax, eax
.L_emit_wat_function_return:
    mov rsp, rbp
    pop rbp
    ret

global emit_current_function
emit_current_function:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    call begin_outputs
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call emit_win_function
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call emit_host_function
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call emit_wat_function
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel function_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel function_count], eax
    mov eax, dword [rel function_name]
    push rax
    pop rcx
    sub rsp, 32
    call is_main_name
    add rsp, 32
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_emit_current_function_else_255
    mov eax, 1
    push rax
    pop rax
    mov dword [rel found_main], eax
.L_emit_current_function_else_255:
    mov eax, 0
    push rax
    pop rax
    jmp .L_emit_current_function_return
    xor eax, eax
.L_emit_current_function_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_primary
parse_primary:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 257
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_256
    mov eax, 1
    push rax
    mov eax, dword [rel tok_value]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_256:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 256
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_257
    mov eax, dword [rel tok_name]
    push rax
    pop rax
    mov dword [rbp-4], eax
    sub rsp, 32
    call peek_token
    add rsp, 32
    push rax
    mov eax, 40
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_258
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 40
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 41
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_259
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rax
    mov dword [rbp-12], eax
.L_parse_primary_loop_260:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 44
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_break_260
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setg al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_261
    mov eax, 9401
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_261:
    jmp .L_parse_primary_loop_260
.L_parse_primary_break_260:
.L_parse_primary_else_259:
    mov eax, 41
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 17
    push rax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 0
    push rax
    mov eax, dword [rbp-4]
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_258:
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 91
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_262
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call find_global
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_263
    mov eax, 9402
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_263:
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 93
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 29
    push rax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_262:
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call find_local
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_264
    mov eax, 2
    push rax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_264:
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call find_global
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_265
    mov eax, 9403
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_265:
    mov eax, dword [rbp-16]
    push rax
    pop rcx
    lea r10, [rel global_size]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_266
    mov eax, 9404
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_266:
    mov eax, 27
    push rax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_257:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 40
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_primary_else_267
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 41
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_267:
    mov eax, 9405
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_primary_return
    xor eax, eax
.L_parse_primary_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_unary
parse_unary:
    push rbp
    mov rbp, rsp
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 45
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_unary_else_268
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_unary
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 9
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_unary_return
.L_parse_unary_else_268:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 33
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_unary_else_269
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_unary
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 10
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_unary_return
.L_parse_unary_else_269:
    sub rsp, 32
    call parse_primary
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_unary_return
    xor eax, eax
.L_parse_unary_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_multiplicative
parse_multiplicative:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    sub rsp, 32
    call parse_unary
    add rsp, 32
    push rax
    add rsp, 8
.L_parse_multiplicative_loop_270:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_parse_multiplicative_break_270
    mov eax, dword [rel tok_kind]
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rbp-4]
    push rax
    mov eax, 42
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_multiplicative_else_271
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_unary
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 6
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_multiplicative_ifend_271
.L_parse_multiplicative_else_271:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 47
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_multiplicative_else_272
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_unary
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 7
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_multiplicative_ifend_272
.L_parse_multiplicative_else_272:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 37
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_multiplicative_else_273
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_unary
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 8
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_multiplicative_ifend_273
.L_parse_multiplicative_else_273:
    jmp .L_parse_multiplicative_break_270
.L_parse_multiplicative_ifend_273:
.L_parse_multiplicative_ifend_272:
.L_parse_multiplicative_ifend_271:
    jmp .L_parse_multiplicative_loop_270
.L_parse_multiplicative_break_270:
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_multiplicative_return
    xor eax, eax
.L_parse_multiplicative_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_additive
parse_additive:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    sub rsp, 32
    call parse_multiplicative
    add rsp, 32
    push rax
    add rsp, 8
.L_parse_additive_loop_274:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_parse_additive_break_274
    mov eax, dword [rel tok_kind]
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rbp-4]
    push rax
    mov eax, 43
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_additive_else_275
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_multiplicative
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 4
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_additive_ifend_275
.L_parse_additive_else_275:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 45
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_additive_else_276
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_multiplicative
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 5
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_additive_ifend_276
.L_parse_additive_else_276:
    jmp .L_parse_additive_break_274
.L_parse_additive_ifend_276:
.L_parse_additive_ifend_275:
    jmp .L_parse_additive_loop_274
.L_parse_additive_break_274:
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_additive_return
    xor eax, eax
.L_parse_additive_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_relational
parse_relational:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    sub rsp, 32
    call parse_additive
    add rsp, 32
    push rax
    add rsp, 8
.L_parse_relational_loop_277:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_parse_relational_break_277
    mov eax, dword [rel tok_kind]
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rbp-4]
    push rax
    mov eax, 60
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_relational_else_278
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_additive
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 13
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_relational_ifend_278
.L_parse_relational_else_278:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 62
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_relational_else_279
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_additive
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 15
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_relational_ifend_279
.L_parse_relational_else_279:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 266
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_relational_else_280
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_additive
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 14
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_relational_ifend_280
.L_parse_relational_else_280:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 267
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_relational_else_281
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_additive
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 16
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_relational_ifend_281
.L_parse_relational_else_281:
    jmp .L_parse_relational_break_277
.L_parse_relational_ifend_281:
.L_parse_relational_ifend_280:
.L_parse_relational_ifend_279:
.L_parse_relational_ifend_278:
    jmp .L_parse_relational_loop_277
.L_parse_relational_break_277:
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_relational_return
    xor eax, eax
.L_parse_relational_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_equality
parse_equality:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    sub rsp, 32
    call parse_relational
    add rsp, 32
    push rax
    add rsp, 8
.L_parse_equality_loop_282:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_parse_equality_break_282
    mov eax, dword [rel tok_kind]
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rbp-4]
    push rax
    mov eax, 264
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_equality_else_283
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_relational
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 11
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_equality_ifend_283
.L_parse_equality_else_283:
    mov eax, dword [rbp-4]
    push rax
    mov eax, 265
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_equality_else_284
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_relational
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 12
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_equality_ifend_284
.L_parse_equality_else_284:
    jmp .L_parse_equality_break_282
.L_parse_equality_ifend_284:
.L_parse_equality_ifend_283:
    jmp .L_parse_equality_loop_282
.L_parse_equality_break_282:
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_equality_return
    xor eax, eax
.L_parse_equality_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_expression
parse_expression:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    call parse_equality
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_expression_return
    xor eax, eax
.L_parse_expression_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_block
parse_block:
    push rbp
    mov rbp, rsp
    mov eax, 123
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
.L_parse_block_loop_285:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 125
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_block_break_285
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_block_else_286
    mov eax, 9501
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_block_return
.L_parse_block_else_286:
    sub rsp, 32
    call parse_statement
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel failed]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_block_else_287
    mov eax, 1
    push rax
    pop rax
    neg eax
    push rax
    pop rax
    jmp .L_parse_block_return
.L_parse_block_else_287:
    jmp .L_parse_block_loop_285
.L_parse_block_break_285:
    mov eax, 125
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_block_return
    xor eax, eax
.L_parse_block_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_statement
parse_statement:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-20], eax
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 259
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_288
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 59
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 19
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_288:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 258
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_289
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 256
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_290
    mov eax, 9502
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_290:
    mov eax, dword [rel tok_name]
    push rax
    pop rax
    mov dword [rbp-4], eax
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call add_local
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 61
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_291
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_statement_ifend_291
.L_parse_statement_else_291:
    mov eax, 1
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
.L_parse_statement_ifend_291:
    mov eax, 59
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_289:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 260
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_292
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 40
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 41
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call new_control
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, 20
    push rax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-20], eax
    sub rsp, 32
    call parse_statement
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 261
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_293
    mov eax, dword [rbp-20]
    push rax
    mov eax, 1
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call patch_mir_b
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 21
    push rax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_statement
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 22
    push rax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 1
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_statement_ifend_293
.L_parse_statement_else_293:
    mov eax, 22
    push rax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
.L_parse_statement_ifend_293:
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_292:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 262
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_294
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call new_control
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-16], eax
    mov eax, 23
    push rax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 40
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 41
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 24
    push rax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel loop_depth]
    push rax
    mov eax, 64
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_295
    mov eax, 9503
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_295:
    mov eax, dword [rel loop_depth]
    push rax
    mov eax, dword [rbp-16]
    push rax
    pop rax
    pop rcx
    lea r10, [rel loop_stack]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rel loop_depth]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel loop_depth], eax
    sub rsp, 32
    call parse_statement
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel loop_depth]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov dword [rel loop_depth], eax
    mov eax, 25
    push rax
    mov eax, dword [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_294:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 263
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_296
    mov eax, dword [rel loop_depth]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_297
    mov eax, 9504
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_297:
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 59
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 26
    push rax
    mov eax, dword [rel loop_depth]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rcx
    lea r10, [rel loop_stack]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_296:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 123
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_298
    sub rsp, 32
    call parse_block
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_298:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 256
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_299
    mov eax, dword [rel tok_name]
    push rax
    pop rax
    mov dword [rbp-4], eax
    sub rsp, 32
    call peek_token
    add rsp, 32
    push rax
    mov eax, 61
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_300
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 61
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 59
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call find_local
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_301
    mov eax, 3
    push rax
    mov eax, dword [rbp-8]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_301:
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call find_global
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_302
    mov eax, 9505
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_302:
    mov eax, dword [rbp-12]
    push rax
    pop rcx
    lea r10, [rel global_size]
    mov eax, dword [r10+rcx*4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_303
    mov eax, 9506
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_303:
    mov eax, 28
    push rax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_300:
    sub rsp, 32
    call peek_token
    add rsp, 32
    push rax
    mov eax, 91
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_304
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 91
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call find_global
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-12], eax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_statement_else_305
    mov eax, 9507
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_305:
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 93
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 61
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 59
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 30
    push rax
    mov eax, dword [rbp-12]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_304:
.L_parse_statement_else_299:
    sub rsp, 32
    call parse_expression
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 59
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 18
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop r9
    pop r8
    pop rdx
    pop rcx
    sub rsp, 32
    call emit_mir
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
    xor eax, eax
.L_parse_statement_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_parameter_list
parse_parameter_list:
    push rbp
    mov rbp, rsp
    mov eax, 0
    push rax
    pop rax
    mov dword [rel temporary_param_count], eax
    mov eax, 40
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 41
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_parameter_list_else_306
.L_parse_parameter_list_loop_307:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_parse_parameter_list_break_307
    mov eax, 258
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 256
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_parameter_list_else_308
    mov eax, 9601
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_parameter_list_return
.L_parse_parameter_list_else_308:
    mov eax, dword [rel temporary_param_count]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setge al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_parameter_list_else_309
    mov eax, 9602
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_parameter_list_return
.L_parse_parameter_list_else_309:
    mov eax, dword [rel temporary_param_count]
    push rax
    mov eax, dword [rel tok_name]
    push rax
    pop rax
    pop rcx
    lea r10, [rel temporary_param]
    mov dword [r10+rcx*4], eax
    mov eax, dword [rel temporary_param_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rel temporary_param_count], eax
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 44
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_parameter_list_else_310
    jmp .L_parse_parameter_list_break_307
.L_parse_parameter_list_else_310:
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_parse_parameter_list_loop_307
.L_parse_parameter_list_break_307:
.L_parse_parameter_list_else_306:
    mov eax, 41
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_parameter_list_return
    xor eax, eax
.L_parse_parameter_list_return:
    mov rsp, rbp
    pop rbp
    ret

global begin_function
begin_function:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov dword [rbp-4], ecx
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rbp-4]
    push rax
    pop rax
    mov dword [rel function_name], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel mir_count], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel local_count], eax
    mov eax, dword [rel temporary_param_count]
    push rax
    pop rax
    mov dword [rel parameter_count], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel loop_depth], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
.L_begin_function_loop_311:
    mov eax, dword [rbp-8]
    push rax
    mov eax, dword [rel temporary_param_count]
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setl al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_begin_function_break_311
    mov eax, dword [rbp-8]
    push rax
    pop rcx
    lea r10, [rel temporary_param]
    mov eax, dword [r10+rcx*4]
    push rax
    pop rcx
    sub rsp, 32
    call add_local
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov dword [rbp-8], eax
    jmp .L_begin_function_loop_311
.L_begin_function_break_311:
    mov eax, 0
    push rax
    pop rax
    jmp .L_begin_function_return
    xor eax, eax
.L_begin_function_return:
    mov rsp, rbp
    pop rbp
    ret

global parse_top_level
parse_top_level:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, 258
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 256
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_top_level_else_312
    mov eax, 9701
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_top_level_return
.L_parse_top_level_else_312:
    mov eax, dword [rel tok_name]
    push rax
    pop rax
    mov dword [rbp-4], eax
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 40
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_top_level_else_313
    sub rsp, 32
    call parse_parameter_list
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 59
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_top_level_else_314
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rel temporary_param_count]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call add_extern
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_top_level_return
.L_parse_top_level_else_314:
    mov eax, dword [rbp-4]
    push rax
    pop rcx
    sub rsp, 32
    call begin_function
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call parse_block
    add rsp, 32
    push rax
    add rsp, 8
    sub rsp, 32
    call emit_current_function
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_top_level_return
.L_parse_top_level_else_313:
    mov eax, 1
    push rax
    pop rax
    mov dword [rbp-8], eax
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 91
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_top_level_else_315
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 257
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_parse_top_level_else_316
    mov eax, 9702
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    pop rax
    jmp .L_parse_top_level_return
.L_parse_top_level_else_316:
    mov eax, dword [rel tok_value]
    push rax
    pop rax
    mov dword [rbp-8], eax
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 93
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
.L_parse_top_level_else_315:
    mov eax, 59
    push rax
    pop rcx
    sub rsp, 32
    call expect
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rbp-4]
    push rax
    mov eax, dword [rbp-8]
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call add_global
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_top_level_return
    xor eax, eax
.L_parse_top_level_return:
    mov rsp, rbp
    pop rbp
    ret

global finish_outputs
finish_outputs:
    push rbp
    mov rbp, rsp
    mov eax, dword [rel found_main]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_finish_outputs_else_317
    mov eax, 9801
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    add rsp, 8
.L_finish_outputs_else_317:
    mov eax, dword [rel outputs_started]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    sete al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_finish_outputs_else_318
    sub rsp, 32
    call begin_outputs
    add rsp, 32
    push rax
    add rsp, 8
.L_finish_outputs_else_318:
    mov eax, 3
    push rax
    mov eax, 129
    push rax
    pop rdx
    pop rcx
    sub rsp, 32
    call output_fragment
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rcx
    sub rsp, 32
    call output_newline
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel failed]
    push rax
    pop rcx
    sub rsp, 32
    call uxp_finish
    add rsp, 32
    push rax
    pop rax
    jmp .L_finish_outputs_return
    xor eax, eax
.L_finish_outputs_return:
    mov rsp, rbp
    pop rbp
    ret

global initialize_compiler
initialize_compiler:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    call uxp_source_len
    add rsp, 32
    push rax
    pop rax
    mov dword [rel source_length], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel source_pos], eax
    mov eax, 1
    push rax
    pop rax
    mov dword [rel source_line], eax
    mov eax, 1
    push rax
    pop rax
    mov dword [rel source_col], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel tok_kind], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel tok_value], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel tok_name], eax
    mov eax, 1
    push rax
    pop rax
    mov dword [rel tok_line], eax
    mov eax, 1
    push rax
    pop rax
    mov dword [rel tok_col], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel peek_ready], eax
    mov eax, 1
    push rax
    pop rax
    mov dword [rel name_count], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel name_data_count], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel mir_count], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel local_count], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel parameter_count], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel global_count], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel global_bytes], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel extern_count], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel loop_depth], eax
    mov eax, 1
    push rax
    pop rax
    mov dword [rel next_control_id], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel function_count], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel found_main], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel failed], eax
    mov eax, 0
    push rax
    pop rax
    mov dword [rel outputs_started], eax
    sub rsp, 32
    call advance_token
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_initialize_compiler_return
    xor eax, eax
.L_initialize_compiler_return:
    mov rsp, rbp
    pop rbp
    ret

global main
main:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov dword [rbp-4], eax
    sub rsp, 32
    call uxp_init
    add rsp, 32
    push rax
    pop rax
    mov dword [rbp-4], eax
    mov eax, dword [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_main_else_319
    mov eax, dword [rbp-4]
    push rax
    pop rax
    jmp .L_main_return
.L_main_else_319:
    sub rsp, 32
    call initialize_compiler
    add rsp, 32
    push rax
    add rsp, 8
.L_main_loop_320:
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_main_break_320
    mov eax, dword [rel tok_kind]
    push rax
    mov eax, 258
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_main_else_321
    mov eax, 9901
    push rax
    pop rcx
    sub rsp, 32
    call fail
    add rsp, 32
    push rax
    add rsp, 8
    jmp .L_main_break_320
.L_main_else_321:
    sub rsp, 32
    call parse_top_level
    add rsp, 32
    push rax
    add rsp, 8
    mov eax, dword [rel failed]
    push rax
    mov eax, 0
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setne al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_main_else_322
    jmp .L_main_break_320
.L_main_else_322:
    jmp .L_main_loop_320
.L_main_break_320:
    sub rsp, 32
    call finish_outputs
    add rsp, 32
    push rax
    pop rax
    jmp .L_main_return
    xor eax, eax
.L_main_return:
    mov rsp, rbp
    pop rbp
    ret
