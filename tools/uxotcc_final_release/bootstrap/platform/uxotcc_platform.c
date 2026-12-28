/*
 * UXOTCC platform bridge
 *
 * This file deliberately contains no lexer, parser, MIR or backend control.
 * It only loads the source, opens three output streams, prints primitive
 * fragments/integers/bytes and reports an error location.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>

#define SOURCE_CAP 1048576

static unsigned char source_buffer[SOURCE_CAP];
static int source_length_value;
static FILE *outputs[4];

static const char *fragments[] = {
    "",
    "bits 64",
    "default rel",
    "extern ",
    "section .bss",
    ": resd ",
    "section .text",
    "global ",
    ":",
    "    push rbp",
    "    mov rbp, rsp",
    "    sub rsp, ",
    "    mov dword [rbp-",
    "], ecx",
    "], edx",
    "], r8d",
    "], r9d",
    "    mov eax, ",
    "    push rax",
    "    mov eax, dword [rbp-",
    "]",
    "    pop rax",
    "    mov dword [rbp-",
    "], eax",
    "    pop r10",
    "    add eax, r10d",
    "    sub eax, r10d",
    "    imul eax, r10d",
    "    cdq",
    "    idiv r10d",
    "    mov eax, edx",
    "    neg eax",
    "    test eax, eax",
    "    sete al",
    "    movzx eax, al",
    "    cmp eax, r10d",
    "    set",
    " al",
    "    pop r9",
    "    pop r8",
    "    pop rdx",
    "    pop rcx",
    "    call ",
    "    add rsp, ",
    "    add rsp, 8",
    "    jmp .L_",
    "_return",
    "    jz .L_",
    "_else_",
    "_ifend_",
    ".L_",
    "_loop_",
    "_break_",
    "    xor eax, eax",
    "    mov rsp, rbp",
    "    pop rbp",
    "    ret",
    "    lea r10, [rel ",
    "]",
    "    mov eax, dword [rel ",
    "    mov dword [rel ",
    "], eax",
    "    mov eax, dword [r10+rcx*4]",
    "    mov dword [r10+rcx*4], eax",
    ".intel_syntax noprefix",
    ".extern ",
    ".bss",
    ".align 4",
    ": .zero ",
    ".text",
    ".globl ",
    "    mov eax, DWORD PTR [rbp-",
    "    mov DWORD PTR [rbp-",
    "    lea r10, [rip + ",
    "    mov eax, DWORD PTR [rip + ",
    "    mov DWORD PTR [rip + ",
    "    mov eax, DWORD PTR [r10+rcx*4]",
    "    mov DWORD PTR [r10+rcx*4], eax",
    ".type ",
    ", @function",
    ".size ",
    ", .-",
    "(module",
    "(import \"uxp\" \"",
    "\" (func $",
    " (param i32)",
    " (result i32)))",
    "(memory (export \"memory\") 16)",
    "(func $",
    " (export \"main\")",
    " (param $",
    " i32)",
    " (result i32)",
    "(local $",
    "(local $__tmp i32)",
    "(local $__idx i32)",
    "i32.const ",
    "local.get $",
    "local.set $",
    "i32.add",
    "i32.sub",
    "i32.mul",
    "i32.div_s",
    "i32.rem_s",
    "i32.const -1",
    "i32.eqz",
    "i32.eq",
    "i32.ne",
    "i32.lt_s",
    "i32.le_s",
    "i32.gt_s",
    "i32.ge_s",
    "call $",
    "drop",
    "return",
    "if",
    "else",
    "end",
    "block $break",
    "loop $loop",
    "br_if $break",
    "br $loop",
    "br $break",
    "i32.load",
    "i32.store",
    "local.set $__tmp",
    "local.set $__idx",
    "local.get $__tmp",
    "local.get $__idx",
    ")",
    "i32.const 4",
    "    sub rsp, 32",
    "    sub rsp, 40",
    "    add rsp, 32",
    "    add rsp, 40",
    "edi",
    "esi",
    "edx",
    "ecx",
    "ecx",
    "edx",
    "r8d",
    "r9d",
    "rdi",
    "rsi",
    "rdx",
    "rcx",
    "rcx",
    "rdx",
    "r8",
    "r9",
    "    xor eax, eax",
    "    mov eax, DWORD PTR [rip + ",
    "    pop ",
    "    sub rsp, 8",
};

static const char *env_or_default(const char *name, const char *fallback) {
    const char *value = getenv(name);
    if (value && value[0]) return value;
    return fallback;
}

static int read_source(const char *path) {
    FILE *file;
    long size;
    size_t got;
    file = fopen(path, "rb");
    if (!file) {
        fprintf(stderr, "uxotcc-platform: cannot open source '%s': %s\n",
                path, strerror(errno));
        return 0;
    }
    if (fseek(file, 0, SEEK_END) != 0) {
        fclose(file);
        return 0;
    }
    size = ftell(file);
    if (size < 0 || size >= SOURCE_CAP) {
        fprintf(stderr, "uxotcc-platform: source size out of range: %ld\n", size);
        fclose(file);
        return 0;
    }
    rewind(file);
    got = fread(source_buffer, 1, (size_t)size, file);
    fclose(file);
    if (got != (size_t)size) return 0;
    source_buffer[got] = 0;
    source_length_value = (int)got;
    return 1;
}

int uxp_init(void) {
    const char *source_path;
    const char *win_path;
    const char *host_path;
    const char *wat_path;

    source_path = env_or_default("UXOTCC_SOURCE",
                                 "bootstrap/final/uxotcc.c");
    win_path = env_or_default("UXOTCC_WIN64_ASM",
                              "bootstrap/stages/final_stage_win64.asm");
    host_path = env_or_default("UXOTCC_HOST_ASM",
                               "bootstrap/stages/final_stage_host.s");
    wat_path = env_or_default("UXOTCC_WAT",
                              "bootstrap/stages/final_stage.wat");

    memset(source_buffer, 0, sizeof(source_buffer));
    memset(outputs, 0, sizeof(outputs));
    source_length_value = 0;

    if (!read_source(source_path)) return 2;

    outputs[1] = fopen(win_path, "wb");
    outputs[2] = fopen(host_path, "wb");
    outputs[3] = fopen(wat_path, "wb");
    if (!outputs[1] || !outputs[2] || !outputs[3]) {
        fprintf(stderr, "uxotcc-platform: cannot open output files\n");
        if (outputs[1]) fclose(outputs[1]);
        if (outputs[2]) fclose(outputs[2]);
        if (outputs[3]) fclose(outputs[3]);
        memset(outputs, 0, sizeof(outputs));
        return 3;
    }
    return 0;
}

int uxp_source_len(void) {
    return source_length_value;
}

int uxp_source_byte(int index) {
    if (index < 0 || index >= source_length_value) return 0;
    return source_buffer[index];
}

int uxp_putc(int target, int value) {
    if (target < 1 || target > 3 || !outputs[target]) return -1;
    if (fputc(value & 255, outputs[target]) == EOF) return -1;
    return value & 255;
}

int uxp_puti(int target, int value) {
    if (target < 1 || target > 3 || !outputs[target]) return -1;
    if (fprintf(outputs[target], "%d", value) < 0) return -1;
    return value;
}

int uxp_putfrag(int target, int fragment) {
    size_t count = sizeof(fragments) / sizeof(fragments[0]);
    if (target < 1 || target > 3 || !outputs[target]) return -1;
    if (fragment < 0 || (size_t)fragment >= count) return -1;
    if (fputs(fragments[fragment], outputs[target]) == EOF) return -1;
    return fragment;
}

int uxp_report(int code, int line, int column) {
    fprintf(stderr, "uxotcc: error code=%d line=%d col=%d\n",
            code, line, column);
    return code;
}

int uxp_finish(int status) {
    int target;
    for (target = 1; target <= 3; ++target) {
        if (outputs[target]) {
            if (fclose(outputs[target]) != 0 && status == 0) status = 4;
            outputs[target] = NULL;
        }
    }
    if (status == 0) {
        fprintf(stderr, "uxotcc: status=PASS\n");
    }
    return status == 0 ? 0 : 2;
}
