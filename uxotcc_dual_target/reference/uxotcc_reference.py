#!/usr/bin/env python3
"""Reference implementation for the uXBasic uX-OTCC compiler.

This is not the product compiler. It mirrors the grammar and flat per-function
MIR used by src/uxotcc.uxb so the algorithm can be regression-tested on systems
where the current uXBasic compiler binary is not available.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path
import argparse
import sys


class CompileError(Exception):
    pass


class K(Enum):
    EOF = auto(); IDENT = auto(); NUMBER = auto()
    INT = auto(); RETURN = auto(); IF = auto(); ELSE = auto(); WHILE = auto(); BREAK = auto()
    EQ = auto(); NE = auto(); LE = auto(); GE = auto()


@dataclass(slots=True)
class Token:
    kind: K | str
    text: str
    value: int
    line: int
    col: int


class Lexer:
    KEYWORDS = {
        "int": K.INT,
        "return": K.RETURN,
        "if": K.IF,
        "else": K.ELSE,
        "while": K.WHILE,
        "break": K.BREAK,
    }

    def __init__(self, source: str):
        self.s = source.replace("\r\n", "\n").replace("\r", "\n")
        self.i = 0
        self.line = 1
        self.col = 1

    def ch(self, n: int = 0) -> str:
        p = self.i + n
        return self.s[p] if p < len(self.s) else "\0"

    def advance(self) -> str:
        c = self.ch()
        if c == "\0":
            return c
        self.i += 1
        if c == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return c

    def skip(self) -> None:
        while True:
            while self.ch() in " \t\n":
                self.advance()
            if self.ch() == "/" and self.ch(1) == "/":
                while self.ch() not in ("\n", "\0"):
                    self.advance()
                continue
            if self.ch() == "/" and self.ch(1) == "*":
                self.advance(); self.advance()
                while not (self.ch() == "*" and self.ch(1) == "/"):
                    if self.ch() == "\0":
                        raise CompileError("unterminated block comment")
                    self.advance()
                self.advance(); self.advance()
                continue
            return

    def next(self) -> Token:
        self.skip()
        line, col = self.line, self.col
        c = self.ch()
        if c == "\0":
            return Token(K.EOF, "", 0, line, col)
        if c.isalpha() or c == "_":
            start = self.i
            while self.ch().isalnum() or self.ch() == "_":
                self.advance()
            text = self.s[start:self.i]
            return Token(self.KEYWORDS.get(text, K.IDENT), text, 0, line, col)
        if c.isdigit():
            value = 0
            start = self.i
            while self.ch().isdigit():
                value = value * 10 + ord(self.advance()) - 48
            return Token(K.NUMBER, self.s[start:self.i], value, line, col)
        two = c + self.ch(1)
        mapping = {"==": K.EQ, "!=": K.NE, "<=": K.LE, ">=": K.GE}
        if two in mapping:
            self.advance(); self.advance()
            return Token(mapping[two], two, 0, line, col)
        if c in "+-*/%(){};,=<>!":
            self.advance()
            return Token(c, c, 0, line, col)
        raise CompileError(f"{line}:{col}: unexpected character {c!r}")


class Op(Enum):
    CONST = auto(); LOAD = auto(); STORE = auto()
    ADD = auto(); SUB = auto(); MUL = auto(); DIV = auto(); MOD = auto(); NEG = auto(); NOT = auto()
    EQ = auto(); NE = auto(); LT = auto(); LE = auto(); GT = auto(); GE = auto()
    CALL = auto(); DROP = auto(); RET = auto()
    IF_BEGIN = auto(); ELSE = auto(); IF_END = auto()
    WHILE_BEGIN = auto(); WHILE_TEST = auto(); WHILE_END = auto(); BREAK = auto()


@dataclass(slots=True)
class Instr:
    op: Op
    a: int = 0
    b: int = 0
    text: str = ""


@dataclass(slots=True)
class Function:
    name: str
    param: str | None
    locals: list[str]
    code: list[Instr]


class Parser:
    def __init__(self, source: str):
        self.lex = Lexer(source)
        self.cur = self.lex.next()
        self.peeked: Token | None = None
        self.functions: list[Function] = []
        self.fn_name = ""
        self.param: str | None = None
        self.locals: list[str] = []
        self.code: list[Instr] = []
        self.next_control_id = 1
        self.loop_stack: list[int] = []

    def peek(self) -> Token:
        if self.peeked is None:
            self.peeked = self.lex.next()
        return self.peeked

    def advance(self) -> None:
        if self.peeked is not None:
            self.cur = self.peeked
            self.peeked = None
        else:
            self.cur = self.lex.next()

    def error(self, msg: str) -> CompileError:
        return CompileError(f"{self.cur.line}:{self.cur.col}: {msg}; got {self.cur.text!r}")

    def expect(self, kind: K | str) -> Token:
        if self.cur.kind != kind:
            raise self.error(f"expected {kind}")
        t = self.cur
        self.advance()
        return t

    def emit(self, op: Op, a: int = 0, b: int = 0, text: str = "") -> int:
        self.code.append(Instr(op, a, b, text))
        return len(self.code) - 1

    def add_local(self, name: str) -> int:
        if name in self.locals:
            raise self.error(f"duplicate local {name}")
        self.locals.append(name)
        return len(self.locals) - 1

    def local_index(self, name: str) -> int:
        try:
            return self.locals.index(name)
        except ValueError as exc:
            raise self.error(f"unknown local {name}") from exc

    def parse(self) -> list[Function]:
        while self.cur.kind != K.EOF:
            self.parse_function()
        if not any(f.name == "main" for f in self.functions):
            raise CompileError("missing int main()")
        return self.functions

    def parse_function(self) -> None:
        self.expect(K.INT)
        name = self.expect(K.IDENT).text
        self.expect("(")
        param = None
        if self.cur.kind != ")":
            self.expect(K.INT)
            param = self.expect(K.IDENT).text
            if self.cur.kind == ",":
                raise self.error("only zero or one parameter is supported")
        self.expect(")")
        self.fn_name = name
        self.param = param
        self.locals = []
        self.code = []
        self.loop_stack = []
        if param is not None:
            self.add_local(param)
        self.expect("{")
        while self.cur.kind != "}":
            if self.cur.kind == K.EOF:
                raise self.error("unterminated function")
            self.parse_statement()
        self.expect("}")
        self.functions.append(Function(name, param, self.locals.copy(), self.code.copy()))

    def parse_statement(self) -> None:
        if self.cur.kind == K.RETURN:
            self.advance(); self.parse_expr(); self.expect(";"); self.emit(Op.RET); return
        if self.cur.kind == K.INT:
            self.advance()
            name = self.expect(K.IDENT).text
            idx = self.add_local(name)
            if self.cur.kind == "=":
                self.advance(); self.parse_expr()
            else:
                self.emit(Op.CONST, 0)
            self.expect(";"); self.emit(Op.STORE, idx); return
        if self.cur.kind == K.IF:
            self.advance(); self.expect("("); self.parse_expr(); self.expect(")")
            cid = self.next_control_id; self.next_control_id += 1
            begin = self.emit(Op.IF_BEGIN, cid, 0)
            self.parse_statement()
            if self.cur.kind == K.ELSE:
                self.code[begin].b = 1
                self.emit(Op.ELSE, cid)
                self.advance(); self.parse_statement()
            self.emit(Op.IF_END, cid, self.code[begin].b)
            return
        if self.cur.kind == K.WHILE:
            self.advance()
            cid = self.next_control_id; self.next_control_id += 1
            self.emit(Op.WHILE_BEGIN, cid)
            self.expect("("); self.parse_expr(); self.expect(")")
            self.emit(Op.WHILE_TEST, cid)
            self.loop_stack.append(cid)
            self.parse_statement()
            self.loop_stack.pop()
            self.emit(Op.WHILE_END, cid)
            return
        if self.cur.kind == K.BREAK:
            if not self.loop_stack:
                raise self.error("break outside while")
            self.advance(); self.expect(";"); self.emit(Op.BREAK, self.loop_stack[-1]); return
        if self.cur.kind == "{":
            self.advance()
            while self.cur.kind != "}":
                self.parse_statement()
            self.expect("}")
            return
        if self.cur.kind == K.IDENT and self.peek().kind == "=":
            name = self.cur.text
            self.advance(); self.expect("=")
            self.parse_expr(); self.expect(";")
            self.emit(Op.STORE, self.local_index(name)); return
        self.parse_expr(); self.expect(";"); self.emit(Op.DROP)

    def parse_expr(self) -> None:
        self.parse_equality()

    def parse_equality(self) -> None:
        self.parse_relational()
        while self.cur.kind in (K.EQ, K.NE):
            op = self.cur.kind; self.advance(); self.parse_relational()
            self.emit(Op.EQ if op == K.EQ else Op.NE)

    def parse_relational(self) -> None:
        self.parse_add()
        while self.cur.kind in ("<", ">", K.LE, K.GE):
            op = self.cur.kind; self.advance(); self.parse_add()
            self.emit({"<": Op.LT, ">": Op.GT, K.LE: Op.LE, K.GE: Op.GE}[op])

    def parse_add(self) -> None:
        self.parse_mul()
        while self.cur.kind in ("+", "-"):
            op = self.cur.kind; self.advance(); self.parse_mul()
            self.emit(Op.ADD if op == "+" else Op.SUB)

    def parse_mul(self) -> None:
        self.parse_unary()
        while self.cur.kind in ("*", "/", "%"):
            op = self.cur.kind; self.advance(); self.parse_unary()
            self.emit({"*": Op.MUL, "/": Op.DIV, "%": Op.MOD}[op])

    def parse_unary(self) -> None:
        if self.cur.kind == "-":
            self.advance(); self.parse_unary(); self.emit(Op.NEG); return
        if self.cur.kind == "!":
            self.advance(); self.parse_unary(); self.emit(Op.NOT); return
        self.parse_primary()

    def parse_primary(self) -> None:
        if self.cur.kind == K.NUMBER:
            self.emit(Op.CONST, self.cur.value); self.advance(); return
        if self.cur.kind == K.IDENT:
            name = self.cur.text
            if self.peek().kind == "(":
                self.advance(); self.expect("(")
                argc = 0
                if self.cur.kind != ")":
                    self.parse_expr(); argc = 1
                    if self.cur.kind == ",":
                        raise self.error("only zero or one call argument is supported")
                self.expect(")")
                self.emit(Op.CALL, argc, text=name)
                return
            self.emit(Op.LOAD, self.local_index(name)); self.advance(); return
        if self.cur.kind == "(":
            self.advance(); self.parse_expr(); self.expect(")"); return
        raise self.error("expected expression")


class NasmEmitter:
    def __init__(self):
        self.out: list[str] = ["bits 64", "default rel", "section .text"]

    def emit_program(self, funcs: list[Function]) -> str:
        for fn in funcs:
            self.emit_function(fn)
        return "\n".join(self.out) + "\n"

    def emit_function(self, fn: Function) -> None:
        o = self.out
        o += ["", f"global {fn.name}", f"{fn.name}:", "    push rbp", "    mov rbp, rsp"]
        frame = ((len(fn.locals) * 4 + 15) // 16) * 16
        if frame:
            o.append(f"    sub rsp, {frame}")
        if fn.param is not None:
            o.append("    mov dword [rbp-4], ecx")
        depth = 0
        for ins in fn.code:
            op = ins.op
            if op == Op.CONST:
                o += [f"    mov eax, {ins.a}", "    push rax"]; depth += 1
            elif op == Op.LOAD:
                o += [f"    mov eax, dword [rbp-{(ins.a+1)*4}]", "    push rax"]; depth += 1
            elif op == Op.STORE:
                o += ["    pop rax", f"    mov dword [rbp-{(ins.a+1)*4}], eax"]; depth -= 1
            elif op in (Op.ADD, Op.SUB, Op.MUL, Op.DIV, Op.MOD):
                o += ["    pop r10", "    pop rax"]; depth -= 2
                if op == Op.ADD: o.append("    add eax, r10d")
                elif op == Op.SUB: o.append("    sub eax, r10d")
                elif op == Op.MUL: o.append("    imul eax, r10d")
                else:
                    o += ["    cdq", "    idiv r10d"]
                    if op == Op.MOD: o.append("    mov eax, edx")
                o.append("    push rax"); depth += 1
            elif op == Op.NEG:
                o += ["    pop rax", "    neg eax", "    push rax"]
            elif op == Op.NOT:
                o += ["    pop rax", "    test eax, eax", "    sete al", "    movzx eax, al", "    push rax"]
            elif op in (Op.EQ, Op.NE, Op.LT, Op.LE, Op.GT, Op.GE):
                cc = {Op.EQ:"e", Op.NE:"ne", Op.LT:"l", Op.LE:"le", Op.GT:"g", Op.GE:"ge"}[op]
                o += ["    pop r10", "    pop rax", "    cmp eax, r10d", f"    set{cc} al", "    movzx eax, al", "    push rax"]
                depth -= 1
            elif op == Op.CALL:
                if ins.a == 1:
                    o.append("    pop rcx"); depth -= 1
                shadow = 32 if depth % 2 == 0 else 40
                o += [f"    sub rsp, {shadow}", f"    call {ins.text}", f"    add rsp, {shadow}", "    push rax"]
                depth += 1
            elif op == Op.DROP:
                o.append("    add rsp, 8"); depth -= 1
            elif op == Op.RET:
                o += ["    pop rax", f"    jmp .L_{fn.name}_return"]; depth -= 1
            elif op == Op.IF_BEGIN:
                o += ["    pop rax", "    test eax, eax", f"    jz .L_{fn.name}_else_{ins.a}"]; depth -= 1
            elif op == Op.ELSE:
                o += [f"    jmp .L_{fn.name}_ifend_{ins.a}", f".L_{fn.name}_else_{ins.a}:"]
            elif op == Op.IF_END:
                label = "ifend" if ins.b else "else"
                o.append(f".L_{fn.name}_{label}_{ins.a}:")
            elif op == Op.WHILE_BEGIN:
                o.append(f".L_{fn.name}_loop_{ins.a}:")
            elif op == Op.WHILE_TEST:
                o += ["    pop rax", "    test eax, eax", f"    jz .L_{fn.name}_break_{ins.a}"]; depth -= 1
            elif op == Op.WHILE_END:
                o += [f"    jmp .L_{fn.name}_loop_{ins.a}", f".L_{fn.name}_break_{ins.a}:"]
            elif op == Op.BREAK:
                o.append(f"    jmp .L_{fn.name}_break_{ins.a}")
        if depth != 0:
            raise CompileError(f"internal x64 stack imbalance in {fn.name}: {depth}")
        o += ["    xor eax, eax", f".L_{fn.name}_return:", "    mov rsp, rbp", "    pop rbp", "    ret"]


class WatEmitter:
    def __init__(self):
        self.out = ["(module"]
        self.indent = 1
        self.loop_stack: list[int] = []

    def line(self, s: str, delta_before: int = 0, delta_after: int = 0) -> None:
        self.indent += delta_before
        self.out.append("  " * self.indent + s)
        self.indent += delta_after

    def emit_program(self, funcs: list[Function]) -> str:
        for fn in funcs:
            self.emit_function(fn)
        self.out.append(")")
        return "\n".join(self.out) + "\n"

    def emit_function(self, fn: Function) -> None:
        export = ' (export "main")' if fn.name == "main" else ""
        param = f" (param ${fn.param} i32)" if fn.param else ""
        self.line(f"(func ${fn.name}{export}{param} (result i32)", delta_after=1)
        start = 1 if fn.param else 0
        for name in fn.locals[start:]:
            self.line(f"(local ${name} i32)")
        for ins in fn.code:
            op = ins.op
            if op == Op.CONST: self.line(f"i32.const {ins.a}")
            elif op == Op.LOAD: self.line(f"local.get ${fn.locals[ins.a]}")
            elif op == Op.STORE: self.line(f"local.set ${fn.locals[ins.a]}")
            elif op == Op.ADD: self.line("i32.add")
            elif op == Op.SUB: self.line("i32.sub")
            elif op == Op.MUL: self.line("i32.mul")
            elif op == Op.DIV: self.line("i32.div_s")
            elif op == Op.MOD: self.line("i32.rem_s")
            elif op == Op.NEG: self.line("i32.const -1"); self.line("i32.mul")
            elif op == Op.NOT: self.line("i32.eqz")
            elif op == Op.EQ: self.line("i32.eq")
            elif op == Op.NE: self.line("i32.ne")
            elif op == Op.LT: self.line("i32.lt_s")
            elif op == Op.LE: self.line("i32.le_s")
            elif op == Op.GT: self.line("i32.gt_s")
            elif op == Op.GE: self.line("i32.ge_s")
            elif op == Op.CALL: self.line(f"call ${ins.text}")
            elif op == Op.DROP: self.line("drop")
            elif op == Op.RET: self.line("return")
            elif op == Op.IF_BEGIN: self.line("if", delta_after=1)
            elif op == Op.ELSE: self.line("else", delta_before=-1, delta_after=1)
            elif op == Op.IF_END: self.line("end", delta_before=-1)
            elif op == Op.WHILE_BEGIN:
                self.line(f"block $break{ins.a}", delta_after=1)
                self.line(f"loop $loop{ins.a}", delta_after=1)
                self.loop_stack.append(ins.a)
            elif op == Op.WHILE_TEST:
                self.line("i32.eqz"); self.line(f"br_if $break{ins.a}")
            elif op == Op.WHILE_END:
                self.line(f"br $loop{ins.a}")
                self.line("end", delta_before=-1)
                self.line("end", delta_before=-1)
                self.loop_stack.pop()
            elif op == Op.BREAK: self.line(f"br $break{ins.a}")
        self.line("i32.const 0")
        self.line(")", delta_before=-1)


class MirInterpreter:
    def __init__(self, funcs: list[Function]):
        self.funcs = {f.name: f for f in funcs}

    def call(self, name: str, arg: int | None = None) -> int:
        fn = self.funcs[name]
        locals_ = [0] * len(fn.locals)
        if fn.param is not None:
            if arg is None: raise CompileError(f"missing argument for {name}")
            locals_[0] = self.i32(arg)
        stack: list[int] = []
        labels = self._maps(fn)
        pc = 0
        while pc < len(fn.code):
            ins = fn.code[pc]; op = ins.op
            if op == Op.CONST: stack.append(self.i32(ins.a))
            elif op == Op.LOAD: stack.append(locals_[ins.a])
            elif op == Op.STORE: locals_[ins.a] = self.i32(stack.pop())
            elif op in (Op.ADD, Op.SUB, Op.MUL, Op.DIV, Op.MOD, Op.EQ, Op.NE, Op.LT, Op.LE, Op.GT, Op.GE):
                b, a = stack.pop(), stack.pop()
                if op == Op.ADD: r = a + b
                elif op == Op.SUB: r = a - b
                elif op == Op.MUL: r = a * b
                elif op == Op.DIV: r = int(a / b)
                elif op == Op.MOD: r = a - int(a / b) * b
                elif op == Op.EQ: r = int(a == b)
                elif op == Op.NE: r = int(a != b)
                elif op == Op.LT: r = int(a < b)
                elif op == Op.LE: r = int(a <= b)
                elif op == Op.GT: r = int(a > b)
                else: r = int(a >= b)
                stack.append(self.i32(r))
            elif op == Op.NEG: stack.append(self.i32(-stack.pop()))
            elif op == Op.NOT: stack.append(int(stack.pop() == 0))
            elif op == Op.CALL:
                call_arg = stack.pop() if ins.a else None
                stack.append(self.call(ins.text, call_arg))
            elif op == Op.DROP: stack.pop()
            elif op == Op.RET: return self.i32(stack.pop())
            elif op == Op.IF_BEGIN:
                if stack.pop() == 0:
                    pc = labels[("else" if ins.b else "ifend", ins.a)]
            elif op == Op.ELSE: pc = labels[("ifend", ins.a)]
            elif op == Op.WHILE_TEST:
                if stack.pop() == 0: pc = labels[("while_end", ins.a)]
            elif op == Op.WHILE_END: pc = labels[("while_begin", ins.a)]
            elif op == Op.BREAK: pc = labels[("while_end", ins.a)]
            pc += 1
        return 0

    @staticmethod
    def i32(n: int) -> int:
        n &= 0xFFFFFFFF
        return n - 0x100000000 if n & 0x80000000 else n

    @staticmethod
    def _maps(fn: Function) -> dict[tuple[str, int], int]:
        m: dict[tuple[str, int], int] = {}
        for i, ins in enumerate(fn.code):
            if ins.op == Op.ELSE: m[("else", ins.a)] = i
            elif ins.op == Op.IF_END: m[("ifend", ins.a)] = i
            elif ins.op == Op.WHILE_BEGIN: m[("while_begin", ins.a)] = i
            elif ins.op == Op.WHILE_END: m[("while_end", ins.a)] = i
        return m


def compile_source(source: str) -> tuple[list[Function], str, str]:
    funcs = Parser(source).parse()
    return funcs, NasmEmitter().emit_program(funcs), WatEmitter().emit_program(funcs)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("--asm", type=Path, default=Path("build/program.asm"))
    ap.add_argument("--wat", type=Path, default=Path("build/program.wat"))
    ap.add_argument("--run-mir", action="store_true")
    args = ap.parse_args()
    try:
        funcs, asm, wat = compile_source(args.source.read_text(encoding="utf-8"))
        args.asm.parent.mkdir(parents=True, exist_ok=True)
        args.wat.parent.mkdir(parents=True, exist_ok=True)
        args.asm.write_text(asm, encoding="utf-8")
        args.wat.write_text(wat, encoding="utf-8")
        if args.run_mir:
            print(MirInterpreter(funcs).call("main"))
        return 0
    except CompileError as exc:
        print(f"uxotcc: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
