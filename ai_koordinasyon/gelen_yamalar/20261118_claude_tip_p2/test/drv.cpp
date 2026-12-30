#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <cmath>
#include <cstddef>
static int uxb_val_hex(int c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}
#include "uxb_parse_num.inc"
int main() {
    char* line = nullptr; size_t cap = 0; ssize_t len;
    while ((len = getdelim(&line, &cap, '\0', stdin)) > 0) {
        size_t n = (size_t)len; if (line[n-1] == '\0') --n;
        for (int kind = 1; kind <= 10; ++kind) for (int lax = 0; lax < 2; ++lax) {
            uint64_t b; int st = uxb_parse_num(line, n, kind, lax, &b);
            if (st == 0) printf("%s0:%llx", (kind==1&&lax==0)?"":" ", (unsigned long long)b);
            else printf("%s%d", (kind==1&&lax==0)?"":" ", st);
        }
        putchar('\n');
    }
}
