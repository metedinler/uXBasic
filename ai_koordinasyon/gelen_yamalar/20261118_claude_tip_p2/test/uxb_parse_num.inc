// TIP-P2: tipli parse cekirdegi (VALI8..VALU64, VALF32, VALF64; P3 ile +16 = N turleri).
// Tek kural kaynagi: doc/tasarim/UXB_TIP_P2_P6_TASARIM_VE_UYGULAMA_PLANI_20261118.md §2.2-2.3.
// Heap yok, sabit yigin tamponu (kUxbParseSig + 64 bayt). Tamsayilar F64'e ugramaz.
// F64 strtod; F32 = F64 + orta nokta kesin karsilastirmasi (libc strtof kullanilmaz). 800 anlamli basamaktan sonrasi sticky basamak.
// Donus: 0 OK, 6101 bos, 6102 sozdizimi, 6103 aralik. bits: isaretli tamsayi 64 bite isaret genisletilmis,
// F32 binary32 bitleri (ust 32 bit 0), F64 binary64 bitleri. Hata durumunda *bits = 0.
enum { kUxbParseOk = 0, kUxbParseEmpty = 6101, kUxbParseSyntax = 6102, kUxbParseRange = 6103 };
enum { kUxbParseLax = 1 };
enum { kUxbParseSig = 800 };

static inline bool uxb_parse_ws(char c) {
    return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\v' || c == '\f';
}

// F32 tek dogru yuvarlama, C kutuphanesinden bagimsiz. ucrtbase strtof tam orta noktalarda (ornek 75894.36328125)
// cifte degil yukari yuvarliyor; F64->F32 donusumu ise yalniz F64 sonucu tam orta noktaya dustugunde yanilabilir.
// Bu durumda ondalik metin (digits x 10^dexp) ile F64 deger (M x 2^E) sabit yigin buyuk sayisiyla kesin karsilastirilir.
enum { kUxbBigLimbs = 128 };   // 4096 bit: orta nokta durumunda gereken en buyuk ~2900 bit
struct UxbBig { uint32_t w[kUxbBigLimbs]; int n; };
static void uxb_big_mul_small(UxbBig& b, uint32_t m) {
    uint64_t carry = 0;
    for (int i = 0; i < b.n; ++i) { const uint64_t t = uint64_t(b.w[i]) * m + carry; b.w[i] = uint32_t(t); carry = t >> 32; }
    if (carry && b.n < kUxbBigLimbs) b.w[b.n++] = uint32_t(carry);
}
static void uxb_big_add_small(UxbBig& b, uint32_t a) {
    uint64_t carry = a;
    for (int i = 0; i < b.n && carry; ++i) { const uint64_t t = uint64_t(b.w[i]) + carry; b.w[i] = uint32_t(t); carry = t >> 32; }
    if (carry && b.n < kUxbBigLimbs) b.w[b.n++] = uint32_t(carry);
}
static void uxb_big_pow10(UxbBig& b, long long e) {
    while (e >= 9) { uxb_big_mul_small(b, 1000000000u); e -= 9; }
    static const uint32_t p10[9] = {1u, 10u, 100u, 1000u, 10000u, 100000u, 1000000u, 10000000u, 100000000u};
    if (e > 0) uxb_big_mul_small(b, p10[e]);
}
static void uxb_big_shl(UxbBig& b, long long bits) {
    while (bits >= 31) { uxb_big_mul_small(b, 0x80000000u); bits -= 31; }
    if (bits > 0) uxb_big_mul_small(b, 1u << bits);
}
static int uxb_big_cmp(const UxbBig& a, const UxbBig& b) {
    if (a.n != b.n) return a.n < b.n ? -1 : 1;
    for (int i = a.n - 1; i >= 0; --i) if (a.w[i] != b.w[i]) return a.w[i] < b.w[i] ? -1 : 1;
    return 0;
}
// digits[0..nd) * 10^dexp  <=>  d (d > 0, sonlu). Donus -1 / 0 / 1.
static int uxb_parse_cmp_dec_bin(const char* digits, std::size_t nd, long long dexp, double d) {
    int e2 = 0;
    const double m = std::frexp(d, &e2);
    const uint64_t M = static_cast<uint64_t>(std::ldexp(m, 53));
    const long long E = static_cast<long long>(e2) - 53;
    UxbBig L; L.n = 1; L.w[0] = 0;
    for (std::size_t i = 0; i < nd; ++i) { uxb_big_mul_small(L, 10u); uxb_big_add_small(L, uint32_t(digits[i] - '0')); }
    UxbBig R; R.n = 2; R.w[0] = uint32_t(M); R.w[1] = uint32_t(M >> 32); if (R.w[1] == 0) R.n = 1;
    if (dexp >= 0) uxb_big_pow10(L, dexp); else uxb_big_pow10(R, -dexp);
    if (E >= 0) uxb_big_shl(R, E); else uxb_big_shl(L, -E);
    return uxb_big_cmp(L, R);
}
// d = ondaligin dogru yuvarlanmis F64 (d >= 0). Donus: dogru yuvarlanmis F32 (tasmada +Inf).
static float uxb_parse_f32_exact(const char* digits, std::size_t nd, long long dexp, double d) {
    float f = static_cast<float>(d);
    if (static_cast<double>(f) == d || d == 0.0) return f;
    float g;
    if (std::isinf(f)) g = std::numeric_limits<float>::max();
    else g = std::nextafter(f, static_cast<double>(f) < d ? std::numeric_limits<float>::infinity() : 0.0f);
    const double hi_f = std::isinf(f) ? std::ldexp(1.0, 128) : static_cast<double>(f);
    const double mid = (hi_f + static_cast<double>(g)) * 0.5;   // iki binary32 komsunun ortasi F64'te tam
    if (mid != d) return f;                                     // orta nokta degil: F64->F32 zaten dogru
    const int c = uxb_parse_cmp_dec_bin(digits, nd, dexp, d);
    if (c == 0) return f;                                       // gercek esitlik: donanim cifte yuvarladi
    const float lo = (static_cast<double>(g) < hi_f) ? g : f;
    const float hi = (static_cast<double>(g) < hi_f) ? f : g;
    return c > 0 ? hi : lo;
}

static int uxb_parse_num(const char* s, std::size_t n, int kind, int flags, uint64_t* bits) {
    *bits = 0;
    if (!s) n = 0;
    if (kind < 1 || kind > 10) return kUxbParseSyntax;
    const bool lax = (flags & kUxbParseLax) != 0;
    const char* p = s;
    const char* e = s + n;
    while (p < e && uxb_parse_ws(*p)) ++p;
    if (p == e) return kUxbParseEmpty;
    while (e > p && uxb_parse_ws(e[-1])) --e;
    const bool is_int = kind <= 8;
    const int width = is_int ? (8 << ((kind - 1) >> 1)) : 64;
    const bool is_signed = is_int && (kind & 1);
    auto finish = [&](const char* q) { return (lax || q == e) ? kUxbParseOk : kUxbParseSyntax; };

    // Tabanli yazim: &H &O &B (rakam sart) veya 0x 0o 0b (rakam yoksa ondalik "0" yoluna duser).
    int base = 0;
    const char* q = p;
    if (*p == '&' && p + 1 < e) {
        switch (p[1]) { case 'H': case 'h': base = 16; break; case 'O': case 'o': base = 8; break;
                        case 'B': case 'b': base = 2; break; default: break; }
        if (base == 0) return kUxbParseSyntax;
        q = p + 2;
    } else if (*p == '&') {
        return kUxbParseSyntax;
    } else if (*p == '0' && p + 2 < e) {
        int b = 0;
        switch (p[1]) { case 'x': case 'X': b = 16; break; case 'o': case 'O': b = 8; break;
                        case 'b': case 'B': b = 2; break; default: break; }
        if (b != 0 && p + 2 < e && uxb_val_hex(static_cast<unsigned char>(p[2])) >= 0 &&
            uxb_val_hex(static_cast<unsigned char>(p[2])) < b) { base = b; q = p + 2; }
    }
    if (base != 0) {
        uint64_t acc = 0;
        int nd = 0;
        bool over = false;
        const int shift = base == 16 ? 4 : base == 8 ? 3 : 1;
        for (; q < e; ++q) {
            const int d = uxb_val_hex(static_cast<unsigned char>(*q));
            if (d < 0 || d >= base) break;
            if (acc >> (64 - shift)) over = true;
            acc = (acc << shift) | static_cast<uint64_t>(d);
            ++nd;
        }
        if (nd == 0) return kUxbParseSyntax;
        const int st = finish(q);
        if (st) return st;
        if (over || (width < 64 && (acc >> width) != 0)) return kUxbParseRange;
        if (is_int) {
            if (is_signed && width < 64 && (acc >> (width - 1)) & 1u) acc |= ~uint64_t(0) << width;
            *bits = acc;
            return kUxbParseOk;
        }
        const int64_t sv = static_cast<int64_t>(acc);
        if (kind == 9) { const float f = static_cast<float>(sv); uint32_t u; std::memcpy(&u, &f, 4); *bits = u; }
        else { const double d = static_cast<double>(sv); std::memcpy(bits, &d, 8); }
        return kUxbParseOk;
    }

    q = p;
    bool neg = false;
    if (*q == '+' || *q == '-') { neg = (*q == '-'); ++q; }
    if (is_int) {
        uint64_t mag = 0;
        int nd = 0;
        bool over = false;
        for (; q < e && *q >= '0' && *q <= '9'; ++q, ++nd) {
            const uint64_t d = static_cast<uint64_t>(*q - '0');
            if (mag > (~uint64_t(0) - d) / 10) over = true; else mag = mag * 10 + d;
        }
        if (nd == 0) return kUxbParseSyntax;
        const int st = finish(q);
        if (st) return st;
        const uint64_t pos_max = is_signed ? (width == 64 ? uint64_t(INT64_MAX) : (uint64_t(1) << (width - 1)) - 1)
                                           : (width == 64 ? ~uint64_t(0) : (uint64_t(1) << width) - 1);
        const uint64_t neg_max = is_signed ? pos_max + 1 : 0;
        if (over || mag > (neg ? neg_max : pos_max)) return kUxbParseRange;
        *bits = neg ? uint64_t(0) - mag : mag;
        return kUxbParseOk;
    }

    char buf[kUxbParseSig + 64];
    std::size_t k = 0;
    long long dexp = 0;
    int nsig = 0, nd = 0;
    bool sticky = false, leading = true;
    for (; q < e && *q >= '0' && *q <= '9'; ++q) {
        ++nd;
        if (leading && *q == '0') continue;
        leading = false;
        if (nsig < kUxbParseSig) { buf[k++] = *q; ++nsig; } else { ++dexp; if (*q != '0') sticky = true; }
    }
    if (q < e && *q == '.') {
        for (++q; q < e && *q >= '0' && *q <= '9'; ++q) {
            ++nd;
            if (leading && *q == '0') { --dexp; continue; }
            leading = false;
            if (nsig < kUxbParseSig) { buf[k++] = *q; ++nsig; --dexp; } else if (*q != '0') sticky = true;
        }
    }
    if (nd == 0) return kUxbParseSyntax;
    if (q < e && (*q == 'e' || *q == 'E' || *q == 'd' || *q == 'D')) {
        const char* x = q + 1;
        bool eneg = false;
        long long ev = 0;
        int ed = 0;
        if (x < e && (*x == '+' || *x == '-')) { eneg = (*x == '-'); ++x; }
        for (; x < e && *x >= '0' && *x <= '9'; ++x, ++ed) if (ev < 100000000LL) ev = ev * 10 + (*x - '0');
        if (ed > 0) { dexp += eneg ? -ev : ev; q = x; }
    }
    const int st = finish(q);
    if (st) return st;
    if (nsig == 0) {
        if (kind == 9) { const float f = neg ? -0.0f : 0.0f; uint32_t u; std::memcpy(&u, &f, 4); *bits = u; }
        else { const double d = neg ? -0.0 : 0.0; std::memcpy(bits, &d, 8); }
        return kUxbParseOk;
    }
    if (sticky) { buf[k++] = '1'; --dexp; }
    if (dexp > 100000000LL) dexp = 100000000LL;
    if (dexp < -100000000LL) dexp = -100000000LL;
    const std::size_t ndig = k;
    std::snprintf(buf + k, sizeof(buf) - k, "e%lld", dexp);
    if (kind == 9) {
        const double d = std::strtod(buf, nullptr);
        float f = std::isinf(d) ? std::numeric_limits<float>::infinity() : uxb_parse_f32_exact(buf, ndig, dexp, d);
        if (std::isinf(f)) return kUxbParseRange;
        if (neg) f = -f;
        uint32_t u; std::memcpy(&u, &f, 4); *bits = u;
    } else {
        double d = std::strtod(buf, nullptr);
        if (std::isinf(d)) return kUxbParseRange;
        if (neg) d = -d;
        std::memcpy(bits, &d, 8);
    }
    return kUxbParseOk;
}
