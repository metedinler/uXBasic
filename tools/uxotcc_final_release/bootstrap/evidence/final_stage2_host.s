.intel_syntax noprefix
.extern uxp_init
.extern uxp_source_len
.extern uxp_source_byte
.extern uxp_putc
.extern uxp_puti
.extern uxp_putfrag
.extern uxp_finish
.extern uxp_report
.extern parse_expression
.extern parse_statement
.bss
.align 4
source_length: .zero 4
source_pos: .zero 4
source_line: .zero 4
source_col: .zero 4
tok_kind: .zero 4
tok_value: .zero 4
tok_name: .zero 4
tok_line: .zero 4
tok_col: .zero 4
peek_ready: .zero 4
peek_kind_value: .zero 4
peek_value_value: .zero 4
peek_name_value: .zero 4
peek_line_value: .zero 4
peek_col_value: .zero 4
raw_kind: .zero 4
raw_value: .zero 4
raw_name: .zero 4
raw_line: .zero 4
raw_col: .zero 4
name_data: .zero 262144
name_start: .zero 4096
name_length: .zero 4096
name_count: .zero 4
name_data_count: .zero 4
mir_op: .zero 65536
mir_a: .zero 65536
mir_b: .zero 65536
mir_text: .zero 65536
mir_count: .zero 4
local_name: .zero 1024
local_count: .zero 4
parameter_count: .zero 4
function_name: .zero 4
global_name: .zero 1024
global_size: .zero 1024
global_offset: .zero 1024
global_count: .zero 4
global_bytes: .zero 4
extern_name: .zero 256
extern_arity: .zero 256
extern_count: .zero 4
temporary_param: .zero 16
temporary_param_count: .zero 4
loop_stack: .zero 256
loop_depth: .zero 4
next_control_id: .zero 4
function_count: .zero 4
found_main: .zero 4
failed: .zero 4
outputs_started: .zero 4
.text

.globl fail
.type fail, @function
fail:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, DWORD PTR [rip + failed]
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
    mov DWORD PTR [rip + failed], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + tok_line]
    push rax
    mov eax, DWORD PTR [rip + tok_col]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call uxp_report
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
.size fail, .-fail

.globl char_at
.type char_at, @function
char_at:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + source_length]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call uxp_source_byte
    push rax
    pop rax
    jmp .L_char_at_return
    xor eax, eax
.L_char_at_return:
    mov rsp, rbp
    pop rbp
    ret
.size char_at, .-char_at

.globl current_char
.type current_char, @function
current_char:
    push rbp
    mov rbp, rsp
    mov eax, DWORD PTR [rip + source_pos]
    push rax
    pop rdi
    xor eax, eax
    call char_at
    push rax
    pop rax
    jmp .L_current_char_return
    xor eax, eax
.L_current_char_return:
    mov rsp, rbp
    pop rbp
    ret
.size current_char, .-current_char

.globl next_char
.type next_char, @function
next_char:
    push rbp
    mov rbp, rsp
    mov eax, DWORD PTR [rip + source_pos]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rdi
    xor eax, eax
    call char_at
    push rax
    pop rax
    jmp .L_next_char_return
    xor eax, eax
.L_next_char_return:
    mov rsp, rbp
    pop rbp
    ret
.size next_char, .-next_char

.globl advance_char
.type advance_char, @function
advance_char:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    xor eax, eax
    call current_char
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rip + source_pos]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + source_pos], eax
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rip + source_line]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + source_line], eax
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rip + source_col], eax
    jmp .L_advance_char_ifend_5
.L_advance_char_else_5:
    mov eax, DWORD PTR [rip + source_col]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + source_col], eax
.L_advance_char_ifend_5:
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_advance_char_return
    xor eax, eax
.L_advance_char_return:
    mov rsp, rbp
    pop rbp
    ret
.size advance_char, .-advance_char

.globl is_digit
.type is_digit, @function
is_digit:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-4]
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
.size is_digit, .-is_digit

.globl is_alpha
.type is_alpha, @function
is_alpha:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-4]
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
.size is_alpha, .-is_alpha

.globl name_char
.type name_char, @function
name_char:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + name_start]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rcx
    lea r10, [rip + name_data]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    jmp .L_name_char_return
    xor eax, eax
.L_name_char_return:
    mov rsp, rbp
    pop rbp
    ret
.size name_char, .-name_char

.globl same_source_name
.type same_source_name, @function
same_source_name:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov DWORD PTR [rbp-12], edx
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + name_length]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    mov eax, DWORD PTR [rbp-12]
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
    mov DWORD PTR [rbp-16], eax
.L_same_source_name_loop_14:
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, DWORD PTR [rbp-12]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rdi
    sub rsp, 8
    xor eax, eax
    call char_at
    add rsp, 8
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
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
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
.size same_source_name, .-same_source_name

.globl intern_range
.type intern_range, @function
intern_range:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rbp-8]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_intern_range_return
.L_intern_range_else_16:
    mov eax, DWORD PTR [rbp-8]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_intern_range_return
.L_intern_range_else_17:
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
.L_intern_range_loop_18:
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, DWORD PTR [rip + name_count]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call same_source_name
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rax
    jmp .L_intern_range_return
.L_intern_range_else_19:
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    jmp .L_intern_range_loop_18
.L_intern_range_break_18:
    mov eax, DWORD PTR [rip + name_count]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_intern_range_return
.L_intern_range_else_20:
    mov eax, DWORD PTR [rip + name_data_count]
    push rax
    mov eax, DWORD PTR [rbp-8]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_intern_range_return
.L_intern_range_else_21:
    mov eax, DWORD PTR [rip + name_count]
    push rax
    mov eax, DWORD PTR [rip + name_data_count]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + name_start]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rip + name_count]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + name_length]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
.L_intern_range_loop_22:
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rip + name_data_count]
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rdi
    sub rsp, 8
    xor eax, eax
    call char_at
    add rsp, 8
    push rax
    pop rax
    pop rcx
    lea r10, [rip + name_data]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rip + name_data_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + name_data_count], eax
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_intern_range_loop_22
.L_intern_range_break_22:
    mov eax, DWORD PTR [rip + name_count]
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rip + name_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + name_count], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rax
    jmp .L_intern_range_return
    xor eax, eax
.L_intern_range_return:
    mov rsp, rbp
    pop rbp
    ret
.size intern_range, .-intern_range

.globl keyword_kind
.type keyword_kind, @function
keyword_kind:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + name_length]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 3
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 4
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 5
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 3
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 3
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 4
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 3
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 4
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
.size keyword_kind, .-keyword_kind

.globl skip_space_comments
.type skip_space_comments, @function
skip_space_comments:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
.L_skip_space_comments_loop_53:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_skip_space_comments_break_53
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
.L_skip_space_comments_loop_54:
    mov eax, DWORD PTR [rbp-8]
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
    mov DWORD PTR [rbp-8], eax
    xor eax, eax
    call current_char
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    jmp .L_skip_space_comments_ifend_55
.L_skip_space_comments_else_55:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    jmp .L_skip_space_comments_ifend_56
.L_skip_space_comments_else_56:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    jmp .L_skip_space_comments_ifend_57
.L_skip_space_comments_else_57:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
.L_skip_space_comments_else_58:
.L_skip_space_comments_ifend_57:
.L_skip_space_comments_ifend_56:
.L_skip_space_comments_ifend_55:
    jmp .L_skip_space_comments_loop_54
.L_skip_space_comments_break_54:
    xor eax, eax
    call current_char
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
    xor eax, eax
    call next_char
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
    xor eax, eax
    call current_char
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
    xor eax, eax
    call current_char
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    jmp .L_skip_space_comments_loop_61
.L_skip_space_comments_break_61:
    jmp .L_skip_space_comments_ifend_60
.L_skip_space_comments_else_60:
    xor eax, eax
    call next_char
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
.L_skip_space_comments_loop_64:
    xor eax, eax
    call current_char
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
    xor eax, eax
    call current_char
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
    xor eax, eax
    call next_char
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    jmp .L_skip_space_comments_loop_64
.L_skip_space_comments_break_64:
    xor eax, eax
    call current_char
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_skip_space_comments_return
.L_skip_space_comments_else_67:
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    xor eax, eax
    call advance_char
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
.size skip_space_comments, .-skip_space_comments

.globl lex_raw
.type lex_raw, @function
lex_raw:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rip + source_line]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_line], eax
    mov eax, DWORD PTR [rip + source_col]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_col], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + raw_value], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + raw_name], eax
    xor eax, eax
    call skip_space_comments
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + source_line]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_line], eax
    mov eax, DWORD PTR [rip + source_col]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_col], eax
    xor eax, eax
    call current_char
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rbp-4]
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
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, 0
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_68:
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call is_alpha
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
    mov eax, DWORD PTR [rip + source_pos]
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
.L_lex_raw_loop_70:
    xor eax, eax
    call current_char
    push rax
    pop rdi
    xor eax, eax
    call is_alpha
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    jmp .L_lex_raw_loop_70
.L_lex_raw_break_70:
.L_lex_raw_loop_71:
    xor eax, eax
    call current_char
    push rax
    pop rdi
    xor eax, eax
    call is_digit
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
.L_lex_raw_loop_72:
    xor eax, eax
    call current_char
    push rax
    pop rdi
    xor eax, eax
    call is_alpha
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    jmp .L_lex_raw_loop_72
.L_lex_raw_break_72:
    jmp .L_lex_raw_loop_71
.L_lex_raw_break_71:
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, DWORD PTR [rip + source_pos]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call intern_range
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_name], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rdi
    xor eax, eax
    call keyword_kind
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rip + raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_69:
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call is_digit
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
    mov DWORD PTR [rip + raw_value], eax
.L_lex_raw_loop_74:
    xor eax, eax
    call current_char
    push rax
    pop rdi
    xor eax, eax
    call is_digit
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
    mov eax, DWORD PTR [rip + raw_value]
    push rax
    mov eax, 10
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    sub rsp, 8
    xor eax, eax
    call current_char
    add rsp, 8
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
    mov DWORD PTR [rip + raw_value], eax
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    jmp .L_lex_raw_loop_74
.L_lex_raw_break_74:
    mov eax, 257
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rip + raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_73:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call next_char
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, 264
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rip + raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_76:
.L_lex_raw_else_75:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call next_char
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, 265
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rip + raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_78:
.L_lex_raw_else_77:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call next_char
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, 266
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rip + raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_80:
.L_lex_raw_else_79:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call next_char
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, 267
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rip + raw_kind]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_82:
.L_lex_raw_else_81:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_83:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_84:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_85:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_86:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_87:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_88:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_89:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_90:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_91:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_92:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_93:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_94:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_95:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_96:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_97:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_98:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + raw_kind], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_lex_raw_return
.L_lex_raw_else_99:
    xor eax, eax
    call advance_char
    push rax
    add rsp, 8
    mov eax, 9006
    push rax
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_lex_raw_return
    xor eax, eax
.L_lex_raw_return:
    mov rsp, rbp
    pop rbp
    ret
.size lex_raw, .-lex_raw

.globl copy_raw_current
.type copy_raw_current, @function
copy_raw_current:
    push rbp
    mov rbp, rsp
    mov eax, DWORD PTR [rip + raw_kind]
    push rax
    pop rax
    mov DWORD PTR [rip + tok_kind], eax
    mov eax, DWORD PTR [rip + raw_value]
    push rax
    pop rax
    mov DWORD PTR [rip + tok_value], eax
    mov eax, DWORD PTR [rip + raw_name]
    push rax
    pop rax
    mov DWORD PTR [rip + tok_name], eax
    mov eax, DWORD PTR [rip + raw_line]
    push rax
    pop rax
    mov DWORD PTR [rip + tok_line], eax
    mov eax, DWORD PTR [rip + raw_col]
    push rax
    pop rax
    mov DWORD PTR [rip + tok_col], eax
    mov eax, DWORD PTR [rip + tok_kind]
    push rax
    pop rax
    jmp .L_copy_raw_current_return
    xor eax, eax
.L_copy_raw_current_return:
    mov rsp, rbp
    pop rbp
    ret
.size copy_raw_current, .-copy_raw_current

.globl advance_token
.type advance_token, @function
advance_token:
    push rbp
    mov rbp, rsp
    mov eax, DWORD PTR [rip + peek_ready]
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
    mov eax, DWORD PTR [rip + peek_kind_value]
    push rax
    pop rax
    mov DWORD PTR [rip + tok_kind], eax
    mov eax, DWORD PTR [rip + peek_value_value]
    push rax
    pop rax
    mov DWORD PTR [rip + tok_value], eax
    mov eax, DWORD PTR [rip + peek_name_value]
    push rax
    pop rax
    mov DWORD PTR [rip + tok_name], eax
    mov eax, DWORD PTR [rip + peek_line_value]
    push rax
    pop rax
    mov DWORD PTR [rip + tok_line], eax
    mov eax, DWORD PTR [rip + peek_col_value]
    push rax
    pop rax
    mov DWORD PTR [rip + tok_col], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + peek_ready], eax
    mov eax, DWORD PTR [rip + tok_kind]
    push rax
    pop rax
    jmp .L_advance_token_return
.L_advance_token_else_100:
    xor eax, eax
    call lex_raw
    push rax
    add rsp, 8
    xor eax, eax
    call copy_raw_current
    push rax
    pop rax
    jmp .L_advance_token_return
    xor eax, eax
.L_advance_token_return:
    mov rsp, rbp
    pop rbp
    ret
.size advance_token, .-advance_token

.globl peek_token
.type peek_token, @function
peek_token:
    push rbp
    mov rbp, rsp
    mov eax, DWORD PTR [rip + peek_ready]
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
    xor eax, eax
    call lex_raw
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + raw_kind]
    push rax
    pop rax
    mov DWORD PTR [rip + peek_kind_value], eax
    mov eax, DWORD PTR [rip + raw_value]
    push rax
    pop rax
    mov DWORD PTR [rip + peek_value_value], eax
    mov eax, DWORD PTR [rip + raw_name]
    push rax
    pop rax
    mov DWORD PTR [rip + peek_name_value], eax
    mov eax, DWORD PTR [rip + raw_line]
    push rax
    pop rax
    mov DWORD PTR [rip + peek_line_value], eax
    mov eax, DWORD PTR [rip + raw_col]
    push rax
    pop rax
    mov DWORD PTR [rip + peek_col_value], eax
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rip + peek_ready], eax
.L_peek_token_else_101:
    mov eax, DWORD PTR [rip + peek_kind_value]
    push rax
    pop rax
    jmp .L_peek_token_return
    xor eax, eax
.L_peek_token_return:
    mov rsp, rbp
    pop rbp
    ret
.size peek_token, .-peek_token

.globl expect
.type expect, @function
expect:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, DWORD PTR [rip + tok_kind]
    push rax
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_expect_return
.L_expect_else_102:
    xor eax, eax
    call advance_token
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
.size expect, .-expect

.globl is_main_name
.type is_main_name, @function
is_main_name:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + name_length]
    mov eax, DWORD PTR [r10+rcx*4]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 0
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 3
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call name_char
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
.size is_main_name, .-is_main_name

.globl find_global
.type find_global, @function
find_global:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
.L_find_global_loop_108:
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, DWORD PTR [rip + global_count]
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
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rax
    jmp .L_find_global_return
.L_find_global_else_109:
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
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
.size find_global, .-find_global

.globl add_global
.type add_global, @function
add_global:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rip + outputs_started]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_add_global_return
.L_add_global_else_110:
    mov eax, DWORD PTR [rbp-8]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_add_global_return
.L_add_global_else_111:
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call find_global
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_add_global_return
.L_add_global_else_112:
    mov eax, DWORD PTR [rip + global_count]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_add_global_return
.L_add_global_else_113:
    mov eax, DWORD PTR [rip + global_count]
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + global_name]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + global_size]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, DWORD PTR [rip + global_bytes]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + global_offset]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rip + global_bytes]
    push rax
    mov eax, DWORD PTR [rbp-8]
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
    mov DWORD PTR [rip + global_bytes], eax
    mov eax, DWORD PTR [rip + global_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + global_count], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rax
    jmp .L_add_global_return
    xor eax, eax
.L_add_global_return:
    mov rsp, rbp
    pop rbp
    ret
.size add_global, .-add_global

.globl find_extern
.type find_extern, @function
find_extern:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
.L_find_extern_loop_114:
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, DWORD PTR [rip + extern_count]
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
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rcx
    lea r10, [rip + extern_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rax
    jmp .L_find_extern_return
.L_find_extern_else_115:
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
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
.size find_extern, .-find_extern

.globl add_extern
.type add_extern, @function
add_extern:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rip + outputs_started]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_add_extern_return
.L_add_extern_else_116:
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call find_extern
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rcx
    lea r10, [rip + extern_arity]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    mov eax, DWORD PTR [rbp-8]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_add_extern_return
.L_add_extern_else_118:
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rax
    jmp .L_add_extern_return
.L_add_extern_else_117:
    mov eax, DWORD PTR [rip + extern_count]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_add_extern_return
.L_add_extern_else_119:
    mov eax, DWORD PTR [rip + extern_count]
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + extern_name]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + extern_arity]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rip + extern_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + extern_count], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rax
    jmp .L_add_extern_return
    xor eax, eax
.L_add_extern_return:
    mov rsp, rbp
    pop rbp
    ret
.size add_extern, .-add_extern

.globl find_local
.type find_local, @function
find_local:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
.L_find_local_loop_120:
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, DWORD PTR [rip + local_count]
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
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rcx
    lea r10, [rip + local_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rax
    jmp .L_find_local_return
.L_find_local_else_121:
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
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
.size find_local, .-find_local

.globl add_local
.type add_local, @function
add_local:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call find_local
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_add_local_return
.L_add_local_else_122:
    mov eax, DWORD PTR [rip + local_count]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_add_local_return
.L_add_local_else_123:
    mov eax, DWORD PTR [rip + local_count]
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + local_name]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rip + local_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + local_count], eax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rax
    jmp .L_add_local_return
    xor eax, eax
.L_add_local_return:
    mov rsp, rbp
    pop rbp
    ret
.size add_local, .-add_local

.globl emit_mir
.type emit_mir, @function
emit_mir:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov DWORD PTR [rbp-12], edx
    mov DWORD PTR [rbp-16], ecx
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-20], eax
    mov eax, DWORD PTR [rip + mir_count]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_emit_mir_return
.L_emit_mir_else_124:
    mov eax, DWORD PTR [rip + mir_count]
    push rax
    pop rax
    mov DWORD PTR [rbp-20], eax
    mov eax, DWORD PTR [rbp-20]
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + mir_op]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rbp-20]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + mir_a]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rbp-20]
    push rax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + mir_b]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rbp-20]
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + mir_text]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rip + mir_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + mir_count], eax
    mov eax, DWORD PTR [rbp-20]
    push rax
    pop rax
    jmp .L_emit_mir_return
    xor eax, eax
.L_emit_mir_return:
    mov rsp, rbp
    pop rbp
    ret
.size emit_mir, .-emit_mir

.globl patch_mir_b
.type patch_mir_b, @function
patch_mir_b:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, DWORD PTR [rbp-4]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_patch_mir_b_return
.L_patch_mir_b_else_125:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + mir_count]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_patch_mir_b_return
.L_patch_mir_b_else_126:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + mir_b]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rax
    jmp .L_patch_mir_b_return
    xor eax, eax
.L_patch_mir_b_return:
    mov rsp, rbp
    pop rbp
    ret
.size patch_mir_b, .-patch_mir_b

.globl new_control
.type new_control, @function
new_control:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rip + next_control_id]
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rip + next_control_id]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + next_control_id], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_new_control_return
    xor eax, eax
.L_new_control_return:
    mov rsp, rbp
    pop rbp
    ret
.size new_control, .-new_control

.globl output_char
.type output_char, @function
output_char:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call uxp_putc
    push rax
    pop rax
    jmp .L_output_char_return
    xor eax, eax
.L_output_char_return:
    mov rsp, rbp
    pop rbp
    ret
.size output_char, .-output_char

.globl output_fragment
.type output_fragment, @function
output_fragment:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call uxp_putfrag
    push rax
    pop rax
    jmp .L_output_fragment_return
    xor eax, eax
.L_output_fragment_return:
    mov rsp, rbp
    pop rbp
    ret
.size output_fragment, .-output_fragment

.globl output_integer
.type output_integer, @function
output_integer:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call uxp_puti
    push rax
    pop rax
    jmp .L_output_integer_return
    xor eax, eax
.L_output_integer_return:
    mov rsp, rbp
    pop rbp
    ret
.size output_integer, .-output_integer

.globl output_name
.type output_name, @function
output_name:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
.L_output_name_loop_127:
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rcx
    lea r10, [rip + name_length]
    mov eax, DWORD PTR [r10+rcx*4]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rsi
    pop rdi
    sub rsp, 8
    xor eax, eax
    call name_char
    add rsp, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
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
.size output_name, .-output_name

.globl output_newline
.type output_newline, @function
output_newline:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 10
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    pop rax
    jmp .L_output_newline_return
    xor eax, eax
.L_output_newline_return:
    mov rsp, rbp
    pop rbp
    ret
.size output_newline, .-output_newline

.globl output_indent
.type output_indent, @function
output_indent:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
.L_output_indent_loop_128:
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 32
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 32
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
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
.size output_indent, .-output_indent

.globl line_fragment
.type line_fragment, @function
line_fragment:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    pop rax
    jmp .L_line_fragment_return
    xor eax, eax
.L_line_fragment_return:
    mov rsp, rbp
    pop rbp
    ret
.size line_fragment, .-line_fragment

.globl put_condition
.type put_condition, @function
put_condition:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 101
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
.L_put_condition_else_129:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 110
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 101
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
.L_put_condition_else_130:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 108
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
.L_put_condition_else_131:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 108
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 101
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
.L_put_condition_else_132:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 103
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_put_condition_return
.L_put_condition_else_133:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 103
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 101
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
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
.size put_condition, .-put_condition

.globl begin_outputs
.type begin_outputs, @function
begin_outputs:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rip + outputs_started]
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
    mov DWORD PTR [rip + outputs_started], eax
    mov eax, 1
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 2
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_begin_outputs_loop_135:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + extern_count]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + extern_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_begin_outputs_loop_135
.L_begin_outputs_break_135:
    mov eax, 1
    push rax
    mov eax, 4
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_begin_outputs_loop_136:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + global_count]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 5
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + global_size]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_begin_outputs_loop_136
.L_begin_outputs_break_136:
    mov eax, 1
    push rax
    mov eax, 6
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 64
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_begin_outputs_loop_137:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + extern_count]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + extern_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_begin_outputs_loop_137
.L_begin_outputs_break_137:
    mov eax, 2
    push rax
    mov eax, 66
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 67
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_begin_outputs_loop_138:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + global_count]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 68
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + global_size]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_begin_outputs_loop_138
.L_begin_outputs_break_138:
    mov eax, 2
    push rax
    mov eax, 69
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 82
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_begin_outputs_loop_139:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + extern_count]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_indent
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 83
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + extern_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 84
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + extern_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + temporary_param_count], eax
.L_begin_outputs_loop_140:
    mov eax, DWORD PTR [rip + temporary_param_count]
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + extern_arity]
    mov eax, DWORD PTR [r10+rcx*4]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + temporary_param_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + temporary_param_count], eax
    jmp .L_begin_outputs_loop_140
.L_begin_outputs_break_140:
    mov eax, 3
    push rax
    mov eax, 86
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_begin_outputs_loop_139
.L_begin_outputs_break_139:
    mov eax, 3
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_indent
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 87
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rdi
    xor eax, eax
    call output_newline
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
.size begin_outputs, .-begin_outputs

.globl local_offset
.type local_offset, @function
local_offset:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, DWORD PTR [rbp-4]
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
.size local_offset, .-local_offset

.globl round_frame
.type round_frame, @function
round_frame:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-4]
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
.size round_frame, .-round_frame

.globl emit_win_function
.type emit_win_function, @function
emit_win_function:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-20], eax
    mov eax, DWORD PTR [rip + local_count]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    pop rdi
    xor eax, eax
    call round_frame
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 7
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 9
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 10
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
.L_emit_win_function_else_142:
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_emit_win_function_loop_143:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + parameter_count]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    sub rsp, 8
    xor eax, eax
    call local_offset
    add rsp, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_144
.L_emit_win_function_else_144:
    mov eax, DWORD PTR [rbp-4]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_145
.L_emit_win_function_else_145:
    mov eax, DWORD PTR [rbp-4]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_146
.L_emit_win_function_else_146:
    mov eax, 1
    push rax
    mov eax, 16
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
.L_emit_win_function_ifend_146:
.L_emit_win_function_ifend_145:
.L_emit_win_function_ifend_144:
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_emit_win_function_loop_143
.L_emit_win_function_break_143:
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_emit_win_function_loop_147:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + mir_count]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_op]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_148
.L_emit_win_function_else_148:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdi
    sub rsp, 8
    xor eax, eax
    call local_offset
    add rsp, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 20
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_149
.L_emit_win_function_else_149:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 22
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdi
    sub rsp, 8
    xor eax, eax
    call local_offset
    add rsp, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 23
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_150
.L_emit_win_function_else_150:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_153
.L_emit_win_function_else_153:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_154
.L_emit_win_function_else_154:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_155
.L_emit_win_function_else_155:
    mov eax, 1
    push rax
    mov eax, 28
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 29
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_152
.L_emit_win_function_else_152:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 31
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_157
.L_emit_win_function_else_157:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 32
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 33
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 34
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_158
.L_emit_win_function_else_158:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 21
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 35
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 36
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call put_condition
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 37
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 34
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_160
.L_emit_win_function_else_160:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    mov DWORD PTR [rbp-20], eax
    mov eax, DWORD PTR [rbp-20]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
.L_emit_win_function_else_162:
    mov eax, DWORD PTR [rbp-20]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
.L_emit_win_function_else_163:
    mov eax, DWORD PTR [rbp-20]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
.L_emit_win_function_else_164:
    mov eax, DWORD PTR [rbp-20]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
.L_emit_win_function_else_165:
    mov eax, DWORD PTR [rbp-16]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_166
.L_emit_win_function_else_166:
    mov eax, 1
    push rax
    mov eax, 132
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
.L_emit_win_function_ifend_166:
    mov eax, 1
    push rax
    mov eax, 42
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_text]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_167
.L_emit_win_function_else_167:
    mov eax, 1
    push rax
    mov eax, 134
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
.L_emit_win_function_ifend_167:
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_161
.L_emit_win_function_else_161:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_168
.L_emit_win_function_else_168:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 45
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 46
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_169
.L_emit_win_function_else_169:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 32
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 47
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 48
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_170
.L_emit_win_function_else_170:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 49
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 50
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 48
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_171
.L_emit_win_function_else_171:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_b]
    mov eax, DWORD PTR [r10+rcx*4]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_173
.L_emit_win_function_else_173:
    mov eax, 1
    push rax
    mov eax, 48
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
.L_emit_win_function_ifend_173:
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_172
.L_emit_win_function_else_172:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 51
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_174
.L_emit_win_function_else_174:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 32
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 47
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 52
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_175
.L_emit_win_function_else_175:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 51
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 50
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 52
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_176
.L_emit_win_function_else_176:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 52
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_177
.L_emit_win_function_else_177:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 58
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_178
.L_emit_win_function_else_178:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 60
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 61
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_win_function_ifend_179
.L_emit_win_function_else_179:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 57
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 58
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 62
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_win_function_ifend_180
.L_emit_win_function_else_180:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 41
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 57
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 58
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 63
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_emit_win_function_loop_147
.L_emit_win_function_break_147:
    mov eax, DWORD PTR [rbp-16]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    add rsp, 8
.L_emit_win_function_else_182:
    mov eax, 1
    push rax
    mov eax, 53
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 50
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 46
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 54
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 55
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 56
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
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
.size emit_win_function, .-emit_win_function

.globl emit_host_function
.type emit_host_function, @function
emit_host_function:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-20], eax
    mov eax, DWORD PTR [rip + local_count]
    push rax
    mov eax, 4
    push rax
    pop r10
    pop rax
    imul eax, r10d
    push rax
    pop rdi
    xor eax, eax
    call round_frame
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 70
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 78
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 79
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 9
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 10
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
.L_emit_host_function_else_183:
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_emit_host_function_loop_184:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + parameter_count]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    sub rsp, 8
    xor eax, eax
    call local_offset
    add rsp, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 20
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 44
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 32
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_char
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 135
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_emit_host_function_loop_184
.L_emit_host_function_break_184:
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_emit_host_function_loop_185:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + mir_count]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_op]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_186
.L_emit_host_function_else_186:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdi
    sub rsp, 8
    xor eax, eax
    call local_offset
    add rsp, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 20
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_187
.L_emit_host_function_else_187:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 72
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdi
    sub rsp, 8
    xor eax, eax
    call local_offset
    add rsp, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 23
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_188
.L_emit_host_function_else_188:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_191
.L_emit_host_function_else_191:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_192
.L_emit_host_function_else_192:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_193
.L_emit_host_function_else_193:
    mov eax, 2
    push rax
    mov eax, 28
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 29
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_190
.L_emit_host_function_else_190:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 31
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_195
.L_emit_host_function_else_195:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 32
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 33
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 34
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_196
.L_emit_host_function_else_196:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 21
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 35
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 36
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call put_condition
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 37
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 34
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_198
.L_emit_host_function_else_198:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    mov DWORD PTR [rbp-20], eax
    mov eax, DWORD PTR [rbp-20]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 146
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
.L_emit_host_function_else_200:
    mov eax, DWORD PTR [rbp-20]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 145
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
.L_emit_host_function_else_201:
    mov eax, DWORD PTR [rbp-20]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 144
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
.L_emit_host_function_else_202:
    mov eax, DWORD PTR [rbp-20]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 143
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
.L_emit_host_function_else_203:
    mov eax, DWORD PTR [rbp-16]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
.L_emit_host_function_else_204:
    mov eax, 2
    push rax
    mov eax, 151
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 42
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_text]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
.L_emit_host_function_else_205:
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_199
.L_emit_host_function_else_199:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_206
.L_emit_host_function_else_206:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 45
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 46
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_207
.L_emit_host_function_else_207:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 32
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 47
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 48
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_208
.L_emit_host_function_else_208:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 49
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 50
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 48
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_209
.L_emit_host_function_else_209:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_b]
    mov eax, DWORD PTR [r10+rcx*4]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_211
.L_emit_host_function_else_211:
    mov eax, 2
    push rax
    mov eax, 48
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
.L_emit_host_function_ifend_211:
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_210
.L_emit_host_function_else_210:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 51
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_212
.L_emit_host_function_else_212:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 32
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 47
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 52
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_213
.L_emit_host_function_else_213:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 51
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 50
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 52
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_214
.L_emit_host_function_else_214:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 52
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_215
.L_emit_host_function_else_215:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 58
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_216
.L_emit_host_function_else_216:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 75
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 61
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    jmp .L_emit_host_function_ifend_217
.L_emit_host_function_else_217:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 73
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 58
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 76
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 18
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_host_function_ifend_218
.L_emit_host_function_else_218:
    mov eax, DWORD PTR [rbp-8]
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
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 41
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 73
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rip + global_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 58
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 77
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_emit_host_function_loop_185
.L_emit_host_function_break_185:
    mov eax, DWORD PTR [rbp-16]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    add rsp, 8
.L_emit_host_function_else_220:
    mov eax, 2
    push rax
    mov eax, 53
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 50
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 46
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 8
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 54
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 55
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 56
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call line_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 80
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, 81
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 2
    push rax
    pop rdi
    xor eax, eax
    call output_newline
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
.size emit_host_function, .-emit_host_function

.globl wat_line_fragment
.type wat_line_fragment, @function
wat_line_fragment:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_indent
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    pop rax
    jmp .L_wat_line_fragment_return
    xor eax, eax
.L_wat_line_fragment_return:
    mov rsp, rbp
    pop rbp
    ret
.size wat_line_fragment, .-wat_line_fragment

.globl wat_line_number
.type wat_line_number, @function
wat_line_number:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov DWORD PTR [rbp-12], edx
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_indent
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_integer
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    pop rax
    jmp .L_wat_line_number_return
    xor eax, eax
.L_wat_line_number_return:
    mov rsp, rbp
    pop rbp
    ret
.size wat_line_number, .-wat_line_number

.globl wat_line_name
.type wat_line_name, @function
wat_line_name:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov DWORD PTR [rbp-8], esi
    mov DWORD PTR [rbp-12], edx
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_indent
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    pop rax
    jmp .L_wat_line_name_return
    xor eax, eax
.L_wat_line_name_return:
    mov rsp, rbp
    pop rbp
    ret
.size wat_line_name, .-wat_line_name

.globl emit_wat_function
.type emit_wat_function, @function
emit_wat_function:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, 2
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 3
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_indent
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 88
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rdi
    xor eax, eax
    call is_main_name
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
.L_emit_wat_function_else_221:
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_emit_wat_function_loop_222:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + parameter_count]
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
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + local_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 91
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_emit_wat_function_loop_222
.L_emit_wat_function_break_222:
    mov eax, 3
    push rax
    mov eax, 92
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + parameter_count]
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_emit_wat_function_loop_223:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + local_count]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_indent
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 93
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + local_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_name
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, 91
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_emit_wat_function_loop_223
.L_emit_wat_function_break_223:
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 94
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 95
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
.L_emit_wat_function_loop_224:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + mir_count]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_op]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_225
.L_emit_wat_function_else_225:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 97
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rip + local_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_name
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_226
.L_emit_wat_function_else_226:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 98
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rcx
    lea r10, [rip + local_name]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_name
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_227
.L_emit_wat_function_else_227:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 99
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_228
.L_emit_wat_function_else_228:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 100
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_229
.L_emit_wat_function_else_229:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 101
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_230
.L_emit_wat_function_else_230:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 102
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_231
.L_emit_wat_function_else_231:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 103
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_232
.L_emit_wat_function_else_232:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 104
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 101
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_233
.L_emit_wat_function_else_233:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 105
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_234
.L_emit_wat_function_else_234:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 106
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_235
.L_emit_wat_function_else_235:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 107
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_236
.L_emit_wat_function_else_236:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 108
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_237
.L_emit_wat_function_else_237:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 109
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_238
.L_emit_wat_function_else_238:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 110
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_239
.L_emit_wat_function_else_239:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 111
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_240
.L_emit_wat_function_else_240:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 112
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_text]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_name
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_241
.L_emit_wat_function_else_241:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 113
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_242
.L_emit_wat_function_else_242:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 114
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_243
.L_emit_wat_function_else_243:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 115
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    jmp .L_emit_wat_function_ifend_244
.L_emit_wat_function_else_244:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 116
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    jmp .L_emit_wat_function_ifend_245
.L_emit_wat_function_else_245:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 117
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_246
.L_emit_wat_function_else_246:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 118
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 119
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    jmp .L_emit_wat_function_ifend_247
.L_emit_wat_function_else_247:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 105
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 120
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_248
.L_emit_wat_function_else_248:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 121
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 117
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 117
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_249
.L_emit_wat_function_else_249:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 122
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_250
.L_emit_wat_function_else_250:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    pop rcx
    lea r10, [rip + global_offset]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 123
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_251
.L_emit_wat_function_else_251:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 125
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    pop rcx
    lea r10, [rip + global_offset]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 128
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 124
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_252
.L_emit_wat_function_else_252:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 130
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 101
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    pop rcx
    lea r10, [rip + global_offset]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 99
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 123
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    jmp .L_emit_wat_function_ifend_253
.L_emit_wat_function_else_253:
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    lea r10, [rip + mir_a]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 125
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 126
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 127
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 130
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 101
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    pop rcx
    lea r10, [rip + global_offset]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 99
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 128
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 124
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    jmp .L_emit_wat_function_loop_224
.L_emit_wat_function_break_224:
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 96
    push rax
    mov eax, 0
    push rax
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_number
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    mov eax, 129
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call wat_line_fragment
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
.size emit_wat_function, .-emit_wat_function

.globl emit_current_function
.type emit_current_function, @function
emit_current_function:
    push rbp
    mov rbp, rsp
    xor eax, eax
    call begin_outputs
    push rax
    add rsp, 8
    xor eax, eax
    call emit_win_function
    push rax
    add rsp, 8
    xor eax, eax
    call emit_host_function
    push rax
    add rsp, 8
    xor eax, eax
    call emit_wat_function
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + function_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + function_count], eax
    mov eax, DWORD PTR [rip + function_name]
    push rax
    pop rdi
    xor eax, eax
    call is_main_name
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
    mov DWORD PTR [rip + found_main], eax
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
.size emit_current_function, .-emit_current_function

.globl parse_primary
.type parse_primary, @function
parse_primary:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rip + tok_kind]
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
    mov eax, DWORD PTR [rip + tok_value]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_256:
    mov eax, DWORD PTR [rip + tok_kind]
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
    mov eax, DWORD PTR [rip + tok_name]
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    xor eax, eax
    call peek_token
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, 40
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
.L_parse_primary_loop_260:
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_261:
    jmp .L_parse_primary_loop_260
.L_parse_primary_break_260:
.L_parse_primary_else_259:
    mov eax, 41
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, 17
    push rax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 0
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_258:
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + tok_kind]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call find_global
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rbp-16]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_263:
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, 93
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, 29
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_262:
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call find_local
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_264:
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call find_global
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, DWORD PTR [rbp-16]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_265:
    mov eax, DWORD PTR [rbp-16]
    push rax
    pop rcx
    lea r10, [rip + global_size]
    mov eax, DWORD PTR [r10+rcx*4]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_266:
    mov eax, 27
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_257:
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, 41
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_primary_return
.L_parse_primary_else_267:
    mov eax, 9405
    push rax
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_primary_return
    xor eax, eax
.L_parse_primary_return:
    mov rsp, rbp
    pop rbp
    ret
.size parse_primary, .-parse_primary

.globl parse_unary
.type parse_unary, @function
parse_unary:
    push rbp
    mov rbp, rsp
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_unary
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_unary_return
.L_parse_unary_else_268:
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_unary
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_unary_return
.L_parse_unary_else_269:
    xor eax, eax
    call parse_primary
    push rax
    pop rax
    jmp .L_parse_unary_return
    xor eax, eax
.L_parse_unary_return:
    mov rsp, rbp
    pop rbp
    ret
.size parse_unary, .-parse_unary

.globl parse_multiplicative
.type parse_multiplicative, @function
parse_multiplicative:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    xor eax, eax
    call parse_unary
    push rax
    add rsp, 8
.L_parse_multiplicative_loop_270:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_parse_multiplicative_break_270
    mov eax, DWORD PTR [rip + tok_kind]
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_unary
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    jmp .L_parse_multiplicative_ifend_271
.L_parse_multiplicative_else_271:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_unary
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    jmp .L_parse_multiplicative_ifend_272
.L_parse_multiplicative_else_272:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_unary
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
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
.size parse_multiplicative, .-parse_multiplicative

.globl parse_additive
.type parse_additive, @function
parse_additive:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    xor eax, eax
    call parse_multiplicative
    push rax
    add rsp, 8
.L_parse_additive_loop_274:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_parse_additive_break_274
    mov eax, DWORD PTR [rip + tok_kind]
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_multiplicative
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    jmp .L_parse_additive_ifend_275
.L_parse_additive_else_275:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_multiplicative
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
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
.size parse_additive, .-parse_additive

.globl parse_relational
.type parse_relational, @function
parse_relational:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    xor eax, eax
    call parse_additive
    push rax
    add rsp, 8
.L_parse_relational_loop_277:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_parse_relational_break_277
    mov eax, DWORD PTR [rip + tok_kind]
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_additive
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    jmp .L_parse_relational_ifend_278
.L_parse_relational_else_278:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_additive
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    jmp .L_parse_relational_ifend_279
.L_parse_relational_else_279:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_additive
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    jmp .L_parse_relational_ifend_280
.L_parse_relational_else_280:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_additive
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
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
.size parse_relational, .-parse_relational

.globl parse_equality
.type parse_equality, @function
parse_equality:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    xor eax, eax
    call parse_relational
    push rax
    add rsp, 8
.L_parse_equality_loop_282:
    mov eax, 1
    push rax
    pop rax
    test eax, eax
    jz .L_parse_equality_break_282
    mov eax, DWORD PTR [rip + tok_kind]
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_relational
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    jmp .L_parse_equality_ifend_283
.L_parse_equality_else_283:
    mov eax, DWORD PTR [rbp-4]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_relational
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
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
.size parse_equality, .-parse_equality

.globl parse_expression
.type parse_expression, @function
parse_expression:
    push rbp
    mov rbp, rsp
    xor eax, eax
    call parse_equality
    push rax
    pop rax
    jmp .L_parse_expression_return
    xor eax, eax
.L_parse_expression_return:
    mov rsp, rbp
    pop rbp
    ret
.size parse_expression, .-parse_expression

.globl parse_block
.type parse_block, @function
parse_block:
    push rbp
    mov rbp, rsp
    mov eax, 123
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
.L_parse_block_loop_285:
    mov eax, DWORD PTR [rip + tok_kind]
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
    mov eax, DWORD PTR [rip + tok_kind]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_block_return
.L_parse_block_else_286:
    xor eax, eax
    call parse_statement
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + failed]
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
    pop rdi
    xor eax, eax
    call expect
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
.size parse_block, .-parse_block

.globl parse_statement
.type parse_statement, @function
parse_statement:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-20], eax
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, 59
    push rax
    pop rdi
    xor eax, eax
    call expect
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_288:
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + tok_kind]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_290:
    mov eax, DWORD PTR [rip + tok_name]
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call add_local
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_expression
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
.L_parse_statement_ifend_291:
    mov eax, 59
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_289:
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, 40
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, 41
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    xor eax, eax
    call new_control
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, 20
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    pop rax
    mov DWORD PTR [rbp-20], eax
    xor eax, eax
    call parse_statement
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + tok_kind]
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
    mov eax, DWORD PTR [rbp-20]
    push rax
    mov eax, 1
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call patch_mir_b
    push rax
    add rsp, 8
    mov eax, 21
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call parse_statement
    push rax
    add rsp, 8
    mov eax, 22
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 1
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    jmp .L_parse_statement_ifend_293
.L_parse_statement_else_293:
    mov eax, 22
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
.L_parse_statement_ifend_293:
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_292:
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    xor eax, eax
    call new_control
    push rax
    pop rax
    mov DWORD PTR [rbp-16], eax
    mov eax, 23
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 40
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, 41
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, 24
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + loop_depth]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_295:
    mov eax, DWORD PTR [rip + loop_depth]
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + loop_stack]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rip + loop_depth]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + loop_depth], eax
    xor eax, eax
    call parse_statement
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + loop_depth]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + loop_depth], eax
    mov eax, 25
    push rax
    mov eax, DWORD PTR [rbp-16]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_294:
    mov eax, DWORD PTR [rip + tok_kind]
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
    mov eax, DWORD PTR [rip + loop_depth]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_297:
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, 59
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, 26
    push rax
    mov eax, DWORD PTR [rip + loop_depth]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rcx
    lea r10, [rip + loop_stack]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_296:
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call parse_block
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_298:
    mov eax, DWORD PTR [rip + tok_kind]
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
    mov eax, DWORD PTR [rip + tok_name]
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    xor eax, eax
    call peek_token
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, 61
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, 59
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call find_local
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-8]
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
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_301:
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call find_global
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_302:
    mov eax, DWORD PTR [rbp-12]
    push rax
    pop rcx
    lea r10, [rip + global_size]
    mov eax, DWORD PTR [r10+rcx*4]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_303:
    mov eax, 28
    push rax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_300:
    xor eax, eax
    call peek_token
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, 91
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call find_global
    push rax
    pop rax
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_305:
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, 93
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, 61
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, 59
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, 30
    push rax
    mov eax, DWORD PTR [rbp-12]
    push rax
    mov eax, 0
    push rax
    mov eax, 0
    push rax
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_statement_return
.L_parse_statement_else_304:
.L_parse_statement_else_299:
    xor eax, eax
    call parse_expression
    push rax
    add rsp, 8
    mov eax, 59
    push rax
    pop rdi
    xor eax, eax
    call expect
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
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    xor eax, eax
    call emit_mir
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
.size parse_statement, .-parse_statement

.globl parse_parameter_list
.type parse_parameter_list, @function
parse_parameter_list:
    push rbp
    mov rbp, rsp
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + temporary_param_count], eax
    mov eax, 40
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + tok_kind]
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
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + tok_kind]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_parameter_list_return
.L_parse_parameter_list_else_308:
    mov eax, DWORD PTR [rip + temporary_param_count]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_parameter_list_return
.L_parse_parameter_list_else_309:
    mov eax, DWORD PTR [rip + temporary_param_count]
    push rax
    mov eax, DWORD PTR [rip + tok_name]
    push rax
    pop rax
    pop rcx
    lea r10, [rip + temporary_param]
    mov DWORD PTR [r10+rcx*4], eax
    mov eax, DWORD PTR [rip + temporary_param_count]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rip + temporary_param_count], eax
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    jmp .L_parse_parameter_list_loop_307
.L_parse_parameter_list_break_307:
.L_parse_parameter_list_else_306:
    mov eax, 41
    push rax
    pop rdi
    xor eax, eax
    call expect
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
.size parse_parameter_list, .-parse_parameter_list

.globl begin_function
.type begin_function, @function
begin_function:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], edi
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    mov DWORD PTR [rip + function_name], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + mir_count], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + local_count], eax
    mov eax, DWORD PTR [rip + temporary_param_count]
    push rax
    pop rax
    mov DWORD PTR [rip + parameter_count], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + loop_depth], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
.L_begin_function_loop_311:
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, DWORD PTR [rip + temporary_param_count]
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
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rcx
    lea r10, [rip + temporary_param]
    mov eax, DWORD PTR [r10+rcx*4]
    push rax
    pop rdi
    xor eax, eax
    call add_local
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-8]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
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
.size begin_function, .-begin_function

.globl parse_top_level
.type parse_top_level, @function
parse_top_level:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    mov eax, 258
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + tok_kind]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_top_level_return
.L_parse_top_level_else_312:
    mov eax, DWORD PTR [rip + tok_name]
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call parse_parameter_list
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + tok_kind]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rip + temporary_param_count]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call add_extern
    push rax
    add rsp, 8
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, 0
    push rax
    pop rax
    jmp .L_parse_top_level_return
.L_parse_top_level_else_314:
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rdi
    xor eax, eax
    call begin_function
    push rax
    add rsp, 8
    xor eax, eax
    call parse_block
    push rax
    add rsp, 8
    xor eax, eax
    call emit_current_function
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
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rip + tok_kind]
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
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + tok_kind]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    pop rax
    jmp .L_parse_top_level_return
.L_parse_top_level_else_316:
    mov eax, DWORD PTR [rip + tok_value]
    push rax
    pop rax
    mov DWORD PTR [rbp-8], eax
    xor eax, eax
    call advance_token
    push rax
    add rsp, 8
    mov eax, 93
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
.L_parse_top_level_else_315:
    mov eax, 59
    push rax
    pop rdi
    xor eax, eax
    call expect
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, DWORD PTR [rbp-8]
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call add_global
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
.size parse_top_level, .-parse_top_level

.globl finish_outputs
.type finish_outputs, @function
finish_outputs:
    push rbp
    mov rbp, rsp
    mov eax, DWORD PTR [rip + found_main]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    add rsp, 8
.L_finish_outputs_else_317:
    mov eax, DWORD PTR [rip + outputs_started]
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
    xor eax, eax
    call begin_outputs
    push rax
    add rsp, 8
.L_finish_outputs_else_318:
    mov eax, 3
    push rax
    mov eax, 129
    push rax
    pop rsi
    pop rdi
    xor eax, eax
    call output_fragment
    push rax
    add rsp, 8
    mov eax, 3
    push rax
    pop rdi
    xor eax, eax
    call output_newline
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + failed]
    push rax
    pop rdi
    xor eax, eax
    call uxp_finish
    push rax
    pop rax
    jmp .L_finish_outputs_return
    xor eax, eax
.L_finish_outputs_return:
    mov rsp, rbp
    pop rbp
    ret
.size finish_outputs, .-finish_outputs

.globl initialize_compiler
.type initialize_compiler, @function
initialize_compiler:
    push rbp
    mov rbp, rsp
    xor eax, eax
    call uxp_source_len
    push rax
    pop rax
    mov DWORD PTR [rip + source_length], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + source_pos], eax
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rip + source_line], eax
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rip + source_col], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + tok_kind], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + tok_value], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + tok_name], eax
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rip + tok_line], eax
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rip + tok_col], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + peek_ready], eax
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rip + name_count], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + name_data_count], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + mir_count], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + local_count], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + parameter_count], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + global_count], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + global_bytes], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + extern_count], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + loop_depth], eax
    mov eax, 1
    push rax
    pop rax
    mov DWORD PTR [rip + next_control_id], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + function_count], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + found_main], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + failed], eax
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rip + outputs_started], eax
    xor eax, eax
    call advance_token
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
.size initialize_compiler, .-initialize_compiler

.globl main
.type main, @function
main:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov eax, 0
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    xor eax, eax
    call uxp_init
    push rax
    pop rax
    mov DWORD PTR [rbp-4], eax
    mov eax, DWORD PTR [rbp-4]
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
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_main_return
.L_main_else_319:
    xor eax, eax
    call initialize_compiler
    push rax
    add rsp, 8
.L_main_loop_320:
    mov eax, DWORD PTR [rip + tok_kind]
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
    mov eax, DWORD PTR [rip + tok_kind]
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
    pop rdi
    xor eax, eax
    call fail
    push rax
    add rsp, 8
    jmp .L_main_break_320
.L_main_else_321:
    xor eax, eax
    call parse_top_level
    push rax
    add rsp, 8
    mov eax, DWORD PTR [rip + failed]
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
    xor eax, eax
    call finish_outputs
    push rax
    pop rax
    jmp .L_main_return
    xor eax, eax
.L_main_return:
    mov rsp, rbp
    pop rbp
    ret
.size main, .-main
