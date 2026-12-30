.intel_syntax noprefix
.text

.globl fib
fib:
    push rbp
    mov rbp, rsp
    sub rsp, 16
    mov DWORD PTR [rbp-4], ecx
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    cmp eax, r10d
    setle al
    movzx eax, al
    push rax
    pop rax
    test eax, eax
    jz .L_fib_else_1
    mov eax, DWORD PTR [rbp-4]
    push rax
    pop rax
    jmp .L_fib_return
.L_fib_else_1:
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 1
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rcx
    sub rsp, 32
    call fib
    add rsp, 32
    push rax
    mov eax, DWORD PTR [rbp-4]
    push rax
    mov eax, 2
    push rax
    pop r10
    pop rax
    sub eax, r10d
    push rax
    pop rcx
    sub rsp, 40
    call fib
    add rsp, 40
    push rax
    pop r10
    pop rax
    add eax, r10d
    push rax
    pop rax
    jmp .L_fib_return
    xor eax, eax
.L_fib_return:
    mov rsp, rbp
    pop rbp
    ret

.globl main
main:
    push rbp
    mov rbp, rsp
    mov eax, 10
    push rax
    pop rcx
    sub rsp, 32
    call fib
    add rsp, 32
    push rax
    pop rax
    jmp .L_main_return
    xor eax, eax
.L_main_return:
    mov rsp, rbp
    pop rbp
    ret
