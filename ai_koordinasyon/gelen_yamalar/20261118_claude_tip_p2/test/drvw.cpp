#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <cmath>
#include <cstddef>
#include <vector>
#include <limits>
static int uxb_val_hex(int c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}
#include "uxb_parse_num.inc"
int main(int argc, char** argv) {
    if (argc < 3) return 2;
    FILE* f = std::fopen(argv[1], "rb"); FILE* o = std::fopen(argv[2], "wb");
    std::vector<char> d; char tmp[65536]; size_t r;
    while ((r = std::fread(tmp, 1, sizeof tmp, f)) > 0) d.insert(d.end(), tmp, tmp + r);
    size_t i = 0;
    while (i < d.size()) {
        size_t j = i; while (j < d.size() && d[j] != 0) ++j;
        for (int kind = 1; kind <= 10; ++kind) for (int lax = 0; lax < 2; ++lax) {
            uint64_t b; int st = uxb_parse_num(d.data() + i, j - i, kind, lax, &b);
            if (st == 0) std::fprintf(o, "%s0:%llx", (kind == 1 && lax == 0) ? "" : " ", (unsigned long long)b);
            else std::fprintf(o, "%s%d", (kind == 1 && lax == 0) ? "" : " ", st);
        }
        std::fputc('\n', o); i = j + 1;
    }
    std::fclose(o);
}
