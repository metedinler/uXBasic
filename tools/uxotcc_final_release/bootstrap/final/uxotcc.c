/*
 * UXOTCC final bootstrap source (UX-C2)
 *
 * This file intentionally uses a small self-hosting C subset:
 *   int functions and prototypes, 0..4 parameters, local int variables,
 *   global int scalars and fixed int arrays, array indexing and assignment,
 *   return, if/else, while, break, calls, recursion, integer arithmetic
 *   and comparisons.
 *
 * Lexer, name pool, per-function MIR and Win64/host-x64/WAT emitters live
 * here.  bootstrap/platform/uxotcc_platform.c is only the file/console
 * bridge and a fixed output-fragment dictionary.
 */

int uxp_init();
int uxp_source_len();
int uxp_source_byte(int index);
int uxp_putc(int target, int value);
int uxp_puti(int target, int value);
int uxp_putfrag(int target, int fragment);
int uxp_finish(int status);
int uxp_report(int code, int line, int column);

int parse_expression();
int parse_statement();

int source_length;
int source_pos;
int source_line;
int source_col;

int tok_kind;
int tok_value;
int tok_name;
int tok_line;
int tok_col;

int peek_ready;
int peek_kind_value;
int peek_value_value;
int peek_name_value;
int peek_line_value;
int peek_col_value;

int raw_kind;
int raw_value;
int raw_name;
int raw_line;
int raw_col;

int name_data[65536];
int name_start[1024];
int name_length[1024];
int name_count;
int name_data_count;

int mir_op[16384];
int mir_a[16384];
int mir_b[16384];
int mir_text[16384];
int mir_count;

int local_name[256];
int local_count;
int parameter_count;
int function_name;

int global_name[256];
int global_size[256];
int global_offset[256];
int global_count;
int global_bytes;

int extern_name[64];
int extern_arity[64];
int extern_count;

int temporary_param[4];
int temporary_param_count;

int loop_stack[64];
int loop_depth;
int next_control_id;
int function_count;
int found_main;
int failed;
int outputs_started;

int fail(int code) {
    if (failed == 0) {
        failed = 1;
        uxp_report(code, tok_line, tok_col);
    }
    return -1;
}

int char_at(int position) {
    if (position < 0) {
        return 0;
    }
    if (position >= source_length) {
        return 0;
    }
    return uxp_source_byte(position);
}

int current_char() {
    return char_at(source_pos);
}

int next_char() {
    return char_at(source_pos + 1);
}

int advance_char() {
    int value;
    value = current_char();
    if (value == 0) {
        return 0;
    }
    source_pos = source_pos + 1;
    if (value == 10) {
        source_line = source_line + 1;
        source_col = 1;
    } else {
        source_col = source_col + 1;
    }
    return value;
}

int is_digit(int value) {
    if (value < 48) {
        return 0;
    }
    if (value > 57) {
        return 0;
    }
    return 1;
}

int is_alpha(int value) {
    if (value >= 97) {
        if (value <= 122) {
            return 1;
        }
    }
    if (value >= 65) {
        if (value <= 90) {
            return 1;
        }
    }
    if (value == 95) {
        return 1;
    }
    return 0;
}

int name_char(int name, int index) {
    return name_data[name_start[name] + index];
}

int same_source_name(int name, int start, int length) {
    int index;
    if (name_length[name] != length) {
        return 0;
    }
    index = 0;
    while (index < length) {
        if (name_char(name, index) != char_at(start + index)) {
            return 0;
        }
        index = index + 1;
    }
    return 1;
}

int intern_range(int start, int length) {
    int index;
    int data_index;
    if (length <= 0) {
        return fail(9001);
    }
    if (length >= 64) {
        return fail(9002);
    }
    index = 1;
    while (index < name_count) {
        if (same_source_name(index, start, length) != 0) {
            return index;
        }
        index = index + 1;
    }
    if (name_count >= 1024) {
        return fail(9003);
    }
    if (name_data_count + length >= 65536) {
        return fail(9004);
    }
    name_start[name_count] = name_data_count;
    name_length[name_count] = length;
    data_index = 0;
    while (data_index < length) {
        name_data[name_data_count] = char_at(start + data_index);
        name_data_count = name_data_count + 1;
        data_index = data_index + 1;
    }
    index = name_count;
    name_count = name_count + 1;
    return index;
}

int keyword_kind(int name) {
    int length;
    length = name_length[name];
    if (length == 3) {
        if (name_char(name, 0) == 105) {
            if (name_char(name, 1) == 110) {
                if (name_char(name, 2) == 116) {
                    return 258;
                }
            }
        }
    }
    if (length == 6) {
        if (name_char(name, 0) == 114) {
            if (name_char(name, 1) == 101) {
                if (name_char(name, 2) == 116) {
                    if (name_char(name, 3) == 117) {
                        if (name_char(name, 4) == 114) {
                            if (name_char(name, 5) == 110) {
                                return 259;
                            }
                        }
                    }
                }
            }
        }
    }
    if (length == 2) {
        if (name_char(name, 0) == 105) {
            if (name_char(name, 1) == 102) {
                return 260;
            }
        }
    }
    if (length == 4) {
        if (name_char(name, 0) == 101) {
            if (name_char(name, 1) == 108) {
                if (name_char(name, 2) == 115) {
                    if (name_char(name, 3) == 101) {
                        return 261;
                    }
                }
            }
        }
    }
    if (length == 5) {
        if (name_char(name, 0) == 119) {
            if (name_char(name, 1) == 104) {
                if (name_char(name, 2) == 105) {
                    if (name_char(name, 3) == 108) {
                        if (name_char(name, 4) == 101) {
                            return 262;
                        }
                    }
                }
            }
        }
        if (name_char(name, 0) == 98) {
            if (name_char(name, 1) == 114) {
                if (name_char(name, 2) == 101) {
                    if (name_char(name, 3) == 97) {
                        if (name_char(name, 4) == 107) {
                            return 263;
                        }
                    }
                }
            }
        }
    }
    return 256;
}

int skip_space_comments() {
    int value;
    int spacing;
    while (1) {
        spacing = 1;
        while (spacing != 0) {
            spacing = 0;
            value = current_char();
            if (value == 32) {
                advance_char();
                spacing = 1;
            } else {
                if (value == 9) {
                    advance_char();
                    spacing = 1;
                } else {
                    if (value == 13) {
                        advance_char();
                        spacing = 1;
                    } else {
                        if (value == 10) {
                            advance_char();
                            spacing = 1;
                        }
                    }
                }
            }
        }
        if (current_char() == 47) {
            if (next_char() == 47) {
                while (current_char() != 0) {
                    if (current_char() == 10) {
                        break;
                    }
                    advance_char();
                }
            } else {
                if (next_char() == 42) {
                    advance_char();
                    advance_char();
                    while (current_char() != 0) {
                        if (current_char() == 42) {
                            if (next_char() == 47) {
                                break;
                            }
                        }
                        advance_char();
                    }
                    if (current_char() == 0) {
                        return fail(9005);
                    }
                    advance_char();
                    advance_char();
                } else {
                    return 0;
                }
            }
        } else {
            return 0;
        }
    }
    return 0;
}

int lex_raw() {
    int value;
    int start;
    int name;
    raw_line = source_line;
    raw_col = source_col;
    raw_value = 0;
    raw_name = 0;
    skip_space_comments();
    raw_line = source_line;
    raw_col = source_col;
    value = current_char();
    if (value == 0) {
        raw_kind = 0;
        return 0;
    }
    if (is_alpha(value) != 0) {
        start = source_pos;
        while (is_alpha(current_char()) != 0) {
            advance_char();
        }
        while (is_digit(current_char()) != 0) {
            advance_char();
            while (is_alpha(current_char()) != 0) {
                advance_char();
            }
        }
        name = intern_range(start, source_pos - start);
        raw_name = name;
        raw_kind = keyword_kind(name);
        return raw_kind;
    }
    if (is_digit(value) != 0) {
        raw_value = 0;
        while (is_digit(current_char()) != 0) {
            raw_value = raw_value * 10 + current_char() - 48;
            advance_char();
        }
        raw_kind = 257;
        return raw_kind;
    }
    if (value == 61) {
        if (next_char() == 61) {
            advance_char();
            advance_char();
            raw_kind = 264;
            return raw_kind;
        }
    }
    if (value == 33) {
        if (next_char() == 61) {
            advance_char();
            advance_char();
            raw_kind = 265;
            return raw_kind;
        }
    }
    if (value == 60) {
        if (next_char() == 61) {
            advance_char();
            advance_char();
            raw_kind = 266;
            return raw_kind;
        }
    }
    if (value == 62) {
        if (next_char() == 61) {
            advance_char();
            advance_char();
            raw_kind = 267;
            return raw_kind;
        }
    }
    if (value == 43) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 45) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 42) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 47) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 37) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 40) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 41) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 123) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 125) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 91) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 93) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 59) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 44) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 61) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 60) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 62) {
        advance_char();
        raw_kind = value;
        return value;
    }
    if (value == 33) {
        advance_char();
        raw_kind = value;
        return value;
    }
    advance_char();
    return fail(9006);
}

int copy_raw_current() {
    tok_kind = raw_kind;
    tok_value = raw_value;
    tok_name = raw_name;
    tok_line = raw_line;
    tok_col = raw_col;
    return tok_kind;
}

int advance_token() {
    if (peek_ready != 0) {
        tok_kind = peek_kind_value;
        tok_value = peek_value_value;
        tok_name = peek_name_value;
        tok_line = peek_line_value;
        tok_col = peek_col_value;
        peek_ready = 0;
        return tok_kind;
    }
    lex_raw();
    return copy_raw_current();
}

int peek_token() {
    if (peek_ready == 0) {
        lex_raw();
        peek_kind_value = raw_kind;
        peek_value_value = raw_value;
        peek_name_value = raw_name;
        peek_line_value = raw_line;
        peek_col_value = raw_col;
        peek_ready = 1;
    }
    return peek_kind_value;
}

int expect(int kind) {
    if (tok_kind != kind) {
        return fail(9100 + kind);
    }
    advance_token();
    return 0;
}

int is_main_name(int name) {
    if (name_length[name] != 4) {
        return 0;
    }
    if (name_char(name, 0) != 109) {
        return 0;
    }
    if (name_char(name, 1) != 97) {
        return 0;
    }
    if (name_char(name, 2) != 105) {
        return 0;
    }
    if (name_char(name, 3) != 110) {
        return 0;
    }
    return 1;
}

int find_global(int name) {
    int index;
    index = 0;
    while (index < global_count) {
        if (global_name[index] == name) {
            return index;
        }
        index = index + 1;
    }
    return -1;
}

int add_global(int name, int size) {
    int index;
    if (outputs_started != 0) {
        return fail(9201);
    }
    if (size <= 0) {
        return fail(9202);
    }
    if (find_global(name) >= 0) {
        return fail(9203);
    }
    if (global_count >= 256) {
        return fail(9204);
    }
    index = global_count;
    global_name[index] = name;
    global_size[index] = size;
    global_offset[index] = global_bytes;
    global_bytes = global_bytes + size * 4;
    global_count = global_count + 1;
    return index;
}

int find_extern(int name) {
    int index;
    index = 0;
    while (index < extern_count) {
        if (extern_name[index] == name) {
            return index;
        }
        index = index + 1;
    }
    return -1;
}

int add_extern(int name, int arity) {
    int index;
    if (outputs_started != 0) {
        return fail(9210);
    }
    index = find_extern(name);
    if (index >= 0) {
        if (extern_arity[index] != arity) {
            return fail(9211);
        }
        return index;
    }
    if (extern_count >= 64) {
        return fail(9212);
    }
    index = extern_count;
    extern_name[index] = name;
    extern_arity[index] = arity;
    extern_count = extern_count + 1;
    return index;
}

int find_local(int name) {
    int index;
    index = 0;
    while (index < local_count) {
        if (local_name[index] == name) {
            return index;
        }
        index = index + 1;
    }
    return -1;
}

int add_local(int name) {
    int index;
    if (find_local(name) >= 0) {
        return fail(9220);
    }
    if (local_count >= 256) {
        return fail(9221);
    }
    index = local_count;
    local_name[index] = name;
    local_count = local_count + 1;
    return index;
}

int emit_mir(int op, int a, int b, int text) {
    int index;
    if (mir_count >= 16384) {
        return fail(9230);
    }
    index = mir_count;
    mir_op[index] = op;
    mir_a[index] = a;
    mir_b[index] = b;
    mir_text[index] = text;
    mir_count = mir_count + 1;
    return index;
}

int patch_mir_b(int index, int value) {
    if (index < 0) {
        return fail(9231);
    }
    if (index >= mir_count) {
        return fail(9232);
    }
    mir_b[index] = value;
    return value;
}

int new_control() {
    int result;
    result = next_control_id;
    next_control_id = next_control_id + 1;
    return result;
}

int output_char(int target, int value) {
    return uxp_putc(target, value);
}

int output_fragment(int target, int fragment) {
    return uxp_putfrag(target, fragment);
}

int output_integer(int target, int value) {
    return uxp_puti(target, value);
}

int output_name(int target, int name) {
    int index;
    index = 0;
    while (index < name_length[name]) {
        output_char(target, name_char(name, index));
        index = index + 1;
    }
    return 0;
}

int output_newline(int target) {
    return output_char(target, 10);
}

int output_indent(int target, int count) {
    int index;
    index = 0;
    while (index < count) {
        output_char(target, 32);
        output_char(target, 32);
        index = index + 1;
    }
    return 0;
}

int line_fragment(int target, int fragment) {
    output_fragment(target, fragment);
    return output_newline(target);
}

int put_condition(int target, int op) {
    if (op == 11) {
        output_char(target, 101);
        return 0;
    }
    if (op == 12) {
        output_char(target, 110);
        output_char(target, 101);
        return 0;
    }
    if (op == 13) {
        output_char(target, 108);
        return 0;
    }
    if (op == 14) {
        output_char(target, 108);
        output_char(target, 101);
        return 0;
    }
    if (op == 15) {
        output_char(target, 103);
        return 0;
    }
    output_char(target, 103);
    output_char(target, 101);
    return 0;
}

int begin_outputs() {
    int index;
    if (outputs_started != 0) {
        return 0;
    }
    outputs_started = 1;

    line_fragment(1, 1);
    line_fragment(1, 2);
    index = 0;
    while (index < extern_count) {
        output_fragment(1, 3);
        output_name(1, extern_name[index]);
        output_newline(1);
        index = index + 1;
    }
    line_fragment(1, 4);
    index = 0;
    while (index < global_count) {
        output_name(1, global_name[index]);
        output_fragment(1, 5);
        output_integer(1, global_size[index]);
        output_newline(1);
        index = index + 1;
    }
    line_fragment(1, 6);

    line_fragment(2, 64);
    index = 0;
    while (index < extern_count) {
        output_fragment(2, 65);
        output_name(2, extern_name[index]);
        output_newline(2);
        index = index + 1;
    }
    line_fragment(2, 66);
    line_fragment(2, 67);
    index = 0;
    while (index < global_count) {
        output_name(2, global_name[index]);
        output_fragment(2, 68);
        output_integer(2, global_size[index] * 4);
        output_newline(2);
        index = index + 1;
    }
    line_fragment(2, 69);

    line_fragment(3, 82);
    index = 0;
    while (index < extern_count) {
        output_indent(3, 1);
        output_fragment(3, 83);
        output_name(3, extern_name[index]);
        output_fragment(3, 84);
        output_name(3, extern_name[index]);
        temporary_param_count = 0;
        while (temporary_param_count < extern_arity[index]) {
            output_fragment(3, 85);
            temporary_param_count = temporary_param_count + 1;
        }
        output_fragment(3, 86);
        output_newline(3);
        index = index + 1;
    }
    output_indent(3, 1);
    output_fragment(3, 87);
    output_newline(3);
    return 0;
}

int local_offset(int index) {
    return (index + 1) * 4;
}

int round_frame(int bytes) {
    if (bytes <= 0) {
        return 0;
    }
    return ((bytes + 15) / 16) * 16;
}

int emit_win_function() {
    int index;
    int op;
    int frame;
    int depth;
    int argc;
    frame = round_frame(local_count * 4);
    depth = 0;
    output_newline(1);
    output_fragment(1, 7);
    output_name(1, function_name);
    output_newline(1);
    output_name(1, function_name);
    output_fragment(1, 8);
    output_newline(1);
    line_fragment(1, 9);
    line_fragment(1, 10);
    if (frame > 0) {
        output_fragment(1, 11);
        output_integer(1, frame);
        output_newline(1);
    }
    index = 0;
    while (index < parameter_count) {
        output_fragment(1, 12);
        output_integer(1, local_offset(index));
        if (index == 0) {
            output_fragment(1, 13);
        } else {
            if (index == 1) {
                output_fragment(1, 14);
            } else {
                if (index == 2) {
                    output_fragment(1, 15);
                } else {
                    output_fragment(1, 16);
                }
            }
        }
        output_newline(1);
        index = index + 1;
    }
    index = 0;
    while (index < mir_count) {
        op = mir_op[index];
        if (op == 1) {
            output_fragment(1, 17);
            output_integer(1, mir_a[index]);
            output_newline(1);
            line_fragment(1, 18);
            depth = depth + 1;
        } else {
            if (op == 2) {
                output_fragment(1, 19);
                output_integer(1, local_offset(mir_a[index]));
                output_fragment(1, 20);
                output_newline(1);
                line_fragment(1, 18);
                depth = depth + 1;
            } else {
                if (op == 3) {
                    line_fragment(1, 21);
                    output_fragment(1, 22);
                    output_integer(1, local_offset(mir_a[index]));
                    output_fragment(1, 23);
                    output_newline(1);
                    depth = depth - 1;
                } else {
                    if (op >= 4) {
                        if (op <= 8) {
                            line_fragment(1, 24);
                            line_fragment(1, 21);
                            depth = depth - 2;
                            if (op == 4) {
                                line_fragment(1, 25);
                            } else {
                                if (op == 5) {
                                    line_fragment(1, 26);
                                } else {
                                    if (op == 6) {
                                        line_fragment(1, 27);
                                    } else {
                                        line_fragment(1, 28);
                                        line_fragment(1, 29);
                                        if (op == 8) {
                                            line_fragment(1, 30);
                                        }
                                    }
                                }
                            }
                            line_fragment(1, 18);
                            depth = depth + 1;
                        } else {
                            if (op == 9) {
                                line_fragment(1, 21);
                                line_fragment(1, 31);
                                line_fragment(1, 18);
                            } else {
                                if (op == 10) {
                                    line_fragment(1, 21);
                                    line_fragment(1, 32);
                                    line_fragment(1, 33);
                                    line_fragment(1, 34);
                                    line_fragment(1, 18);
                                } else {
                                    if (op >= 11) {
                                        if (op <= 16) {
                                            line_fragment(1, 24);
                                            line_fragment(1, 21);
                                            line_fragment(1, 35);
                                            output_fragment(1, 36);
                                            put_condition(1, op);
                                            output_fragment(1, 37);
                                            output_newline(1);
                                            line_fragment(1, 34);
                                            line_fragment(1, 18);
                                            depth = depth - 1;
                                        } else {
                                            if (op == 17) {
                                                argc = mir_a[index];
                                                if (argc >= 4) {
                                                    line_fragment(1, 38);
                                                    depth = depth - 1;
                                                }
                                                if (argc >= 3) {
                                                    line_fragment(1, 39);
                                                    depth = depth - 1;
                                                }
                                                if (argc >= 2) {
                                                    line_fragment(1, 40);
                                                    depth = depth - 1;
                                                }
                                                if (argc >= 1) {
                                                    line_fragment(1, 41);
                                                    depth = depth - 1;
                                                }
                                                if (depth % 2 == 0) {
                                                    line_fragment(1, 131);
                                                } else {
                                                    line_fragment(1, 132);
                                                }
                                                output_fragment(1, 42);
                                                output_name(1, mir_text[index]);
                                                output_newline(1);
                                                if (depth % 2 == 0) {
                                                    line_fragment(1, 133);
                                                } else {
                                                    line_fragment(1, 134);
                                                }
                                                line_fragment(1, 18);
                                                depth = depth + 1;
                                            } else {
                                                if (op == 18) {
                                                    line_fragment(1, 44);
                                                    depth = depth - 1;
                                                } else {
                                                    if (op == 19) {
                                                        line_fragment(1, 21);
                                                        output_fragment(1, 45);
                                                        output_name(1, function_name);
                                                        output_fragment(1, 46);
                                                        output_newline(1);
                                                        depth = depth - 1;
                                                    } else {
                                                        if (op == 20) {
                                                            line_fragment(1, 21);
                                                            line_fragment(1, 32);
                                                            output_fragment(1, 47);
                                                            output_name(1, function_name);
                                                            output_fragment(1, 48);
                                                            output_integer(1, mir_a[index]);
                                                            output_newline(1);
                                                            depth = depth - 1;
                                                        } else {
                                                            if (op == 21) {
                                                                output_fragment(1, 45);
                                                                output_name(1, function_name);
                                                                output_fragment(1, 49);
                                                                output_integer(1, mir_a[index]);
                                                                output_newline(1);
                                                                output_fragment(1, 50);
                                                                output_name(1, function_name);
                                                                output_fragment(1, 48);
                                                                output_integer(1, mir_a[index]);
                                                                output_fragment(1, 8);
                                                                output_newline(1);
                                                            } else {
                                                                if (op == 22) {
                                                                    output_fragment(1, 50);
                                                                    output_name(1, function_name);
                                                                    if (mir_b[index] != 0) {
                                                                        output_fragment(1, 49);
                                                                    } else {
                                                                        output_fragment(1, 48);
                                                                    }
                                                                    output_integer(1, mir_a[index]);
                                                                    output_fragment(1, 8);
                                                                    output_newline(1);
                                                                } else {
                                                                    if (op == 23) {
                                                                        output_fragment(1, 50);
                                                                        output_name(1, function_name);
                                                                        output_fragment(1, 51);
                                                                        output_integer(1, mir_a[index]);
                                                                        output_fragment(1, 8);
                                                                        output_newline(1);
                                                                    } else {
                                                                        if (op == 24) {
                                                                            line_fragment(1, 21);
                                                                            line_fragment(1, 32);
                                                                            output_fragment(1, 47);
                                                                            output_name(1, function_name);
                                                                            output_fragment(1, 52);
                                                                            output_integer(1, mir_a[index]);
                                                                            output_newline(1);
                                                                            depth = depth - 1;
                                                                        } else {
                                                                            if (op == 25) {
                                                                                output_fragment(1, 45);
                                                                                output_name(1, function_name);
                                                                                output_fragment(1, 51);
                                                                                output_integer(1, mir_a[index]);
                                                                                output_newline(1);
                                                                                output_fragment(1, 50);
                                                                                output_name(1, function_name);
                                                                                output_fragment(1, 52);
                                                                                output_integer(1, mir_a[index]);
                                                                                output_fragment(1, 8);
                                                                                output_newline(1);
                                                                            } else {
                                                                                if (op == 26) {
                                                                                    output_fragment(1, 45);
                                                                                    output_name(1, function_name);
                                                                                    output_fragment(1, 52);
                                                                                    output_integer(1, mir_a[index]);
                                                                                    output_newline(1);
                                                                                } else {
                                                                                    if (op == 27) {
                                                                                        output_fragment(1, 59);
                                                                                        output_name(1, global_name[mir_a[index]]);
                                                                                        output_fragment(1, 58);
                                                                                        output_newline(1);
                                                                                        line_fragment(1, 18);
                                                                                        depth = depth + 1;
                                                                                    } else {
                                                                                        if (op == 28) {
                                                                                            line_fragment(1, 21);
                                                                                            output_fragment(1, 60);
                                                                                            output_name(1, global_name[mir_a[index]]);
                                                                                            output_fragment(1, 61);
                                                                                            output_newline(1);
                                                                                            depth = depth - 1;
                                                                                        } else {
                                                                                            if (op == 29) {
                                                                                                line_fragment(1, 41);
                                                                                                output_fragment(1, 57);
                                                                                                output_name(1, global_name[mir_a[index]]);
                                                                                                output_fragment(1, 58);
                                                                                                output_newline(1);
                                                                                                line_fragment(1, 62);
                                                                                                line_fragment(1, 18);
                                                                                            } else {
                                                                                                if (op == 30) {
                                                                                                    line_fragment(1, 21);
                                                                                                    line_fragment(1, 41);
                                                                                                    output_fragment(1, 57);
                                                                                                    output_name(1, global_name[mir_a[index]]);
                                                                                                    output_fragment(1, 58);
                                                                                                    output_newline(1);
                                                                                                    line_fragment(1, 63);
                                                                                                    depth = depth - 2;
                                                                                                }
                                                                                            }
                                                                                        }
                                                                                    }
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        index = index + 1;
    }
    if (depth != 0) {
        fail(9301);
    }
    line_fragment(1, 53);
    output_fragment(1, 50);
    output_name(1, function_name);
    output_fragment(1, 46);
    output_fragment(1, 8);
    output_newline(1);
    line_fragment(1, 54);
    line_fragment(1, 55);
    line_fragment(1, 56);
    return 0;
}

int emit_host_function() {
    int index;
    int op;
    int frame;
    int depth;
    int argc;
    frame = round_frame(local_count * 4);
    depth = 0;
    output_newline(2);
    output_fragment(2, 70);
    output_name(2, function_name);
    output_newline(2);
    output_fragment(2, 78);
    output_name(2, function_name);
    output_fragment(2, 79);
    output_newline(2);
    output_name(2, function_name);
    output_fragment(2, 8);
    output_newline(2);
    line_fragment(2, 9);
    line_fragment(2, 10);
    if (frame > 0) {
        output_fragment(2, 11);
        output_integer(2, frame);
        output_newline(2);
    }
    index = 0;
    while (index < parameter_count) {
        output_fragment(2, 72);
        output_integer(2, local_offset(index));
        output_fragment(2, 20);
        output_char(2, 44);
        output_char(2, 32);
        output_fragment(2, 135 + index);
        output_newline(2);
        index = index + 1;
    }
    index = 0;
    while (index < mir_count) {
        op = mir_op[index];
        if (op == 1) {
            output_fragment(2, 17);
            output_integer(2, mir_a[index]);
            output_newline(2);
            line_fragment(2, 18);
            depth = depth + 1;
        } else {
            if (op == 2) {
                output_fragment(2, 71);
                output_integer(2, local_offset(mir_a[index]));
                output_fragment(2, 20);
                output_newline(2);
                line_fragment(2, 18);
                depth = depth + 1;
            } else {
                if (op == 3) {
                    line_fragment(2, 21);
                    output_fragment(2, 72);
                    output_integer(2, local_offset(mir_a[index]));
                    output_fragment(2, 23);
                    output_newline(2);
                    depth = depth - 1;
                } else {
                    if (op >= 4) {
                        if (op <= 8) {
                            line_fragment(2, 24);
                            line_fragment(2, 21);
                            depth = depth - 2;
                            if (op == 4) {
                                line_fragment(2, 25);
                            } else {
                                if (op == 5) {
                                    line_fragment(2, 26);
                                } else {
                                    if (op == 6) {
                                        line_fragment(2, 27);
                                    } else {
                                        line_fragment(2, 28);
                                        line_fragment(2, 29);
                                        if (op == 8) {
                                            line_fragment(2, 30);
                                        }
                                    }
                                }
                            }
                            line_fragment(2, 18);
                            depth = depth + 1;
                        } else {
                            if (op == 9) {
                                line_fragment(2, 21);
                                line_fragment(2, 31);
                                line_fragment(2, 18);
                            } else {
                                if (op == 10) {
                                    line_fragment(2, 21);
                                    line_fragment(2, 32);
                                    line_fragment(2, 33);
                                    line_fragment(2, 34);
                                    line_fragment(2, 18);
                                } else {
                                    if (op >= 11) {
                                        if (op <= 16) {
                                            line_fragment(2, 24);
                                            line_fragment(2, 21);
                                            line_fragment(2, 35);
                                            output_fragment(2, 36);
                                            put_condition(2, op);
                                            output_fragment(2, 37);
                                            output_newline(2);
                                            line_fragment(2, 34);
                                            line_fragment(2, 18);
                                            depth = depth - 1;
                                        } else {
                                            if (op == 17) {
                                                argc = mir_a[index];
                                                if (argc >= 4) {
                                                    output_fragment(2, 153);
                                                    output_fragment(2, 146);
                                                    output_newline(2);
                                                    depth = depth - 1;
                                                }
                                                if (argc >= 3) {
                                                    output_fragment(2, 153);
                                                    output_fragment(2, 145);
                                                    output_newline(2);
                                                    depth = depth - 1;
                                                }
                                                if (argc >= 2) {
                                                    output_fragment(2, 153);
                                                    output_fragment(2, 144);
                                                    output_newline(2);
                                                    depth = depth - 1;
                                                }
                                                if (argc >= 1) {
                                                    output_fragment(2, 153);
                                                    output_fragment(2, 143);
                                                    output_newline(2);
                                                    depth = depth - 1;
                                                }
                                                if (depth % 2 != 0) {
                                                    line_fragment(2, 154);
                                                }
                                                line_fragment(2, 151);
                                                output_fragment(2, 42);
                                                output_name(2, mir_text[index]);
                                                output_newline(2);
                                                if (depth % 2 != 0) {
                                                    line_fragment(2, 44);
                                                }
                                                line_fragment(2, 18);
                                                depth = depth + 1;
                                            } else {
                                                if (op == 18) {
                                                    line_fragment(2, 44);
                                                    depth = depth - 1;
                                                } else {
                                                    if (op == 19) {
                                                        line_fragment(2, 21);
                                                        output_fragment(2, 45);
                                                        output_name(2, function_name);
                                                        output_fragment(2, 46);
                                                        output_newline(2);
                                                        depth = depth - 1;
                                                    } else {
                                                        if (op == 20) {
                                                            line_fragment(2, 21);
                                                            line_fragment(2, 32);
                                                            output_fragment(2, 47);
                                                            output_name(2, function_name);
                                                            output_fragment(2, 48);
                                                            output_integer(2, mir_a[index]);
                                                            output_newline(2);
                                                            depth = depth - 1;
                                                        } else {
                                                            if (op == 21) {
                                                                output_fragment(2, 45);
                                                                output_name(2, function_name);
                                                                output_fragment(2, 49);
                                                                output_integer(2, mir_a[index]);
                                                                output_newline(2);
                                                                output_fragment(2, 50);
                                                                output_name(2, function_name);
                                                                output_fragment(2, 48);
                                                                output_integer(2, mir_a[index]);
                                                                output_fragment(2, 8);
                                                                output_newline(2);
                                                            } else {
                                                                if (op == 22) {
                                                                    output_fragment(2, 50);
                                                                    output_name(2, function_name);
                                                                    if (mir_b[index] != 0) {
                                                                        output_fragment(2, 49);
                                                                    } else {
                                                                        output_fragment(2, 48);
                                                                    }
                                                                    output_integer(2, mir_a[index]);
                                                                    output_fragment(2, 8);
                                                                    output_newline(2);
                                                                } else {
                                                                    if (op == 23) {
                                                                        output_fragment(2, 50);
                                                                        output_name(2, function_name);
                                                                        output_fragment(2, 51);
                                                                        output_integer(2, mir_a[index]);
                                                                        output_fragment(2, 8);
                                                                        output_newline(2);
                                                                    } else {
                                                                        if (op == 24) {
                                                                            line_fragment(2, 21);
                                                                            line_fragment(2, 32);
                                                                            output_fragment(2, 47);
                                                                            output_name(2, function_name);
                                                                            output_fragment(2, 52);
                                                                            output_integer(2, mir_a[index]);
                                                                            output_newline(2);
                                                                            depth = depth - 1;
                                                                        } else {
                                                                            if (op == 25) {
                                                                                output_fragment(2, 45);
                                                                                output_name(2, function_name);
                                                                                output_fragment(2, 51);
                                                                                output_integer(2, mir_a[index]);
                                                                                output_newline(2);
                                                                                output_fragment(2, 50);
                                                                                output_name(2, function_name);
                                                                                output_fragment(2, 52);
                                                                                output_integer(2, mir_a[index]);
                                                                                output_fragment(2, 8);
                                                                                output_newline(2);
                                                                            } else {
                                                                                if (op == 26) {
                                                                                    output_fragment(2, 45);
                                                                                    output_name(2, function_name);
                                                                                    output_fragment(2, 52);
                                                                                    output_integer(2, mir_a[index]);
                                                                                    output_newline(2);
                                                                                } else {
                                                                                    if (op == 27) {
                                                                                        output_fragment(2, 74);
                                                                                        output_name(2, global_name[mir_a[index]]);
                                                                                        output_fragment(2, 58);
                                                                                        output_newline(2);
                                                                                        line_fragment(2, 18);
                                                                                        depth = depth + 1;
                                                                                    } else {
                                                                                        if (op == 28) {
                                                                                            line_fragment(2, 21);
                                                                                            output_fragment(2, 75);
                                                                                            output_name(2, global_name[mir_a[index]]);
                                                                                            output_fragment(2, 61);
                                                                                            output_newline(2);
                                                                                            depth = depth - 1;
                                                                                        } else {
                                                                                            if (op == 29) {
                                                                                                line_fragment(2, 41);
                                                                                                output_fragment(2, 73);
                                                                                                output_name(2, global_name[mir_a[index]]);
                                                                                                output_fragment(2, 58);
                                                                                                output_newline(2);
                                                                                                line_fragment(2, 76);
                                                                                                line_fragment(2, 18);
                                                                                            } else {
                                                                                                if (op == 30) {
                                                                                                    line_fragment(2, 21);
                                                                                                    line_fragment(2, 41);
                                                                                                    output_fragment(2, 73);
                                                                                                    output_name(2, global_name[mir_a[index]]);
                                                                                                    output_fragment(2, 58);
                                                                                                    output_newline(2);
                                                                                                    line_fragment(2, 77);
                                                                                                    depth = depth - 2;
                                                                                                }
                                                                                            }
                                                                                        }
                                                                                    }
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        index = index + 1;
    }
    if (depth != 0) {
        fail(9302);
    }
    line_fragment(2, 53);
    output_fragment(2, 50);
    output_name(2, function_name);
    output_fragment(2, 46);
    output_fragment(2, 8);
    output_newline(2);
    line_fragment(2, 54);
    line_fragment(2, 55);
    line_fragment(2, 56);
    output_fragment(2, 80);
    output_name(2, function_name);
    output_fragment(2, 81);
    output_name(2, function_name);
    output_newline(2);
    return 0;
}

int wat_line_fragment(int indent, int fragment) {
    output_indent(3, indent);
    output_fragment(3, fragment);
    return output_newline(3);
}

int wat_line_number(int indent, int fragment, int value) {
    output_indent(3, indent);
    output_fragment(3, fragment);
    output_integer(3, value);
    return output_newline(3);
}

int wat_line_name(int indent, int fragment, int name) {
    output_indent(3, indent);
    output_fragment(3, fragment);
    output_name(3, name);
    return output_newline(3);
}

int emit_wat_function() {
    int index;
    int op;
    int indent;
    int global;
    indent = 2;
    output_indent(3, 1);
    output_fragment(3, 88);
    output_name(3, function_name);
    if (is_main_name(function_name) != 0) {
        output_fragment(3, 89);
    }
    index = 0;
    while (index < parameter_count) {
        output_fragment(3, 90);
        output_name(3, local_name[index]);
        output_fragment(3, 91);
        index = index + 1;
    }
    output_fragment(3, 92);
    output_newline(3);
    index = parameter_count;
    while (index < local_count) {
        output_indent(3, indent);
        output_fragment(3, 93);
        output_name(3, local_name[index]);
        output_fragment(3, 91);
        output_newline(3);
        index = index + 1;
    }
    wat_line_fragment(indent, 94);
    wat_line_fragment(indent, 95);
    index = 0;
    while (index < mir_count) {
        op = mir_op[index];
        if (op == 1) {
            wat_line_number(indent, 96, mir_a[index]);
        } else {
            if (op == 2) {
                wat_line_name(indent, 97, local_name[mir_a[index]]);
            } else {
                if (op == 3) {
                    wat_line_name(indent, 98, local_name[mir_a[index]]);
                } else {
                    if (op == 4) {
                        wat_line_fragment(indent, 99);
                    } else {
                        if (op == 5) {
                            wat_line_fragment(indent, 100);
                        } else {
                            if (op == 6) {
                                wat_line_fragment(indent, 101);
                            } else {
                                if (op == 7) {
                                    wat_line_fragment(indent, 102);
                                } else {
                                    if (op == 8) {
                                        wat_line_fragment(indent, 103);
                                    } else {
                                        if (op == 9) {
                                            wat_line_fragment(indent, 104);
                                            wat_line_fragment(indent, 101);
                                        } else {
                                            if (op == 10) {
                                                wat_line_fragment(indent, 105);
                                            } else {
                                                if (op == 11) {
                                                    wat_line_fragment(indent, 106);
                                                } else {
                                                    if (op == 12) {
                                                        wat_line_fragment(indent, 107);
                                                    } else {
                                                        if (op == 13) {
                                                            wat_line_fragment(indent, 108);
                                                        } else {
                                                            if (op == 14) {
                                                                wat_line_fragment(indent, 109);
                                                            } else {
                                                                if (op == 15) {
                                                                    wat_line_fragment(indent, 110);
                                                                } else {
                                                                    if (op == 16) {
                                                                        wat_line_fragment(indent, 111);
                                                                    } else {
                                                                        if (op == 17) {
                                                                            wat_line_name(indent, 112, mir_text[index]);
                                                                        } else {
                                                                            if (op == 18) {
                                                                                wat_line_fragment(indent, 113);
                                                                            } else {
                                                                                if (op == 19) {
                                                                                    wat_line_fragment(indent, 114);
                                                                                } else {
                                                                                    if (op == 20) {
                                                                                        wat_line_fragment(indent, 115);
                                                                                        indent = indent + 1;
                                                                                    } else {
                                                                                        if (op == 21) {
                                                                                            indent = indent - 1;
                                                                                            wat_line_fragment(indent, 116);
                                                                                            indent = indent + 1;
                                                                                        } else {
                                                                                            if (op == 22) {
                                                                                                indent = indent - 1;
                                                                                                wat_line_fragment(indent, 117);
                                                                                            } else {
                                                                                                if (op == 23) {
                                                                                                    wat_line_number(indent, 118, mir_a[index]);
                                                                                                    indent = indent + 1;
                                                                                                    wat_line_number(indent, 119, mir_a[index]);
                                                                                                    indent = indent + 1;
                                                                                                } else {
                                                                                                    if (op == 24) {
                                                                                                        wat_line_fragment(indent, 105);
                                                                                                        wat_line_number(indent, 120, mir_a[index]);
                                                                                                    } else {
                                                                                                        if (op == 25) {
                                                                                                            wat_line_number(indent, 121, mir_a[index]);
                                                                                                            indent = indent - 1;
                                                                                                            wat_line_fragment(indent, 117);
                                                                                                            indent = indent - 1;
                                                                                                            wat_line_fragment(indent, 117);
                                                                                                        } else {
                                                                                                            if (op == 26) {
                                                                                                                wat_line_number(indent, 122, mir_a[index]);
                                                                                                            } else {
                                                                                                                if (op == 27) {
                                                                                                                    global = mir_a[index];
                                                                                                                    wat_line_number(indent, 96, global_offset[global]);
                                                                                                                    wat_line_fragment(indent, 123);
                                                                                                                } else {
                                                                                                                    if (op == 28) {
                                                                                                                        global = mir_a[index];
                                                                                                                        wat_line_fragment(indent, 125);
                                                                                                                        wat_line_number(indent, 96, global_offset[global]);
                                                                                                                        wat_line_fragment(indent, 128);
                                                                                                                        wat_line_fragment(indent, 124);
                                                                                                                    } else {
                                                                                                                        if (op == 29) {
                                                                                                                            global = mir_a[index];
                                                                                                                            wat_line_fragment(indent, 130);
                                                                                                                            wat_line_fragment(indent, 101);
                                                                                                                            wat_line_number(indent, 96, global_offset[global]);
                                                                                                                            wat_line_fragment(indent, 99);
                                                                                                                            wat_line_fragment(indent, 123);
                                                                                                                        } else {
                                                                                                                            if (op == 30) {
                                                                                                                                global = mir_a[index];
                                                                                                                                wat_line_fragment(indent, 125);
                                                                                                                                wat_line_fragment(indent, 126);
                                                                                                                                wat_line_fragment(indent, 127);
                                                                                                                                wat_line_fragment(indent, 130);
                                                                                                                                wat_line_fragment(indent, 101);
                                                                                                                                wat_line_number(indent, 96, global_offset[global]);
                                                                                                                                wat_line_fragment(indent, 99);
                                                                                                                                wat_line_fragment(indent, 128);
                                                                                                                                wat_line_fragment(indent, 124);
                                                                                                                            }
                                                                                                                        }
                                                                                                                    }
                                                                                                                }
                                                                                                            }
                                                                                                        }
                                                                                                    }
                                                                                                }
                                                                                            }
                                                                                        }
                                                                                    }
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        index = index + 1;
    }
    wat_line_number(indent, 96, 0);
    wat_line_fragment(1, 129);
    return 0;
}

int emit_current_function() {
    begin_outputs();
    emit_win_function();
    emit_host_function();
    emit_wat_function();
    function_count = function_count + 1;
    if (is_main_name(function_name) != 0) {
        found_main = 1;
    }
    return 0;
}

int parse_primary() {
    int name;
    int index;
    int argc;
    int global;
    if (tok_kind == 257) {
        emit_mir(1, tok_value, 0, 0);
        advance_token();
        return 0;
    }
    if (tok_kind == 256) {
        name = tok_name;
        if (peek_token() == 40) {
            advance_token();
            expect(40);
            argc = 0;
            if (tok_kind != 41) {
                parse_expression();
                argc = 1;
                while (tok_kind == 44) {
                    advance_token();
                    parse_expression();
                    argc = argc + 1;
                    if (argc > 4) {
                        return fail(9401);
                    }
                }
            }
            expect(41);
            emit_mir(17, argc, 0, name);
            return 0;
        }
        advance_token();
        if (tok_kind == 91) {
            global = find_global(name);
            if (global < 0) {
                return fail(9402);
            }
            advance_token();
            parse_expression();
            expect(93);
            emit_mir(29, global, 0, 0);
            return 0;
        }
        index = find_local(name);
        if (index >= 0) {
            emit_mir(2, index, 0, 0);
            return 0;
        }
        global = find_global(name);
        if (global < 0) {
            return fail(9403);
        }
        if (global_size[global] != 1) {
            return fail(9404);
        }
        emit_mir(27, global, 0, 0);
        return 0;
    }
    if (tok_kind == 40) {
        advance_token();
        parse_expression();
        expect(41);
        return 0;
    }
    return fail(9405);
}

int parse_unary() {
    if (tok_kind == 45) {
        advance_token();
        parse_unary();
        emit_mir(9, 0, 0, 0);
        return 0;
    }
    if (tok_kind == 33) {
        advance_token();
        parse_unary();
        emit_mir(10, 0, 0, 0);
        return 0;
    }
    return parse_primary();
}

int parse_multiplicative() {
    int op;
    parse_unary();
    while (1) {
        op = tok_kind;
        if (op == 42) {
            advance_token();
            parse_unary();
            emit_mir(6, 0, 0, 0);
        } else {
            if (op == 47) {
                advance_token();
                parse_unary();
                emit_mir(7, 0, 0, 0);
            } else {
                if (op == 37) {
                    advance_token();
                    parse_unary();
                    emit_mir(8, 0, 0, 0);
                } else {
                    break;
                }
            }
        }
    }
    return 0;
}

int parse_additive() {
    int op;
    parse_multiplicative();
    while (1) {
        op = tok_kind;
        if (op == 43) {
            advance_token();
            parse_multiplicative();
            emit_mir(4, 0, 0, 0);
        } else {
            if (op == 45) {
                advance_token();
                parse_multiplicative();
                emit_mir(5, 0, 0, 0);
            } else {
                break;
            }
        }
    }
    return 0;
}

int parse_relational() {
    int op;
    parse_additive();
    while (1) {
        op = tok_kind;
        if (op == 60) {
            advance_token();
            parse_additive();
            emit_mir(13, 0, 0, 0);
        } else {
            if (op == 62) {
                advance_token();
                parse_additive();
                emit_mir(15, 0, 0, 0);
            } else {
                if (op == 266) {
                    advance_token();
                    parse_additive();
                    emit_mir(14, 0, 0, 0);
                } else {
                    if (op == 267) {
                        advance_token();
                        parse_additive();
                        emit_mir(16, 0, 0, 0);
                    } else {
                        break;
                    }
                }
            }
        }
    }
    return 0;
}

int parse_equality() {
    int op;
    parse_relational();
    while (1) {
        op = tok_kind;
        if (op == 264) {
            advance_token();
            parse_relational();
            emit_mir(11, 0, 0, 0);
        } else {
            if (op == 265) {
                advance_token();
                parse_relational();
                emit_mir(12, 0, 0, 0);
            } else {
                break;
            }
        }
    }
    return 0;
}

int parse_expression() {
    return parse_equality();
}

int parse_block() {
    expect(123);
    while (tok_kind != 125) {
        if (tok_kind == 0) {
            return fail(9501);
        }
        parse_statement();
        if (failed != 0) {
            return -1;
        }
    }
    expect(125);
    return 0;
}

int parse_statement() {
    int name;
    int index;
    int global;
    int control;
    int begin;
    if (tok_kind == 259) {
        advance_token();
        parse_expression();
        expect(59);
        emit_mir(19, 0, 0, 0);
        return 0;
    }
    if (tok_kind == 258) {
        advance_token();
        if (tok_kind != 256) {
            return fail(9502);
        }
        name = tok_name;
        advance_token();
        index = add_local(name);
        if (tok_kind == 61) {
            advance_token();
            parse_expression();
        } else {
            emit_mir(1, 0, 0, 0);
        }
        expect(59);
        emit_mir(3, index, 0, 0);
        return 0;
    }
    if (tok_kind == 260) {
        advance_token();
        expect(40);
        parse_expression();
        expect(41);
        control = new_control();
        begin = emit_mir(20, control, 0, 0);
        parse_statement();
        if (tok_kind == 261) {
            patch_mir_b(begin, 1);
            emit_mir(21, control, 0, 0);
            advance_token();
            parse_statement();
            emit_mir(22, control, 1, 0);
        } else {
            emit_mir(22, control, 0, 0);
        }
        return 0;
    }
    if (tok_kind == 262) {
        advance_token();
        control = new_control();
        emit_mir(23, control, 0, 0);
        expect(40);
        parse_expression();
        expect(41);
        emit_mir(24, control, 0, 0);
        if (loop_depth >= 64) {
            return fail(9503);
        }
        loop_stack[loop_depth] = control;
        loop_depth = loop_depth + 1;
        parse_statement();
        loop_depth = loop_depth - 1;
        emit_mir(25, control, 0, 0);
        return 0;
    }
    if (tok_kind == 263) {
        if (loop_depth <= 0) {
            return fail(9504);
        }
        advance_token();
        expect(59);
        emit_mir(26, loop_stack[loop_depth - 1], 0, 0);
        return 0;
    }
    if (tok_kind == 123) {
        return parse_block();
    }
    if (tok_kind == 256) {
        name = tok_name;
        if (peek_token() == 61) {
            advance_token();
            expect(61);
            parse_expression();
            expect(59);
            index = find_local(name);
            if (index >= 0) {
                emit_mir(3, index, 0, 0);
                return 0;
            }
            global = find_global(name);
            if (global < 0) {
                return fail(9505);
            }
            if (global_size[global] != 1) {
                return fail(9506);
            }
            emit_mir(28, global, 0, 0);
            return 0;
        }
        if (peek_token() == 91) {
            advance_token();
            expect(91);
            global = find_global(name);
            if (global < 0) {
                return fail(9507);
            }
            parse_expression();
            expect(93);
            expect(61);
            parse_expression();
            expect(59);
            emit_mir(30, global, 0, 0);
            return 0;
        }
    }
    parse_expression();
    expect(59);
    emit_mir(18, 0, 0, 0);
    return 0;
}

int parse_parameter_list() {
    temporary_param_count = 0;
    expect(40);
    if (tok_kind != 41) {
        while (1) {
            expect(258);
            if (tok_kind != 256) {
                return fail(9601);
            }
            if (temporary_param_count >= 4) {
                return fail(9602);
            }
            temporary_param[temporary_param_count] = tok_name;
            temporary_param_count = temporary_param_count + 1;
            advance_token();
            if (tok_kind != 44) {
                break;
            }
            advance_token();
        }
    }
    expect(41);
    return 0;
}

int begin_function(int name) {
    int index;
    function_name = name;
    mir_count = 0;
    local_count = 0;
    parameter_count = temporary_param_count;
    loop_depth = 0;
    index = 0;
    while (index < temporary_param_count) {
        add_local(temporary_param[index]);
        index = index + 1;
    }
    return 0;
}

int parse_top_level() {
    int name;
    int size;
    expect(258);
    if (tok_kind != 256) {
        return fail(9701);
    }
    name = tok_name;
    advance_token();
    if (tok_kind == 40) {
        parse_parameter_list();
        if (tok_kind == 59) {
            add_extern(name, temporary_param_count);
            advance_token();
            return 0;
        }
        begin_function(name);
        parse_block();
        emit_current_function();
        return 0;
    }
    size = 1;
    if (tok_kind == 91) {
        advance_token();
        if (tok_kind != 257) {
            return fail(9702);
        }
        size = tok_value;
        advance_token();
        expect(93);
    }
    expect(59);
    add_global(name, size);
    return 0;
}

int finish_outputs() {
    if (found_main == 0) {
        fail(9801);
    }
    if (outputs_started == 0) {
        begin_outputs();
    }
    output_fragment(3, 129);
    output_newline(3);
    return uxp_finish(failed);
}

int initialize_compiler() {
    source_length = uxp_source_len();
    source_pos = 0;
    source_line = 1;
    source_col = 1;
    tok_kind = 0;
    tok_value = 0;
    tok_name = 0;
    tok_line = 1;
    tok_col = 1;
    peek_ready = 0;
    name_count = 1;
    name_data_count = 0;
    mir_count = 0;
    local_count = 0;
    parameter_count = 0;
    global_count = 0;
    global_bytes = 0;
    extern_count = 0;
    loop_depth = 0;
    next_control_id = 1;
    function_count = 0;
    found_main = 0;
    failed = 0;
    outputs_started = 0;
    advance_token();
    return 0;
}

int main() {
    int rc;
    rc = uxp_init();
    if (rc != 0) {
        return rc;
    }
    initialize_compiler();
    while (tok_kind != 0) {
        if (tok_kind != 258) {
            fail(9901);
            break;
        }
        parse_top_level();
        if (failed != 0) {
            break;
        }
    }
    return finish_outputs();
}
