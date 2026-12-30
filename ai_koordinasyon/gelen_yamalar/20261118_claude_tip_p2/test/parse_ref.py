"""TIP-P2 bagimsiz kesin referans: Fraction ile tam rasyonel, IEEE yuvarlamasi elle (cift yuvarlama yok).
C/JS cekirdeklerinden farkli yol: regex dilbilgisi + kesin aritmetik. strtod/Number kullanilmaz."""
import re, struct, sys
from fractions import Fraction

WS = ' \t\n\r\v\f'
WIDTH = {1: 8, 2: 8, 3: 16, 4: 16, 5: 32, 6: 32, 7: 64, 8: 64}
DIGITS = {16: '0123456789abcdefABCDEF', 8: '01234567', 2: '01'}
DEC_INT = re.compile(r'[+-]?[0-9]+')
DEC_FLT = re.compile(r'[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eEdD][+-]?[0-9]+)?')


def round_ieee(x: Fraction, mant: int, emin: int, emax: int):
    """x > 0 kesin; (q, k) en yakin cift: deger q*2^k, q < 2^mant. Tasma -> None."""
    k = x.numerator.bit_length() - x.denominator.bit_length() - mant
    while x / (Fraction(2) ** k) >= 2 ** mant: k += 1
    while x / (Fraction(2) ** k) < 2 ** (mant - 1): k -= 1
    k = max(k, emin)                      # alt normal: sabit en kucuk us
    y = x / (Fraction(2) ** k)
    q = y.numerator // y.denominator
    r = y - q
    if r > Fraction(1, 2) or (r == Fraction(1, 2) and q & 1): q += 1
    if q == 2 ** mant: q //= 2; k += 1
    if q and k + mant - 1 > emax: return None
    return q, k


def float_bits(x: Fraction, neg: bool, f32: bool):
    mant, emin, emax, eb, total = (24, -149, 127, 127, 32) if f32 else (53, -1074, 1023, 1023, 64)
    if x == 0:
        return (1 << (total - 1)) if neg else 0
    rq = round_ieee(x, mant, emin, emax)
    if rq is None: return None
    q, k = rq
    sign = (1 << (total - 1)) if neg else 0
    if q == 0: return sign
    e = k + mant - 1                        # q*2^k = 1.f * 2^e (normal) ise
    if q < 2 ** (mant - 1):                 # alt normal
        return sign | q
    return sign | ((e + eb) << (mant - 1)) | (q - 2 ** (mant - 1))


def parse(s: str, kind: int, lax: bool):
    p = 0; n = len(s)
    while p < n and s[p] in WS: p += 1
    if p == n: return 6101, 0
    e = n
    while e > p and s[e - 1] in WS: e -= 1
    t = s[p:e]
    is_int = kind <= 8
    def done(used): return 0 if (lax or used == len(t)) else 6102
    base = 0
    if t[0] == '&':
        base = {'h': 16, 'o': 8, 'b': 2}.get(t[1:2].lower(), 0)
        if not base: return 6102, 0
    elif t[0] == '0' and len(t) > 2:
        b = {'x': 16, 'o': 8, 'b': 2}.get(t[1].lower(), 0)
        if b and t[2] in DIGITS[b]: base = b      # rakam yoksa ondalik "0" yolu (VAL D8 ile ayni)
    if base:
        i = 2
        j = i
        while j < len(t) and t[j] in DIGITS[base]: j += 1
        if j == i: return 6102, 0
        st = done(j)
        if st: return st, 0
        acc = int(t[i:j], base)
        if acc >= 2 ** 64: return 6103, 0
        if is_int:
            w = WIDTH[kind]
            if acc >= 2 ** w: return 6103, 0
            if kind & 1 and acc >= 2 ** (w - 1): acc -= 2 ** w
            return 0, acc & (2 ** 64 - 1)
        sv = acc - 2 ** 64 if acc >= 2 ** 63 else acc
        b = float_bits(Fraction(abs(sv)), sv < 0, kind == 9)
        return 0, b
    if is_int:
        m = DEC_INT.match(t)
        if not m: return 6102, 0
        st = done(m.end())
        if st: return st, 0
        v = int(m.group(0))
        w = WIDTH[kind]
        lo, hi = (-(2 ** (w - 1)), 2 ** (w - 1) - 1) if kind & 1 else (0, 2 ** w - 1)
        if v == 0: return 0, 0
        if not lo <= v <= hi: return 6103, 0
        return 0, v & (2 ** 64 - 1)
    m = DEC_FLT.match(t)
    if not m: return 6102, 0
    st = done(m.end())
    if st: return st, 0
    txt = m.group(0)
    neg = txt[0] == '-'
    body = txt.lstrip('+-').replace('d', 'e').replace('D', 'e').replace('E', 'e')
    mant_s, _, exp_s = body.partition('e')
    ip, _, fp = mant_s.partition('.')
    digits = (ip + fp).lstrip('0')
    ex = (int(exp_s) if exp_s else 0) - len(fp)
    if not digits: x = Fraction(0)
    else:
        mag = len(digits) + ex                 # kaba olcek: x ~ 10^(mag-1)
        if mag > 400: return 6103, 0
        if mag < -400: x = Fraction(0)
        else: x = Fraction(int(digits)) * (Fraction(10) ** ex)
    b = float_bits(x, neg, kind == 9)
    if b is None: return 6103, 0
    return 0, b


if __name__ == '__main__':
    data = sys.stdin.buffer.read().split(b'\0')
    if data and data[-1] == b'': data.pop()
    out = sys.stdout
    for raw in data:
        s = raw.decode('latin-1')
        row = []
        for kind in range(1, 11):
            for lax in (0, 1):
                st, b = parse(s, kind, bool(lax))
                row.append(f'{st}:{b:x}' if st == 0 else str(st))
        out.write(' '.join(row) + '\n')
