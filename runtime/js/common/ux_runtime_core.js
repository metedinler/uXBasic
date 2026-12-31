/*
 * uXBasic JavaScript host contract v1.
 * Source of truth for generated JS, browser providers and QuickJS providers.
 *
 * Public global: globalThis.uxb
 * Temporary compatibility alias: globalThis.ux -> globalThis.uxb.compat
 */
(function bootstrapUxBasicRuntime(globalObject) {
  "use strict";

  const CONTRACT_VERSION = 1;
  const existing = globalObject.uxb;
  if (existing && existing.contractVersion === CONTRACT_VERSION && existing.compat) {
    if (!globalObject.ux) globalObject.ux = existing.compat;
    return;
  }

  const state = {
    out: [],
    pending: "",
    printColumn: 0,
    channel: "screen",
    cursor: { row: 1, col: 1 },
    colorState: [],
    seed: 1,
    rng0: 0n,
    rng1: 0n,
    rng2: 0n,
    rng3: 0n,
    canvas: null,
    ctx: null,
    sink: null,
  };

  const fail = (code, message) => {
    const error = new Error(String(message || code));
    error.code = String(code);
    throw error;
  };

  // S-341/S-163: the product engines share xoshiro256** seeded by SplitMix64.
  // Keep the arithmetic in BigInt so JS does not silently reduce the state to
  // the 32-bit LCG that was previously used only by this backend.
  const RNG_MASK = 0xffffffffffffffffn;
  const rngRotl = (value, shift) => ((value << BigInt(shift)) | (value >> BigInt(64 - shift))) & RNG_MASK;
  const rngSplitMix = (value) => {
    let x = (value + 0x9e3779b97f4a7c15n) & RNG_MASK;
    let z = x;
    z = ((z ^ (z >> 30n)) * 0xbf58476d1ce4e5b9n) & RNG_MASK;
    z = ((z ^ (z >> 27n)) * 0x94d049bb133111ebn) & RNG_MASK;
    return [((z ^ (z >> 31n)) & RNG_MASK), x];
  };
  const rngSeed = (seed) => {
    let x;
    try { x = BigInt(seed ?? 1); } catch (_) { x = 1n; }
    let q = rngSplitMix(x); state.rng0 = q[0]; q = rngSplitMix(q[1]); state.rng1 = q[0];
    q = rngSplitMix(q[1]); state.rng2 = q[0]; q = rngSplitMix(q[1]); state.rng3 = q[0];
    state.seed = Number(x & 0xffffffffn) >>> 0;
    return state.seed;
  };
  const rngNext = () => {
    const result = rngRotl((state.rng1 * 5n) & RNG_MASK, 7) * 9n & RNG_MASK;
    const t = (state.rng1 << 17n) & RNG_MASK;
    state.rng2 = (state.rng2 ^ state.rng0) & RNG_MASK;
    state.rng3 = (state.rng3 ^ state.rng1) & RNG_MASK;
    state.rng1 = (state.rng1 ^ state.rng2) & RNG_MASK;
    state.rng0 = (state.rng0 ^ state.rng3) & RNG_MASK;
    state.rng2 = (state.rng2 ^ t) & RNG_MASK;
    state.rng3 = rngRotl(state.rng3, 45);
    return Number(result >> 11n) / 9007199254740992;
  };
  rngSeed(0x5eed0000c0ffee01n);

  // S-142b: the language's floating-point text rule, parameterized by the
  // declared precision. F64 uses 16 significant digits; F32 uses 7 after
  // Math.fround. This keeps JS PRINT/STR aligned with the other engines.
  const formatSignificantNumber = (value, digits) => {
    if (typeof value !== "number") return String(value);
    if (value === 0) return "0";
    if (Number.isNaN(value)) return "NAN";
    if (!Number.isFinite(value)) return value < 0 ? "-INF" : "INF";
    if (digits >= 16 && Number.isSafeInteger(value)) return String(value);
    const scientific = value.toExponential(digits - 1);
    const parts = scientific.split("e");
    const exponent = Number(parts[1]);
    if (exponent < -4 || exponent >= digits) {
      const mantissa = parts[0].indexOf(".") >= 0 ? parts[0].replace(/\.?0+$/, "") : parts[0];
      const expDigits = String(Math.abs(exponent));
      return mantissa + "e" + (exponent < 0 ? "-" : "+") + (expDigits.length < 2 ? "0" + expDigits : expDigits);
    }
    const fixed = value.toFixed(Math.max(0, digits - 1 - exponent));
    return fixed.indexOf(".") >= 0 ? fixed.replace(/\.?0+$/, "") : fixed;
  };

  // TIP-P0 (D1+D8): VAL hic rakam yoksa NaN; &H/&O/&B 64 bit isaretli; 0x/0o/0b (rakam yoksa ondalik yola duser).
  // native uxb_val_parse ve C referansi (tests/claude_val_ref_20261117) ile 220041 girdide bit esit.
  // TIP-P0: VAL (S-737 + D1 rakam yoksa NaN + D8 0x/0o/0b). native uxb_val_parse ile ayni kural.
  const uxbVal = (value) => {
    const s = String(value ?? '');
    let p = 0;
    while (p < s.length && ' \t\n\r\v\f'.indexOf(s[p]) >= 0) p++;
    const radix = (start, base) => {
      let acc = 0n, nd = 0;
      for (let i = start; i < s.length; i++) {
        const d = '0123456789abcdef'.indexOf(s[i].toLowerCase());
        if (d < 0 || d >= base) break;
        acc = (acc * BigInt(base) + BigInt(d)) & 0xFFFFFFFFFFFFFFFFn;
        nd++;
      }
      return nd > 0 ? Number(BigInt.asIntN(64, acc)) : null;
    };
    if (s[p] === '&') {
      const base = { h: 16, o: 8, b: 2 }[(s[p + 1] || '').toLowerCase()];
      if (!base) return NaN;
      const v = radix(p + 2, base);
      return v === null ? NaN : v;
    }
    if (s[p] === '0') {
      const base = { x: 16, o: 8, b: 2 }[(s[p + 1] || '').toLowerCase()];
      if (base) { const v = radix(p + 2, base); if (v !== null) return v; }
    }
    const found = /^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eEdD][+-]?\d+)?/.exec(s.slice(p));
    return found ? Number(found[0].replace(/[dD]/, 'e')) : NaN;
  };

  // TIP-P2: tipli parse cekirdegi (native uxb_parse_num aynasi). Donus [durum, deger]:
  // 0 OK, 6101 bos, 6102 sozdizimi, 6103 aralik. Deger: I8..U32 Number, I64/U64 BigInt, F32/F64 Number.
  // F32/F64 BigInt ile kesin yuvarlanir (Number(text) 20 basamaktan sonra dogru yuvarlamayi garanti etmez).
  const uxbParseNum = (() => {
    const WS = ' \t\n\r\v\f';
    const HEX = '0123456789abcdef';
    const bitLen = (v) => v.toString(2).length;
    const roundIeee = (dig, ex, f32) => {          // dig > 0n, deger dig*10^ex; donus binary bitleri veya null (tasma)
      const mant = f32 ? 24 : 53, emin = f32 ? -149 : -1074, emax = f32 ? 127 : 1023;
      const num0 = ex >= 0 ? dig * 10n ** BigInt(ex) : dig;
      const den0 = ex >= 0 ? 1n : 10n ** BigInt(-ex);
      const ratio = (k) => (k >= 0 ? [num0, den0 << BigInt(k)] : [num0 << BigInt(-k), den0]);
      let k = bitLen(num0) - bitLen(den0) - mant;
      for (;;) { const [n, d] = ratio(k); if (n >= d << BigInt(mant)) k++; else break; }
      for (;;) { const [n, d] = ratio(k); if (n < d << BigInt(mant - 1)) k--; else break; }
      if (k < emin) k = emin;
      const [n, d] = ratio(k);
      let q = n / d;
      const r2 = (n % d) * 2n;
      if (r2 > d || (r2 === d && (q & 1n))) q++;
      if (q === 1n << BigInt(mant)) { q >>= 1n; k++; }
      if (k + mant - 1 > emax) return null;
      if (q < 1n << BigInt(mant - 1)) return q;                       // alt normal (q*2^emin)
      const bias = f32 ? 127 : 1023;
      return (BigInt(k + mant - 1 + bias) << BigInt(mant - 1)) | (q - (1n << BigInt(mant - 1)));
    };
    const toValue = (kind, bits) => {
      if (kind <= 6) { const w = 8 << ((kind - 1) >> 1); const v = Number(BigInt.asUintN(w, bits));
        return kind & 1 ? Number(BigInt.asIntN(w, bits)) : v; }
      if (kind === 7) return BigInt.asIntN(64, bits);
      if (kind === 8) return BigInt.asUintN(64, bits);
      const dv = new DataView(new ArrayBuffer(8));
      if (kind === 9) { dv.setUint32(0, Number(bits)); return dv.getFloat32(0); }
      dv.setBigUint64(0, bits); return dv.getFloat64(0);
    };
    const raw = (text, kind, flags) => {
      const s = String(text ?? '');
      const lax = (flags & 1) !== 0;
      let p = 0, e = s.length;
      while (p < e && WS.includes(s[p])) p++;
      if (p === e) return [6101, 0n];
      while (e > p && WS.includes(s[e - 1])) e--;
      const isInt = kind <= 8, width = isInt ? 8 << ((kind - 1) >> 1) : 64, signed = isInt && (kind & 1) === 1;
      const done = (q) => (lax || q === e ? 0 : 6102);
      const dig = (c, b) => { const d = HEX.indexOf((c || '').toLowerCase()); return d >= 0 && d < b ? d : -1; };
      let base = 0, q = p;
      if (s[p] === '&') {
        base = { h: 16, o: 8, b: 2 }[(s[p + 1] || '').toLowerCase()] || 0;
        if (!base || p + 1 >= e) return [6102, 0n];
        q = p + 2;
      } else if (s[p] === '0' && p + 2 < e) {
        const b = { x: 16, o: 8, b: 2 }[s[p + 1].toLowerCase()] || 0;
        if (b && dig(s[p + 2], b) >= 0) { base = b; q = p + 2; }
      }
      if (base) {
        let acc = 0n; const start = q;
        while (q < e && dig(s[q], base) >= 0) { acc = acc * BigInt(base) + BigInt(dig(s[q], base)); q++; }
        if (q === start) return [6102, 0n];
        const st = done(q); if (st) return [st, 0n];
        if (acc >> 64n || (width < 64 && acc >> BigInt(width))) return [6103, 0n];
        if (isInt) return [0, signed ? BigInt.asUintN(64, BigInt.asIntN(width, acc)) : acc];
        const sv = BigInt.asIntN(64, acc);
        if (sv === 0n) return [0, 0n];
        const b = roundIeee(sv < 0n ? -sv : sv, 0, kind === 9);
        return [0, b | (sv < 0n ? 1n << BigInt(kind === 9 ? 31 : 63) : 0n)];
      }
      let neg = false;
      if (s[q] === '+' || s[q] === '-') { neg = s[q] === '-'; q++; }
      if (isInt) {
        const start = q;
        while (q < e && s[q] >= '0' && s[q] <= '9') q++;
        if (q === start) return [6102, 0n];
        const st = done(q); if (st) return [st, 0n];
        const mag = BigInt(s.slice(start, q));
        const posMax = signed ? (1n << BigInt(width - 1)) - 1n : (1n << BigInt(width)) - 1n;
        const negMax = signed ? posMax + 1n : 0n;
        if (mag > (neg ? negMax : posMax)) return [6103, 0n];
        return [0, BigInt.asUintN(64, neg ? -mag : mag)];
      }
      const m = /^(?:(\d+)\.?(\d*)|\.(\d+))(?:[eEdD]([+-]?\d+))?/.exec(s.slice(q, e));
      if (!m) return [6102, 0n];
      q += m[0].length;
      const st = done(q); if (st) return [st, 0n];
      const ip = m[1] ?? '', fp = m[3] ?? m[2] ?? '';
      const digits = (ip + fp).replace(/^0+/, '');
      const signBit = neg ? 1n << BigInt(kind === 9 ? 31 : 63) : 0n;
      if (!digits) return [0, signBit];
      const expNum = m[4] === undefined ? 0 : Number(m[4]);          // asiri us: Number +-Infinity olabilir
      const ex = expNum - fp.length;
      const scale = digits.length + ex;
      if (scale > 400) return [6103, 0n];
      if (scale < -400) return [0, signBit];
      const b = roundIeee(BigInt(digits), ex, kind === 9);
      if (b === null) return [6103, 0n];
      return [0, b | signBit];
    };
    const parse = (text, kind, flags) => { const [st, bits] = raw(text, kind, flags); return [st, st ? 0 : toValue(kind, bits)]; };
    parse.raw = raw;
    return parse;
  })();

  const rational = (n, d) => { if (d < 0) { n = -n; d = -d; } let a = Math.abs(n), b = Math.abs(d); while (b) { const t = a % b; a = b; b = t; } const g = a || 1; return { __uxbRational: true, n: n / g, d: d / g }; };
  // S-854: BIGF/BIGD/BALL cannot use JavaScript Number.  Keep a decimal
  // coefficient and a base-10 scale in BigInt so the JS and WASM-facing
  // runtimes have an exact managed carrier instead of silently falling to F64.
  const isExtBig = (value) => !!(value && value.__uxbExtBig === true);
  // S-878: one binary carrier for BIGF/F80/F128.  F80 and F128 use the
  // IEEE extended significand widths and exponent range; BIGF keeps its
  // existing 256-bit managed carrier.  `binMantissa * 2^binExponent` is the
  // represented value.  A subnormal has binExponent fixed at the minimum
  // subnormal exponent and a shortened mantissa.
  const extBigKindBase = kind => {
    const k = String(kind || "BIGF").toUpperCase();
    const p = k.indexOf("(");
    return p > 0 ? k.slice(0, p).trim() : k;
  };
  const extBigKindPrecision = kind => {
    const k = String(kind || "").toUpperCase();
    const m = k.match(/^(?:BIGF|BIGD|BALL)\((\d+)\)$/);
    return m ? Number(m[1]) : 0;
  };
  const extBigBinaryConfig = kind => {
    const k = String(kind || "BIGF").toUpperCase();
    if (k === "F80") return { precision: 64, maxExp: 16383, minNormalExp: -16382, minSubnormalExp: -16445, displayDigits: 21 };
    if (k === "F128") return { precision: 113, maxExp: 16383, minNormalExp: -16382, minSubnormalExp: -16494, displayDigits: 36 };
    const requested = extBigKindPrecision(k);
    if (extBigKindBase(k) === "BIGF" && requested > 0) {
      return { precision: requested, maxExp: null, minNormalExp: null, minSubnormalExp: null, displayDigits: Math.floor(requested * 0.30103) + 2 };
    }
    if (extBigKindBase(k) === "BALL" && requested > 0) {
      const precision = Math.max(256, requested);
      return { precision, maxExp: null, minNormalExp: null, minSubnormalExp: null, displayDigits: Math.floor(precision * 0.30103) + 2 };
    }
    return { precision: 256, maxExp: null, minNormalExp: null, minSubnormalExp: null, displayDigits: 79 };
  };
  const extBigBinarySpecial = (kind, special, negative = false) => ({
    __uxbExtBig: true, kind: String(kind).toUpperCase(), binMantissa: 0n,
    binExponent: 0, binSpecial: special, binNegative: !!negative
  });
  const extBigBinaryRound = (mantissa, exponent, kind = "BIGF") => {
    const cfg = extBigBinaryConfig(kind);
    if (mantissa === 0n) return { mantissa: 0n, exponent: 0 };
    const negative = mantissa < 0n;
    let magnitude = negative ? -mantissa : mantissa;
    const p = cfg.precision;
    const bits = magnitude.toString(2).length;
    const actualExponent = exponent + bits - 1;
    if (cfg.maxExp !== null && actualExponent > cfg.maxExp) {
      return { special: "INF", negative };
    }
    if (cfg.minSubnormalExp !== null && actualExponent < cfg.minNormalExp) {
      const q = cfg.minSubnormalExp;
      const shift = q - exponent;
      let sub;
      if (shift >= 0) {
        const sh = BigInt(shift), divisor = 1n << sh;
        sub = magnitude / divisor;
        const remainder = magnitude % divisor, half = divisor >> 1n;
        if (remainder > half || (divisor > 1n && remainder === half && (sub & 1n) !== 0n)) sub++;
      } else {
        sub = magnitude << BigInt(-shift);
      }
      if (sub === 0n) return { mantissa: 0n, exponent: 0 };
      if (sub >= (1n << BigInt(p - 1))) return { mantissa: negative ? -(1n << BigInt(p - 1)) : (1n << BigInt(p - 1)), exponent: q };
      return { mantissa: negative ? -sub : sub, exponent: q };
    }
    let normalized = bits;
    if (normalized > p) {
      const shift = normalized - p;
      const mask = (1n << BigInt(shift)) - 1n;
      const remainder = magnitude & mask, half = 1n << BigInt(shift - 1);
      magnitude >>= BigInt(shift);
      if (remainder > half || (remainder === half && (magnitude & 1n) !== 0n)) magnitude++;
      exponent += shift;
      if (magnitude >= (1n << BigInt(p))) { magnitude >>= 1n; exponent++; }
    } else if (normalized < p) {
      const shift = p - normalized;
      magnitude <<= BigInt(shift);
      exponent -= shift;
    }
    if (cfg.maxExp !== null && exponent + p - 1 > cfg.maxExp) return { special: "INF", negative };
    return { mantissa: negative ? -magnitude : magnitude, exponent };
  };
  const extBigBinaryFromDecimal = (source, kind = "BIGF") => {
    let text = String(source ?? "0").trim();
    if (text === "") text = "0";
    let sign = 1n;
    if (text[0] === "+") text = text.slice(1);
    else if (text[0] === "-") { sign = -1n; text = text.slice(1); }
    let exponent10 = 0;
    const ep = text.search(/[eE]/);
    if (ep >= 0) { exponent10 = Number(text.slice(ep + 1)); text = text.slice(0, ep); }
    if (!/^\d*(?:\.\d*)?$/.test(text)) return fail("UXB_BIG_VALUE", `rejected value for BIGF: ${text}`);
    const dot = text.indexOf(".");
    const fractionDigits = dot < 0 ? 0 : text.length - dot - 1;
    const digitsText = (dot < 0 ? text : text.slice(0, dot) + text.slice(dot + 1)).replace(/^0+(?=\d)/, "") || "0";
    let numerator = BigInt(digitsText), denominator = 10n ** BigInt(Math.max(0, fractionDigits - exponent10));
    if (fractionDigits - exponent10 < 0) numerator *= 10n ** BigInt(-(fractionDigits - exponent10));
    if (numerator === 0n) return { mantissa: 0n, exponent: 0 };
    let e = numerator.toString(2).length - denominator.toString(2).length;
    const belowOne = e >= 0 ? numerator < (denominator << BigInt(e)) : (numerator << BigInt(-e)) < denominator;
    if (belowOne) e--;
    const precisionBits = extBigBinaryConfig(kind).precision;
    const cfg = extBigBinaryConfig(kind);
    if (cfg.minSubnormalExp !== null && e < cfg.minNormalExp) {
      const q = cfg.minSubnormalExp;
      let subNumerator = numerator, subDenominator = denominator;
      if (q < 0) subNumerator <<= BigInt(-q); else subDenominator <<= BigInt(q);
      let sub = subNumerator / subDenominator;
      const subRemainder = subNumerator % subDenominator, subHalf = subDenominator / 2n;
      if (subRemainder > subHalf || (subRemainder === subHalf && (sub & 1n) !== 0n)) sub++;
      if (sub === 0n) return { mantissa: 0n, exponent: 0 };
      if (sub >= (1n << BigInt(precisionBits - 1))) return { mantissa: sign < 0n ? -(1n << BigInt(precisionBits - 1)) : (1n << BigInt(precisionBits - 1)), exponent: q };
      return { mantissa: sign < 0n ? -sub : sub, exponent: q };
    }
    const shift = (precisionBits - 1) - e;
    let scaledNumerator = numerator, scaledDenominator = denominator;
    if (shift >= 0) scaledNumerator <<= BigInt(shift); else scaledDenominator <<= BigInt(-shift);
    let mantissa = scaledNumerator / scaledDenominator;
    const remainder = scaledNumerator % scaledDenominator;
    const half = scaledDenominator / 2n;
    if (remainder > half || (remainder === half && (mantissa & 1n) !== 0n)) mantissa++;
    if (mantissa >= (1n << BigInt(precisionBits))) { mantissa >>= 1n; e++; }
    return extBigBinaryRound(sign * mantissa, e - (extBigBinaryConfig(kind).precision - 1), kind);
  };
  const extBigBinaryText = (value) => {
    if (value.binSpecial === "INF") return value.binNegative ? "-INF" : "INF";
    if (value.binSpecial === "NAN") return "NAN";
    let mantissa = value.binMantissa, exponent = value.binExponent | 0;
    if (mantissa === 0n) return "0";
    const negative = mantissa < 0n;
    if (negative) mantissa = -mantissa;
    let numerator = mantissa, denominator = 1n;
    if (exponent >= 0) numerator <<= BigInt(exponent); else denominator <<= BigInt(-exponent);
    const cfg = extBigBinaryConfig(value.kind), significant = cfg.displayDigits;
    const cmpPow10 = k => {
      if (k >= 0) { const rhs = denominator * (10n ** BigInt(k)); return numerator < rhs ? -1 : numerator > rhs ? 1 : 0; }
      const lhs = numerator * (10n ** BigInt(-k)); return lhs < denominator ? -1 : lhs > denominator ? 1 : 0;
    };
    let decimalExponent = Math.floor((mantissa.toString(2).length - 1 + exponent) * Math.log10(2));
    while (cmpPow10(decimalExponent) < 0) decimalExponent--;
    while (cmpPow10(decimalExponent + 1) >= 0) decimalExponent++;
    let scaledNumerator = numerator * (10n ** BigInt(significant - 1));
    let scaledDenominator = denominator;
    if (decimalExponent >= 0) scaledDenominator *= 10n ** BigInt(decimalExponent);
    else scaledNumerator *= 10n ** BigInt(-decimalExponent);
    let scaled = scaledNumerator / scaledDenominator;
    const remainder = scaledNumerator % scaledDenominator, half = scaledDenominator / 2n;
    if (remainder > half || (remainder === half && (scaled & 1n) !== 0n)) scaled++;
    if (scaled >= 10n ** BigInt(significant)) { scaled /= 10n; decimalExponent++; }
    let digits = scaled.toString().padStart(significant, "0");
    const trim = text => text.replace(/(\.[0-9]*?)0+$/, "$1").replace(/\.$/, "");
    let body;
    if (decimalExponent < -4 || decimalExponent >= significant) {
      body = digits[0] + (digits.slice(1).replace(/0+$/, "") ? "." + digits.slice(1).replace(/0+$/, "") : "") + "e" + (decimalExponent >= 0 ? "+" : "") + decimalExponent;
    } else {
      const position = decimalExponent + 1;
      if (position <= 0) body = "0." + "0".repeat(-position) + digits;
      else if (position >= digits.length) body = digits + "0".repeat(position - digits.length);
      else body = digits.slice(0, position) + "." + digits.slice(position);
      body = trim(body);
    }
    return (negative ? "-" : "") + body;
  };
  const extBigBinaryValue = (kind, mantissa, exponent) => {
    const rounded = extBigBinaryRound(mantissa, exponent, kind);
    if (rounded.special) return extBigBinarySpecial(kind, rounded.special, rounded.negative);
    return { __uxbExtBig: true, kind: String(kind).toUpperCase(), binMantissa: rounded.mantissa, binExponent: rounded.exponent };
  };
  const extBigText = (value) => {
    if (!isExtBig(value)) return String(value ?? "0");
    if (value.binMantissa !== undefined) return extBigBinaryText(value);
    const decimalText = (coeffValue, scaleValue) => {
      let coeff = coeffValue, scale = scaleValue | 0;
      if (coeff === 0n) return "0";
      const neg = coeff < 0n; if (neg) coeff = -coeff;
      let digits = coeff.toString(), body;
      if (scale <= 0) body = digits + "0".repeat(-scale);
      else if (digits.length <= scale) body = "0." + "0".repeat(scale - digits.length) + digits;
      else body = digits.slice(0, digits.length - scale) + "." + digits.slice(digits.length - scale);
      body = body.replace(/(\.[0-9]*?)0+$/, "$1").replace(/\.$/, "");
      return (neg ? "-" : "") + body;
    };
    if (value.ballMidCoeff !== undefined) {
      return decimalText(value.ballMidCoeff, value.ballMidScale) + " +/- " + decimalText(value.ballRadCoeff, value.ballRadScale);
    }
    if (value.ballMidMantissa !== undefined) {
      return extBigBinaryText({ binMantissa: value.ballMidMantissa, binExponent: value.ballMidExponent, kind: value.kind }) + " +/- " +
        extBigBinaryText({ binMantissa: value.ballRadMantissa, binExponent: value.ballRadExponent, kind: value.kind });
    }
    let coeff = value.coeff, scale = value.scale | 0;
    if (coeff === 0n) return "0";
    const neg = coeff < 0n; if (neg) coeff = -coeff;
    let digits = coeff.toString();
    let body;
    if (scale <= 0) body = digits + "0".repeat(-scale);
    else if (digits.length <= scale) body = "0." + "0".repeat(scale - digits.length) + digits;
    else body = digits.slice(0, digits.length - scale) + "." + digits.slice(digits.length - scale);
    body = body.replace(/(\.[0-9]*?)0+$/, "$1").replace(/\.$/, "");
    return (neg ? "-" : "") + body;
  };
  const extBig = (value, kind = "BIGF") => {
    const requestedKind = String(kind).toUpperCase();
    if (isExtBig(value)) {
      if (value.kind === requestedKind) return value;
      if (extBigKindBase(requestedKind) === "BALL") {
        if (value.ballMidCoeff !== undefined) return { ...value, kind: requestedKind };
        const source = value.binMantissa !== undefined ? extBigBinaryText(value) : extBigText(value);
        const parsed = source.match(/^\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*$/);
        if (parsed) return extBig(parsed[1], requestedKind);
      }
      if (value.binMantissa !== undefined) {
        if (value.binSpecial) return extBigBinarySpecial(requestedKind, value.binSpecial, value.binNegative);
        return extBigBinaryValue(requestedKind, value.binMantissa, value.binExponent);
      }
      return { ...value, kind: requestedKind };
    }
    let source = typeof value === "bigint" ? value.toString() : String(value ?? "0").trim();
    if (source === "") source = "0";
    if (["BIGF", "F80", "F128"].includes(requestedKind) || /^BIGF\(\d+\)$/.test(requestedKind)) {
      const parsedBinary = extBigBinaryFromDecimal(source, requestedKind);
      if (parsedBinary.special) return extBigBinarySpecial(requestedKind, parsedBinary.special, parsedBinary.negative);
      return extBigBinaryValue(requestedKind, parsedBinary.mantissa, parsedBinary.exponent);
    }
    let sign = 1n;
    if (source[0] === "+") source = source.slice(1);
    else if (source[0] === "-") { sign = -1n; source = source.slice(1); }
    let exponent = 0;
    const ep = source.search(/[eE]/);
    if (ep >= 0) { exponent = Number(source.slice(ep + 1)); source = source.slice(0, ep); }
    if (!/^\d*(?:\.\d*)?$/.test(source)) return fail("UXB_BIG_VALUE", `rejected value for ${kind}: ${source}`);
    const dot = source.indexOf(".");
    const scale = Math.max(0, (dot < 0 ? 0 : source.length - dot - 1) - exponent);
    const digits = (dot < 0 ? source : source.slice(0, dot) + source.slice(dot + 1)).replace(/^0+(?=\d)/, "") || "0";
    let coeff = sign * BigInt(digits);
    let normalizedScale = scale;
    while (coeff !== 0n && normalizedScale > 0 && coeff % 10n === 0n) { coeff /= 10n; normalizedScale--; }
    if (extBigKindBase(requestedKind) === "BALL") {
      const sourceMid = extBigBinaryFromDecimal((sign < 0n ? "-" : "") + (dot < 0 ? source : source), requestedKind);
      return { __uxbExtBig: true, kind: requestedKind,
        ballMidMantissa: sourceMid.mantissa, ballMidExponent: sourceMid.exponent,
        ballRadMantissa: 0n, ballRadExponent: 0 };
    }
    const decimalPrecision = extBigKindBase(requestedKind) === "BIGD" ? extBigKindPrecision(requestedKind) : 0;
    if (decimalPrecision > 0 && coeff !== 0n) {
      const significant = coeff < 0n ? (-coeff).toString().length : coeff.toString().length;
      const drop = significant - decimalPrecision;
      if (drop > 0) {
        const divisor = 10n ** BigInt(drop), negative = coeff < 0n;
        let magnitude = negative ? -coeff : coeff, q = magnitude / divisor, r = magnitude % divisor, half = divisor / 2n;
        if (r > half || (r === half && (q & 1n) !== 0n)) q++;
        coeff = (negative ? -q : q) * divisor;
        normalizedScale = Math.max(0, normalizedScale - drop);
      }
    }
    return { __uxbExtBig: true, kind: String(kind).toUpperCase(), coeff, scale: normalizedScale };
  };
  const extBigAlign = (a, b) => {
    const scale = Math.max(a.scale, b.scale);
    return [a.coeff * 10n ** BigInt(scale - a.scale), b.coeff * 10n ** BigInt(scale - b.scale), scale];
  };
  const extBigOp = (op, left, right, kind = "BIGF") => {
    const name = String(op).toUpperCase(), a = extBig(left, kind), b = extBig(right, kind);
    if (a.ballMidCoeff !== undefined && b.ballMidCoeff !== undefined) {
      const align = (x, y) => {
        const scale = Math.max(x.scale | 0, y.scale | 0);
        return [x.coeff * 10n ** BigInt(scale - (x.scale | 0)), y.coeff * 10n ** BigInt(scale - (y.scale | 0)), scale];
      };
      const norm = (coeff, scale) => {
        let s = scale | 0, c = coeff;
        while (c !== 0n && s > 0 && c % 10n === 0n) { c /= 10n; s--; }
        return { coeff: c, scale: s };
      };
      const add = (x, y) => { const [xc, yc, scale] = align(x, y); return norm(xc + yc, scale); };
      const sub = (x, y) => { const [xc, yc, scale] = align(x, y); return norm(xc - yc, scale); };
      const midA = { coeff: a.ballMidCoeff, scale: a.ballMidScale }, midB = { coeff: b.ballMidCoeff, scale: b.ballMidScale };
      const radA = { coeff: a.ballRadCoeff, scale: a.ballRadScale }, radB = { coeff: b.ballRadCoeff, scale: b.ballRadScale };
      if (["EQ", "NE", "LT", "LE", "GT", "GE"].includes(name)) {
        const [x, y] = align(midA, midB);
        if (name === "EQ") return x === y ? -1 : 0;
        if (name === "NE") return x !== y ? -1 : 0;
        if (name === "LT") return x < y ? -1 : 0;
        if (name === "LE") return x <= y ? -1 : 0;
        if (name === "GT") return x > y ? -1 : 0;
        return x >= y ? -1 : 0;
      }
      let mid, rad;
      if (name === "ADD" || name === "SUB") {
        mid = name === "ADD" ? add(midA, midB) : sub(midA, midB);
        rad = add(radA, radB);
      } else if (name === "MUL") {
        mid = norm(a.ballMidCoeff * b.ballMidCoeff, a.ballMidScale + b.ballMidScale);
        const t1 = norm((a.ballMidCoeff < 0n ? -a.ballMidCoeff : a.ballMidCoeff) * b.ballRadCoeff, a.ballMidScale + b.ballRadScale);
        const t2 = norm((b.ballMidCoeff < 0n ? -b.ballMidCoeff : b.ballMidCoeff) * a.ballRadCoeff, b.ballMidScale + a.ballRadScale);
        const t3 = norm(a.ballRadCoeff * b.ballRadCoeff, a.ballRadScale + b.ballRadScale);
        rad = add(add(t1, t2), t3);
      } else if (name === "DIV") {
        if (b.ballMidCoeff === 0n) return fail("UXB_BIG_OP_FAILED", "BALL operation failed: /");
        mid = norm(a.ballMidCoeff * 10n ** 80n / b.ballMidCoeff, a.ballMidScale + 80 - b.ballMidScale);
        rad = add(radA, radB);
      } else if (name === "NEG") {
        mid = norm(-a.ballMidCoeff, a.ballMidScale); rad = radA;
      } else return fail("UXB_BIG_OP_UNSUPPORTED", `external-number operation unsupported: ${name}`);
      return { __uxbExtBig: true, kind: "BALL", ballMidCoeff: mid.coeff, ballMidScale: mid.scale, ballRadCoeff: rad.coeff, ballRadScale: rad.scale };
    }
    if (a.ballMidMantissa !== undefined && b.ballMidMantissa !== undefined) {
      const ballKind = String(kind).toUpperCase();
      const midA = extBigBinaryValue(ballKind, a.ballMidMantissa, a.ballMidExponent);
      const midB = extBigBinaryValue(ballKind, b.ballMidMantissa, b.ballMidExponent);
      const radA = extBigBinaryValue(ballKind, a.ballRadMantissa, a.ballRadExponent);
      const radB = extBigBinaryValue(ballKind, b.ballRadMantissa, b.ballRadExponent);
      const cmp = (x, y) => {
        const negative = v => v < 0n;
        if (negative(x.binMantissa) !== negative(y.binMantissa)) return negative(x.binMantissa) ? -1 : 1;
        const e = Math.min(x.binExponent, y.binExponent);
        const xm = x.binMantissa << BigInt(x.binExponent - e), ym = y.binMantissa << BigInt(y.binExponent - e);
        return xm < ym ? -1 : xm > ym ? 1 : 0;
      };
      const add = (x, y) => { const e = Math.min(x.binExponent, y.binExponent); return extBigBinaryValue(ballKind, (x.binMantissa << BigInt(x.binExponent - e)) + (y.binMantissa << BigInt(y.binExponent - e)), e); };
      const sub = (x, y) => add(x, extBigBinaryValue(ballKind, -y.binMantissa, y.binExponent));
      const mul = (x, y) => extBigBinaryValue(ballKind, x.binMantissa * y.binMantissa, x.binExponent + y.binExponent);
      const abs = x => extBigBinaryValue(ballKind, x.binMantissa < 0n ? -x.binMantissa : x.binMantissa, x.binExponent);
      if (["EQ", "NE", "LT", "LE", "GT", "GE"].includes(name)) {
        const c = cmp(midA, midB);
        if (name === "EQ") return c === 0 ? -1 : 0;
        if (name === "NE") return c !== 0 ? -1 : 0;
        if (name === "LT") return c < 0 ? -1 : 0;
        if (name === "LE") return c <= 0 ? -1 : 0;
        if (name === "GT") return c > 0 ? -1 : 0;
        return c >= 0 ? -1 : 0;
      }
      let mid, rad;
      if (name === "ADD" || name === "SUB") { mid = name === "ADD" ? add(midA, midB) : sub(midA, midB); rad = add(radA, radB); }
      else if (name === "MUL") {
        mid = mul(midA, midB);
        rad = add(add(mul(abs(midA), radB), mul(abs(midB), radA)), mul(radA, radB));
      } else if (name === "DIV") {
        if (midB.binMantissa === 0n) return fail("UXB_BIG_OP_FAILED", "BALL operation failed: /");
        const guard = BigInt(extBigBinaryConfig(ballKind).precision + 8);
        mid = extBigBinaryValue(ballKind, (midA.binMantissa << guard) / midB.binMantissa, midA.binExponent - midB.binExponent - Number(guard));
        rad = add(radA, radB);
      } else if (name === "NEG") { mid = extBigBinaryValue("BIGF", -midA.binMantissa, midA.binExponent); rad = radA; }
      else return fail("UXB_BIG_OP_UNSUPPORTED", `external-number operation unsupported: ${name}`);
      return { __uxbExtBig: true, kind: ballKind, ballMidMantissa: mid.binMantissa, ballMidExponent: mid.binExponent, ballRadMantissa: rad.binMantissa, ballRadExponent: rad.binExponent };
    }
    if (a.binMantissa !== undefined && b.binMantissa !== undefined) {
      const am = a.binMantissa, bm = b.binMantissa;
      const binaryKind = String(kind).toUpperCase();
      const isIeeeExtended = binaryKind === "F80" || binaryKind === "F128";
      const signOf = value => value.binNegative !== undefined ? (value.binNegative ? -1 : 1) : (value.binMantissa < 0n ? -1 : 1);
      if (a.binSpecial || b.binSpecial) {
        if (name === "NEG" && a.binSpecial) return extBigBinarySpecial(binaryKind, a.binSpecial, !a.binNegative);
        if (["EQ", "NE", "LT", "LE", "GT", "GE"].includes(name)) {
          if (a.binSpecial === "NAN" || b.binSpecial === "NAN") return name === "NE" ? -1 : 0;
          if (a.binSpecial === "INF" && b.binSpecial === "INF") {
            const same = signOf(a) === signOf(b);
            if (name === "EQ") return same ? -1 : 0;
            if (name === "NE") return same ? 0 : -1;
            if (name === "LT") return signOf(a) < signOf(b) ? -1 : 0;
            if (name === "LE") return signOf(a) <= signOf(b) ? -1 : 0;
            if (name === "GT") return signOf(a) > signOf(b) ? -1 : 0;
            return signOf(a) >= signOf(b) ? -1 : 0;
          }
          return (name === "NE") ? -1 : 0;
        }
        if (name === "DIV" && b.binSpecial === "INF" && a.binSpecial === "INF") return extBigBinarySpecial(binaryKind, "NAN", signOf(a) !== signOf(b));
        if (name === "MUL" && ((a.binSpecial === "INF" && bm === 0n) || (b.binSpecial === "INF" && am === 0n))) return extBigBinarySpecial(binaryKind, "NAN", false);
        if (name === "ADD" || name === "SUB") {
          if (a.binSpecial === "INF" && b.binSpecial === "INF" && ((name === "ADD" && signOf(a) !== signOf(b)) || (name === "SUB" && signOf(a) === signOf(b)))) return extBigBinarySpecial(binaryKind, "NAN", false);
          if (a.binSpecial === "INF") return a;
          if (b.binSpecial === "INF") return name === "SUB" ? extBigBinarySpecial(binaryKind, "INF", !b.binNegative) : b;
        }
        if (a.binSpecial === "INF" || b.binSpecial === "INF") {
          const negative = name === "MUL" || name === "DIV" ? signOf(a) !== signOf(b) : signOf(a) < 0;
          return extBigBinarySpecial(binaryKind, "INF", negative);
        }
      }
      if (["EQ", "NE", "LT", "LE", "GT", "GE"].includes(name)) {
        const negative = (x) => x < 0n;
        let cmp;
        if (negative(am) !== negative(bm)) cmp = negative(am) ? -1 : 1;
        else {
          const e = Math.min(a.binExponent, b.binExponent);
          const x = am << BigInt(a.binExponent - e), y = bm << BigInt(b.binExponent - e);
          cmp = x < y ? -1 : x > y ? 1 : 0;
        }
        if (name === "EQ") return cmp === 0 ? -1 : 0;
        if (name === "NE") return cmp !== 0 ? -1 : 0;
        if (name === "LT") return cmp < 0 ? -1 : 0;
        if (name === "LE") return cmp <= 0 ? -1 : 0;
        if (name === "GT") return cmp > 0 ? -1 : 0;
        return cmp >= 0 ? -1 : 0;
      }
      if (name === "ADD" || name === "SUB") {
        const e = Math.min(a.binExponent, b.binExponent);
        const x = am << BigInt(a.binExponent - e), y = bm << BigInt(b.binExponent - e);
        return extBigBinaryValue(kind, name === "ADD" ? x + y : x - y, e);
      }
      if (name === "MUL") return extBigBinaryValue(kind, am * bm, a.binExponent + b.binExponent);
      if (name === "DIV" || name === "IDIV") {
        if (bm === 0n) {
          if (isIeeeExtended) return extBigBinarySpecial(binaryKind, am === 0n ? "NAN" : "INF", am < 0n);
          return fail("UXB_BIG_OP_FAILED", "BIGF operation failed: /");
        }
        const guard = 264;
        const q = (am < 0n) === (bm < 0n) ? ((am < 0n ? -am : am) << BigInt(guard)) / (bm < 0n ? -bm : bm) : -(((am < 0n ? -am : am) << BigInt(guard)) / (bm < 0n ? -bm : bm));
        return extBigBinaryValue(kind, q, a.binExponent - b.binExponent - guard);
      }
      if (name === "NEG") return extBigBinaryValue(kind, -am, a.binExponent);
    }
    if (["EQ", "NE", "LT", "LE", "GT", "GE"].includes(name)) {
      const [x, y] = extBigAlign(a, b);
      if (name === "EQ") return x === y ? -1 : 0;
      if (name === "NE") return x !== y ? -1 : 0;
      if (name === "LT") return x < y ? -1 : 0;
      if (name === "LE") return x <= y ? -1 : 0;
      if (name === "GT") return x > y ? -1 : 0;
      return x >= y ? -1 : 0;
    }
    if (name === "ADD" || name === "SUB") {
      const [x, y, scale] = extBigAlign(a, b);
      return extBig({ __uxbExtBig: true, kind, coeff: name === "ADD" ? x + y : x - y, scale }, kind);
    }
    if (name === "MUL") return extBig({ __uxbExtBig: true, kind, coeff: a.coeff * b.coeff, scale: a.scale + b.scale }, kind);
    if (name === "DIV" || name === "IDIV") {
      if (b.coeff === 0n) return fail("UXB_BIG_OP_FAILED", `BIG${kind === "BIGD" ? "D" : "F"} operation failed: /`);
      const precision = extBigKindBase(kind) === "BIGD" && extBigKindPrecision(kind) > 0 ? extBigKindPrecision(kind) : 80;
      const numerator = a.coeff * 10n ** BigInt(precision + b.scale);
      const denominator = b.coeff * 10n ** BigInt(a.scale);
      return extBig({ __uxbExtBig: true, kind, coeff: numerator / denominator, scale: precision }, kind);
    }
    if (name === "NEG") return extBig({ __uxbExtBig: true, kind, coeff: -a.coeff, scale: a.scale }, kind);
    return fail("UXB_BIG_OP_UNSUPPORTED", `external-number operation unsupported: ${name}`);
  };
  const formatNumber = (value) => isExtBig(value) ? extBigText(value) : (value && value.__uxbRational ? `${value.n}/${value.d}` : formatSignificantNumber(value, 16));

  // R2 D-022/D-056/D-057: STRING indexing is UTF-8-byte based, while FOR EACH
  // and the explicit Unicode selectors remain text/code-point based.  A sliced
  // byte sequence may be temporarily non-UTF-8, so keep it as an internal
  // tagged value instead of decoding and silently changing its byte length.
  const isByteText = (value) => !!(value && value.__uxbTextBytes instanceof Uint8Array);
  const textBytes = (value) => isByteText(value)
    ? value.__uxbTextBytes
    : new TextEncoder().encode(String(value ?? ""));
  const textString = (value) => isByteText(value)
    ? new TextDecoder("utf-8", {fatal: false}).decode(value.__uxbTextBytes)
    : String(value ?? "");
  const byteText = (bytes) => {
    const copy = Uint8Array.from(bytes);
    return { __uxbTextBytes: copy, toString() { return new TextDecoder("utf-8", {fatal: false}).decode(copy); } };
  };

  // S-085: I64/U64 JS tasiyicisi hibrittir: deger |x| <= 2^53-1 ise Number (ayirma yok, hizli yol), disindaysa BigInt
  // (Number 2^53 ustunde kesinligi kaybeder). Tum yardimcilar iki bicimi de kabul eder; sonucu ayni kurala gore dondurur.
  // Number girdi Math.trunc ile kesilir; NaN/Inf eski CAST yolundaki gibi RangeError verir; bos yuva (undefined/null) 0'dir.
  const SAFE_BIG = 9007199254740991n;
  const isSafe = Number.isSafeInteger;
  const toBig = (v) => typeof v === "bigint" ? v : v == null ? 0n : BigInt(Math.trunc(Number(v)));
  const hyb = (b) => (b >= -SAFE_BIG && b <= SAFE_BIG) ? Number(b) : b;
  const i64 = (v) => (typeof v === "number" && isSafe(v)) ? v : hyb(BigInt.asIntN(64, toBig(v)));
  const u64 = (v) => (typeof v === "number" && isSafe(v) && v >= 0) ? v : hyb(BigInt.asUintN(64, toBig(v)));
  const wrapW = (b, u) => hyb(u ? BigInt.asUintN(64, b) : BigInt.asIntN(64, b));
  // Toplama/cikarma/carpma: iki guvenli Number'in sonucu guvenliyse kesindir (IEEE dogru yuvarlama, tamsayi sonuc).
  const add64 = (a, b, u) => { if (typeof a === "number" && typeof b === "number" && isSafe(a) && isSafe(b)) { const r = a + b; if (isSafe(r) && (!u || r >= 0)) return r; } return wrapW(toBig(a) + toBig(b), u); };
  const sub64 = (a, b, u) => { if (typeof a === "number" && typeof b === "number" && isSafe(a) && isSafe(b)) { const r = a - b; if (isSafe(r) && (!u || r >= 0)) return r; } return wrapW(toBig(a) - toBig(b), u); };
  const mul64 = (a, b, u) => { if (typeof a === "number" && typeof b === "number" && isSafe(a) && isSafe(b)) { const r = a * b; if (isSafe(r) && (!u || r >= 0)) return r; } return wrapW(toBig(a) * toBig(b), u); };
  // Tamsayi bolme sifira dogru keser; a - a % b, b'nin tam kati oldugundan Number yolunda bolum kesindir.
  // Isaretsiz (U64) islemde negatif islenen once 2^64 moduna cevrilmelidir: o durumda BigInt yolu.
  const div64 = (a, b, u) => {
    if (typeof a === "number" && typeof b === "number" && isSafe(a) && isSafe(b) && (!u || (a >= 0 && b >= 0))) {
      if (b === 0) fail("UXB_DIV_ZERO", "division by zero");
      return (a - a % b) / b;
    }
    const x = u ? BigInt.asUintN(64, toBig(a)) : BigInt.asIntN(64, toBig(a)), y = u ? BigInt.asUintN(64, toBig(b)) : BigInt.asIntN(64, toBig(b));
    if (y === 0n) fail("UXB_DIV_ZERO", "division by zero");
    return wrapW(x / y, u);
  };
  const mod64 = (a, b, u) => {
    if (typeof a === "number" && typeof b === "number" && isSafe(a) && isSafe(b) && (!u || (a >= 0 && b >= 0))) {
      if (b === 0) fail("UXB_MOD_ZERO", "modulo by zero");
      const r = a % b; return r === 0 ? 0 : r;
    }
    const x = u ? BigInt.asUintN(64, toBig(a)) : BigInt.asIntN(64, toBig(a)), y = u ? BigInt.asUintN(64, toBig(b)) : BigInt.asIntN(64, toBig(b));
    if (y === 0n) fail("UXB_MOD_ZERO", "modulo by zero");
    return wrapW(x % y, u);
  };
  // Tamsayi us: negatif us 1/(a^n) degerinin sifira dogru kesilmis halidir (0 tabani sifira bolme).
  const pow64 = (a, b, u) => {
    const x = toBig(a), y = toBig(b);
    if (y >= 0n) return wrapW(x ** y, u);
    if (x === 0n) fail("UXB_DIV_ZERO", "division by zero");
    if (x === 1n) return 1;
    if (x === -1n) return (y % 2n === 0n) ? 1 : wrapW(-1n, u);
    return 0;
  };
  // Bit islemleri BigInt uzerinde tanimlidir; sonuc hibrit bicime normalize edilir.
  const bit64 = (b, u) => wrapW(b, u);
// R2 v5 §7: kind 0 SHL, 1 aritmetik SHR, 2 mantiksal SHR; eksi miktar yonu cevirir; 64 ve ustu: 0 / isaret dolgusu.
// S-835: I32/U32 tamsayi ussu moduler (kare-carp, her adimda genislige sarar); negatif us kesilmis 1/(a^n).
const powWrap = (a, b, bits, uns) => {
  let e = Math.trunc(Number(b));
  const base = BigInt(Math.trunc(Number(a)));
  if (e < 0) {
    if (base === 0n) throw new Error("UXB_DIV_ZERO: division by zero");
    if (base === 1n) return 1;
    if (base === -1n) return (e % 2 === 0) ? 1 : -1;
    return 0;
  }
  const wrap = (x) => (uns ? BigInt.asUintN(bits, x) : BigInt.asIntN(bits, x));
  let r = 1n, m = wrap(base), k = BigInt(e);
  while (k > 0n) { if (k & 1n) r = wrap(r * m); m = wrap(m * m); k >>= 1n; }
  return Number(r);
};
const shiftBig = (v, n, kind, uns) => {
  let x = toBig(v), c = toBig(n);
  if (c < 0n) { c = -c; kind = kind === 0 ? (uns ? 2 : 1) : 0; }
  if (kind === 1) return BigInt.asIntN(64, x) >> (c > 63n ? 63n : c);
  if (c > 63n) return 0n;
  return kind === 2 ? BigInt.asUintN(64, x) >> c : BigInt.asIntN(64, x) << c;
};
  // AND/OR/XOR/NOT: iki islenen int32 araligindaysa JS 32 bit islemi 64 bit iki tumleyen sonucuyla aynidir
  // (isaret uzatmasi tutarli); isaretsiz sonuc negatifse ya da islenen genisse BigInt yolu.
  const i32 = (v) => typeof v === "number" && (v | 0) === v;
  const and64 = (a, b, u) => { if (i32(a) && i32(b)) { const r = a & b; if (!u || r >= 0) return r; } return wrapW(toBig(a) & toBig(b), u); };
  const or64 = (a, b, u) => { if (i32(a) && i32(b)) { const r = a | b; if (!u || r >= 0) return r; } return wrapW(toBig(a) | toBig(b), u); };
  const xor64 = (a, b, u) => { if (i32(a) && i32(b)) { const r = a ^ b; if (!u || r >= 0) return r; } return wrapW(toBig(a) ^ toBig(b), u); };
  const not64 = (a, u) => { if (i32(a)) { const r = ~a; if (!u || r >= 0) return r; } return wrapW(~toBig(a), u); };
  const formatF32 = (value) => formatSignificantNumber(Math.fround(Number(value)), 7);

  const uxb = {
    contractVersion: CONTRACT_VERSION,
    autoRun: true,
    provider: Object.freeze({ name: "unbound", version: "0", capabilities: [] }),
    exports: Object.create(null),
    system: {},
    file: {},
    net: {},
    storage: {},
    audio: {},
    input: {},
    ai: {},
    wasm: {},
  };

  const advanceCursor = text => {
    for (const ch of text) {
      if (ch === "\n") { state.cursor.row++; state.printColumn = 0; }
      else if (ch === "\r") state.printColumn = 0;
      else if (ch === "\t") state.printColumn += 8 - state.printColumn % 8;
      else if (ch === "\b") state.printColumn = Math.max(0, state.printColumn - 1);
      else if (ch.codePointAt(0) >= 32 && ch !== "\x7f") state.printColumn++;
    }
    state.cursor.col = state.printColumn + 1;
  };

  uxb.console = {
    setSink(sink) {
      if (!sink || (typeof sink.write !== "function" && typeof sink.writeLine !== "function")) {
        return fail("UXB_BAD_CONSOLE_SINK", "console sink must provide write or writeLine");
      }
      state.sink = sink;
      return 1;
    },
    print(...args) {
      const text = args.map(value => formatNumber(value)).join(" ");
      state.pending += text;
      advanceCursor(text);
      if (state.sink && typeof state.sink.write === "function") state.sink.write(text);
      else if (!state.sink && typeof process !== "undefined" && process.stdout) process.stdout.write(text);
      return text;
    },
    println(...args) {
      const text = args.map(value => formatNumber(value)).join(" ");
      const line = state.pending + text;
      state.pending = "";
      advanceCursor(text + "\n");
      state.out.push(line);
      if (state.sink && typeof state.sink.write === "function") {
        state.sink.write(text + "\n");
      } else if (!state.sink && typeof process !== "undefined" && process.stdout) {
        // S-776 (2026-12-12): stdout of a host process gets the platform newline (CRLF on Windows), as the
        // AST/MIR interpreters and native x64 write it; sinks (browser, host) keep receiving "\n".
        process.stdout.write(text + (process.platform === "win32" ? "\r\n" : "\n"));
      } else if (state.sink && typeof state.sink.writeLine === "function") {
        state.sink.writeLine(line);
      } else if (typeof globalObject.console !== "undefined" && typeof globalObject.console.log === "function") {
        globalObject.console.log(line);
      }
      return line;
    },
    separator(kind) {
      return this.print(kind === "comma" ? " ".repeat(14 - state.printColumn % 14) : " ");
    },
    formatF32,
    clear() {
      state.out.length = 0;
      state.pending = "";
      state.printColumn = 0;
      state.cursor = { row: 1, col: 1 };
      if (state.sink && typeof state.sink.clear === "function") state.sink.clear();
      else if (typeof process !== "undefined" && process.stdout?.isTTY) process.stdout.write("\x1b[2J\x1b[H");
      return 0;
    },
    lines() {
      return state.out.slice();
    },
  };

  // S-363: an emitted browser bundle owns its page output surface.  Install
  // the default DOM sink before the generated entry point can auto-run.  Keep
  // the legacy `uxb-console` id as a compatibility target for older shells;
  // Node/QuickJS remain unchanged because they do not expose `document`.
  if (globalObject.document && typeof globalObject.document.getElementById === "function") {
    const output = globalObject.document.getElementById("ux-output")
      || globalObject.document.getElementById("uxb-console");
    if (output) {
      uxb.console.setSink({
        write(text) {
          output.textContent += String(text);
        },
        clear() {
          output.textContent = "";
        },
      });
    }
  }

  uxb.time = {
    now: () => Date.now(),
    // S-624: TIMER = yerel gece yarisindan beri gecen kesirli saniye (tum motorlarda ayni tanim, src/common/uxb_clock.fbs).
    timer: () => { const d = new Date(); return d.getHours() * 3600 + d.getMinutes() * 60 + d.getSeconds() + d.getMilliseconds() / 1000; },
  };

  uxb.random = {
    seed(value = Date.now()) {
      return rngSeed(value);
    },
    u32() {
      return Math.floor(rngNext() * 4294967296) >>> 0;
    },
    next() {
      return rngNext();
    },
  };

  uxb.lang = {
    typeOf(value) {
      if (Array.isArray(value)) return "ARRAY";
      if (value === null || value === undefined) return "VOID";
      if (typeof value === "bigint") return "BIGINT";
      if (typeof value === "number") return "NUMBER";
      if (typeof value === "string") return "STRING";
      if (typeof value === "boolean") return "BOOLEAN";
      if (typeof value === "function") return "FUNCTION";
      return String(typeof value).toUpperCase();
    },
    sizeOf(name) {
      const key = String(name || "").toUpperCase();
      const sizes = {
        I8: 1, U8: 1, BYTE: 1, BOOLEAN: 1,
        I16: 2, U16: 2,
        I32: 4, U32: 4, F32: 4,
        I64: 8, U64: 8, F64: 8, PTR: 8, STRPTR: 8, OBJECT: 8,
        ANY: 16, VARIANT: 16, BIGINT: 16, BIGF: 32, BIGD: 32, BALL: 1,
      };
      if (!(key in sizes)) return fail("UXB_SIZEOF_LAYOUT_MISSING", `SIZEOF layout missing: ${key}`);
      return sizes[key];
    },
    offsetOf() {
      return fail("UXB_OFFSETOF_METADATA_REQUIRED", "OFFSETOF requires emitted layout metadata");
    },
    pointerOf() {
      return fail("UXB_POINTER_UNAVAILABLE", "pointer values are not available on the JavaScript target");
    },
    builtin(name, args = []) {
      const op = String(name || "").toUpperCase();
      const a = Array.isArray(args) ? args : [];
      switch (op) {
        case "ABS": return typeof a[0] === "bigint" ? (a[0] < 0n ? -a[0] : a[0]) : Math.abs(Number(a[0] ?? 0));
        case "SQR":
        case "SQRT": return Math.sqrt(Number(a[0] ?? 0));
        case "SIN": return Math.sin(Number(a[0] ?? 0));
        case "COS": return Math.cos(Number(a[0] ?? 0));
        case "TAN": return Math.tan(Number(a[0] ?? 0));
        case "ATN": return Math.atan(Number(a[0] ?? 0));
        case "LOG": return Math.log(Number(a[0] ?? 0));
        case "EXP": return Math.exp(Number(a[0] ?? 0));
        case "FIX": return typeof a[0] === "bigint" ? a[0] : Math.trunc(Number(a[0] || 0));
        case "INT": return typeof a[0] === "bigint" ? a[0] : Math.floor(Number(a[0] || 0));
        case "ROUND":
        case "ROUND_EVEN":
        case "ROUND_AWAY":
        case "ROUND_TRUNC":
        case "ROUND_FLOOR":
        case "ROUND_CEIL": {
          if (typeof a[0] === "bigint") return a[0];
          const value = Number(a[0] || 0);
          const modeName = String(op).toUpperCase();
          const mode = modeName === "ROUND_AWAY" ? 1 : modeName === "ROUND_TRUNC" ? 2 : modeName === "ROUND_FLOOR" ? 3 : modeName === "ROUND_CEIL" ? 4 : Number(a[1] ?? 0);
          if (mode === 2) return Math.trunc(value);
          if (mode === 3) return Math.floor(value);
          if (mode === 4) return Math.ceil(value);
          const lower = Math.floor(value);
          const fraction = value - lower;
          return fraction < 0.5 ? lower : fraction > 0.5 ? lower + 1 : (mode === 1 ? (value < 0 ? lower : lower + 1) : (lower % 2 === 0 ? lower : lower + 1));
        }
        case "CINT":
        case "CLNG": {
          if (typeof a[0] === "bigint") return a[0];
          const value = Number(a[0] || 0);
          const lower = Math.floor(value);
          const fraction = value - lower;
          return fraction < 0.5 ? lower : fraction > 0.5 ? lower + 1 : lower % 2 === 0 ? lower : lower + 1;
        }
        case "CSNG": return Math.fround(Number(a[0] ?? 0));
        case "CDBL": return Number(a[0] ?? 0);
        case "VAL": return uxbVal(a[0]);
        case "SGN": return typeof a[0] === "bigint" ? (a[0] > 0n ? 1 : a[0] < 0n ? -1 : 0) : Math.sign(Number(a[0] || 0));
        // TIP-P1b: BOOLEAN -1/0; BigInt and integer Numbers are never NaN/Inf.
        // TIP-P2b: tipli parse ic yuzeyi (semantic uretilmis yardimcilar cagirir). I64/U64 S-085 hibrit
        // tasiyicisiyla (ux.i64/u64: guvenli aralikta Number, disinda BigInt) tam; digerleri Number.
        case "_UXB_VAL_STATUS": return uxbParseNum.raw(a[0], Number(a[1]), Number(a[2]))[0];
        case "_UXB_VALI8_VALUE":
        case "_UXB_VALU8_VALUE":
        case "_UXB_VALI16_VALUE":
        case "_UXB_VALU16_VALUE":
        case "_UXB_VALI32_VALUE":
        case "_UXB_VALU32_VALUE":
        case "_UXB_VALI64_VALUE":
        case "_UXB_VALU64_VALUE":
        case "_UXB_VALF32_VALUE":
        case "_UXB_VALF64_VALUE":
          { const k = { _UXB_VALI8_VALUE: 1, _UXB_VALU8_VALUE: 2, _UXB_VALI16_VALUE: 3, _UXB_VALU16_VALUE: 4, _UXB_VALI32_VALUE: 5, _UXB_VALU32_VALUE: 6, _UXB_VALI64_VALUE: 7, _UXB_VALU64_VALUE: 8, _UXB_VALF32_VALUE: 9, _UXB_VALF64_VALUE: 10 }[op]; const r = uxbParseNum(a[0], k, Number(a[1])); return r[0] ? 0 : k === 7 ? i64(r[1]) : k === 8 ? u64(r[1]) : Number(r[1]); }
        case "ISNAN": return typeof a[0] === "number" && Number.isNaN(a[0]) ? -1 : 0;
        case "ISINF": return a[0] === Infinity || a[0] === -Infinity ? -1 : 0;
        case "ISFINITE": return typeof a[0] === "bigint" || Number.isFinite(Number(a[0])) ? -1 : 0;
        case "RND": return uxb.random.next();
        case "TIMER": return uxb.time.timer();
        case "CSRLIN": return state.cursor.row;
        case "POS": return state.cursor.col;
        case "ASC": { const s = String(a[0] ?? ""); if (s.length === 0) throw new Error("ASC empty string"); return s.codePointAt(0); } // S-841: ilk kod noktasi
        case "CHR": { const cp = Number(a[0] || 0); if (!Number.isInteger(cp) || cp < 0 || cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) throw new Error("UXB_CHR_RANGE: CHR code point must be 0..&H10FFFF and not a surrogate"); return String.fromCodePoint(cp); } // S-841
        case "STR": return formatNumber(a[0]);
        case "LEN": {
          if (a.length === 1 && Array.isArray(a[0])) return a[0].length;
          const lenSelector = a.length >= 2 ? String(a[0] ?? "UTF8").toUpperCase() : "UTF8";
          const lenValue = a.length >= 2 ? (a[1] ?? "") : (a[0] ?? "");
          const lenText = textString(lenValue);
          if (lenSelector === "UTF16") return lenText.length;
          if (lenSelector === "UTF32" || lenSelector === "CODEPOINT" || lenSelector === "GRAPHEME") return Array.from(lenText).length;
          if (lenSelector === "ASCII") { for (const ch of lenText) if (ch.codePointAt(0) > 127) return fail("UXB_LEN_ASCII", "LEN ASCII selector requires ASCII text"); return lenText.length; }
          if (lenSelector === "UTF8" || lenSelector === "BYTES") return textBytes(lenValue).length;
          return fail("UXB_LEN_SELECTOR", `unknown LEN selector: ${lenSelector}`);
        }
        // S-107: FOR EACH over a STRING walks Unicode CODE POINTS. JS strings are UTF-16, so a code
        // point outside the BMP is a surrogate PAIR (2 code units); CPLEN(s, pos) is the width (in
        // code units, matching LEN/MID's own unit) of the code point starting at 0-based unit pos.
        // S-807: CPLEN(s) / LEN(CODEPOINT, s) -> number of Unicode code points.
        case "CPCOUNT": return Array.from(String(a[0] ?? "")).length;
        // R2 D-056/057: grafem kumesi sayisi Unicode'un kendi bolutleyicisiyle; saglayici yoksa acik hata.
        case "GRAPHEMECOUNT": {
          if (typeof Intl === "undefined" || typeof Intl.Segmenter !== "function") fail("UXB_GRAPHEME_PROVIDER_MISSING", "LEN(GRAPHEME) needs Intl.Segmenter");
          let n = 0;
          for (const _ of new Intl.Segmenter("und", { granularity: "grapheme" }).segment(String(a[0] ?? ""))) n++;
          return n;
        }
        // R2 v5: metin ROL/ROR/SHL/SHR grafem birimiyle (0 ROL, 1 ROR, 2 SHL, 3 SHR); negatif miktar yonu cevirir; bosluk dolgusu.
        case "TEXTROL": case "TEXTROR": case "TEXTSHL": case "TEXTSHR": {
          if (typeof Intl === "undefined" || typeof Intl.Segmenter !== "function") fail("UXB_GRAPHEME_PROVIDER_MISSING", "text ROL/ROR/SHL/SHR needs Intl.Segmenter");
          const g = Array.from(new Intl.Segmenter("und", { granularity: "grapheme" }).segment(String(a[0] ?? "")), (x) => x.segment);
          let amt = Math.trunc(Number(a[1] || 0));
          let kind = ["TEXTROL", "TEXTROR", "TEXTSHL", "TEXTSHR"].indexOf(op);
          if (amt < 0) { amt = -amt; kind = kind === 0 ? 1 : kind === 1 ? 0 : kind === 2 ? 3 : 2; }
          const n = g.length;
          if (n === 0) return "";
          if (kind === 0 || kind === 1) {
            let k = amt % n;
            if (kind === 1) k = (n - k) % n;
            return g.slice(k).join("") + g.slice(0, k).join("");
          }
          if (amt >= n) return " ".repeat(n);
          if (kind === 2) return g.slice(amt).join("") + " ".repeat(amt);
          return " ".repeat(amt) + g.slice(0, n - amt).join("");
        }
        case "CPLEN": {
          const cpSource = String(a[0] ?? "");
          const cpPos = Number(a[1] || 0);
          if (cpPos < 0 || cpPos >= cpSource.length) return 1;
          const lead = cpSource.charCodeAt(cpPos);
          if (lead >= 0xd800 && lead <= 0xdbff && cpPos + 1 < cpSource.length) {
            const trail = cpSource.charCodeAt(cpPos + 1);
            if (trail >= 0xdc00 && trail <= 0xdfff) return 2;
          }
          return 1;
        }
        // S-290: konum/uzunluk gecerliligi derleyicide (semantic_text_args.fbs) denetlenir; burada 0 gecerli bir
        // degerdir ve `|| varsayilan` ile yutulmaz (MID(s, i, 0) = "").
        case "LEFT": return byteText(textBytes(a[0] ?? "").slice(0, Math.max(0, Number(a[1] ?? 0))));
        case "RIGHT": {
          const source = textBytes(a[0] ?? "");
          const count = Number(a[1] ?? 0);
          return count <= 0 ? byteText(new Uint8Array(0)) : byteText(source.slice(Math.max(0, source.length - count)));
        }
        case "MID": {
          const source = textBytes(a[0] ?? "");
          const start = Math.max(0, Number(a[1] ?? 1) - 1);
          return a.length >= 3 ? byteText(source.slice(start, start + Math.max(0, Number(a[2])))) : byteText(source.slice(start));
        }
        case "INSTR": {
          // INSTR(metin, aranan) ya da INSTR(baslangic, metin, aranan); S-247: baslangic eskiden metin sanilip yok sayiliyordu.
          const instrHasStart = a.length >= 3;
          const instrFrom = instrHasStart ? Math.max(1, Number(a[0] || 1)) : 1;
          const instrHay = textBytes(a[instrHasStart ? 1 : 0] ?? "");
          const instrNeedle = textBytes(a[instrHasStart ? 2 : 1] ?? "");
          // S-292: bos aranan baslangicta eslesir, baslangic > LEN+1 ise 0 (src/common/uxb_text_instr.fbs sozlesmesi).
          if (instrNeedle.length === 0) return instrFrom <= instrHay.length + 1 ? instrFrom : 0;
          const startByte = instrFrom - 1;
          for (let i = startByte; i + instrNeedle.length <= instrHay.length; i++) {
            let equal = true;
            for (let j = 0; j < instrNeedle.length; j++) if (instrHay[i + j] !== instrNeedle[j]) { equal = false; break; }
            if (equal) return i + 1;
          }
          return 0;
        }
        // S-857 (Claude 2026-12-29): ASCII-only case mapping, the same bytes as MIR, x64 and WASM.
        case "LCASE": return String(a[0] ?? "").replace(/[A-Z]/g, (c) => c.toLowerCase());
        case "UCASE": return String(a[0] ?? "").replace(/[a-z]/g, (c) => c.toUpperCase());
        // S-824: TRIM ailesi yalniz bosluk (CHR(32)) kirpar; sekme/satir sonu korunur (AST/MIR/native ile ayni).
        case "LTRIM": return String(a[0] ?? "").replace(/^ +/, "");
        case "RTRIM": return String(a[0] ?? "").replace(/ +$/, "");
        case "TRIM": return String(a[0] ?? "").replace(/^ +| +$/g, "");
        case "SPACE": return " ".repeat(Math.max(0, Math.trunc(Number(a[0] || 0)))); // S-823: n <= 0 -> "" (MIR/native ile ayni)
        case "STRING": {
          const count = Number(a[0]);
          if (!Number.isInteger(count) || count < 0 || count > 65535)
            return fail("UXB_STRING_COUNT", "STRING count must be between 0 and 65535");
          const code = typeof a[1] === "string" ? a[1].charCodeAt(0) : Number(a[1]);
          if (!Number.isInteger(code) || code < 0 || code > 255)
            return fail("UXB_STRING_CODE", "STRING char code range error or empty text");
          return String.fromCharCode(code).repeat(count);
        }
        case "HEX": { let q = typeof a[0] === "bigint" ? a[0] : BigInt(Math.trunc(Number(a[0] || 0))); if (q < 0n) q = BigInt.asUintN(64, q); return q.toString(16).toUpperCase(); }
        case "OCT": { let q = typeof a[0] === "bigint" ? a[0] : BigInt(Math.trunc(Number(a[0] || 0))); if (q < 0n) q = BigInt.asUintN(64, q); return q.toString(8); }
        case "BIN": { let q = typeof a[0] === "bigint" ? a[0] : BigInt(Math.trunc(Number(a[0] || 0))); if (q < 0n) q = BigInt.asUintN(64, q); return q.toString(2); }
        case "ROL": return ((a[0] << a[1]) | (a[0] >>> (32 - a[1]))) | 0;
        case "ROR": return ((a[0] >>> a[1]) | (a[0] << (32 - a[1]))) | 0;
        case "POW": return Math.pow(Number(a[0] ?? 0), Number(a[1] ?? 0));
        case "BIGINIT": {
          const kind = String(a[0] ?? "").toUpperCase();
          const value = String(a[1] ?? "0");
          if (kind === "BIGI" || kind === "BIGINT") {
            // S-778: the same rule and words as GMP on the other engines: only an optionally signed decimal integer.
            const source = value.trim();
            if (!/^[+-]?\d+$/.test(source)) return fail("UXB_BIG_VALUE", `BIGINIT rejected value for BIGI: ${source}`);
            return BigInt(source);
          }
          return fail("UXB_BIG_RUNTIME_REQUIRED", `BIGINIT ${kind} requires a real external precision runtime`);
        }
        case "RATIONAL.FROM_I64": return rational(Number(a[0] ?? 0), 1);
        case "RATIONAL.FROM_PAIR": { const n = Number(a[0] ?? 0), d = Number(a[1] ?? 0); if (d === 0) return fail("UXB_INTERP_ERR_DIV_ZERO", "RATIONAL.FROM_PAIR divide by zero"); return rational(n, d); }
        case "RATIONAL.ADD": { const x = a[0]?.__uxbRational ? a[0] : { n: Number(a[0] ?? 0), d: 1 }, y = a[1]?.__uxbRational ? a[1] : { n: Number(a[1] ?? 0), d: 1 }; return rational(x.n * y.d + y.n * x.d, x.d * y.d); }
        case "RATIONAL.SUB": { const x = a[0]?.__uxbRational ? a[0] : { n: Number(a[0] ?? 0), d: 1 }, y = a[1]?.__uxbRational ? a[1] : { n: Number(a[1] ?? 0), d: 1 }; return rational(x.n * y.d - y.n * x.d, x.d * y.d); }
        case "RATIONAL.MUL": { const x = a[0]?.__uxbRational ? a[0] : { n: Number(a[0] ?? 0), d: 1 }, y = a[1]?.__uxbRational ? a[1] : { n: Number(a[1] ?? 0), d: 1 }; return rational(x.n * y.n, x.d * y.d); }
        case "RATIONAL.DIV": { const x = a[0]?.__uxbRational ? a[0] : { n: Number(a[0] ?? 0), d: 1 }, y = a[1]?.__uxbRational ? a[1] : { n: Number(a[1] ?? 0), d: 1 }; if (y.n === 0) return fail("UXB_INTERP_ERR_DIV_ZERO", "RATIONAL.DIV divide by zero"); return rational(x.n * y.d, x.d * y.n); }
        case "RATIONAL.EQ": { const x = a[0]?.__uxbRational ? a[0] : { n: Number(a[0] ?? 0), d: 1 }, y = a[1]?.__uxbRational ? a[1] : { n: Number(a[1] ?? 0), d: 1 }; return x.n * y.d === y.n * x.d ? -1 : 0; }
        case "RATIONAL.NE": { const x = a[0]?.__uxbRational ? a[0] : { n: Number(a[0] ?? 0), d: 1 }, y = a[1]?.__uxbRational ? a[1] : { n: Number(a[1] ?? 0), d: 1 }; return x.n * y.d !== y.n * x.d ? -1 : 0; }
        case "RATIONAL.LT": { const x = a[0]?.__uxbRational ? a[0] : { n: Number(a[0] ?? 0), d: 1 }, y = a[1]?.__uxbRational ? a[1] : { n: Number(a[1] ?? 0), d: 1 }; return x.n * y.d < y.n * x.d ? -1 : 0; }
        case "RATIONAL.LE": { const x = a[0]?.__uxbRational ? a[0] : { n: Number(a[0] ?? 0), d: 1 }, y = a[1]?.__uxbRational ? a[1] : { n: Number(a[1] ?? 0), d: 1 }; return x.n * y.d <= y.n * x.d ? -1 : 0; }
        case "RATIONAL.GT": { const x = a[0]?.__uxbRational ? a[0] : { n: Number(a[0] ?? 0), d: 1 }, y = a[1]?.__uxbRational ? a[1] : { n: Number(a[1] ?? 0), d: 1 }; return x.n * y.d > y.n * x.d ? -1 : 0; }
        case "RATIONAL.GE": { const x = a[0]?.__uxbRational ? a[0] : { n: Number(a[0] ?? 0), d: 1 }, y = a[1]?.__uxbRational ? a[1] : { n: Number(a[1] ?? 0), d: 1 }; return x.n * y.d >= y.n * x.d ? -1 : 0; }
        default:
          return fail("UXB_JS_BUILTIN_UNSUPPORTED", `unsupported uXBasic builtin on JavaScript target: ${op}`);
      }
    },
  };

  // S-097/S-101: validate JS integer bounds before allocation, preserve,
  // or address calculation.  Bitwise 32-bit coercion is never valid here.
  const checkedArrayShape = (length, lower, allowEmpty) => {
    const n = Number(length), lo = Number(lower);
    if (!Number.isSafeInteger(n) || n < (allowEmpty ? 0 : 1) || n > 268435455) {
      return fail("UXB_ARRAY_SIZE", "array invalid length");
    }
    if (!Number.isSafeInteger(lo) || lo > Number.MAX_SAFE_INTEGER - (n - 1) || lo < Number.MIN_SAFE_INTEGER - (n - 1)) {
      return fail("UXB_ARRAY_BOUNDS", "array lower/upper bound is not a safe integer");
    }
    return { n, lo };
  };
  const arrayBounds = (array) => {
    if (!Array.isArray(array)) return fail("UXB_ARRAY_TARGET_MISSING", "array target is not an array");
    const lo = Number(array.__uxbLower ?? 0);
    if (!Number.isSafeInteger(lo) || lo > Number.MAX_SAFE_INTEGER - (array.length - 1) || lo < Number.MIN_SAFE_INTEGER - (array.length - 1)) {
      return fail("UXB_ARRAY_BOUNDS", "array lower/upper bound is not a safe integer");
    }
    return { lo, hi: lo + array.length - 1 };
  };
  const arrayIndex = (array, index) => {
    const bounds = arrayBounds(array);
    const ix = Number(index);
    if (!Number.isSafeInteger(ix)) return fail("UXB_ARRAY_INDEX", "array index out of bounds");
    const offset = ix - bounds.lo;
    if (!Number.isSafeInteger(offset) || offset < 0 || offset >= array.length) {
      return fail("UXB_ARRAY_INDEX", "array index out of bounds");
    }
    return offset;
  };

  uxb.data = {
    _dataItems: [],
    _dataLabels: Object.create(null),
    _dataCursor: 0,
    dataAppend(label, ...values) {
      const key = String(label ?? "").toUpperCase();
      if (key) this._dataLabels[key] = this._dataItems.length;
      this._dataItems.push(...values);
      return 0;
    },
    dataRead(...targets) {
      if (this._dataCursor + targets.length > this._dataItems.length) return fail("UXB_DATA_EXHAUSTED", "UXB_DATA_EXHAUSTED");
      const values = this._dataItems.slice(this._dataCursor, this._dataCursor + targets.length);
      this._dataCursor += targets.length;
      return values;
    },
    dataRestore(label = "") {
      const key = String(label ?? "").toUpperCase();
      if (!key) { this._dataCursor = 0; return 0; }
      if (!(key in this._dataLabels)) return fail("UXB_DATA_LABEL_UNKNOWN", "UXB_DATA_LABEL_UNKNOWN: " + key);
      this._dataCursor = this._dataLabels[key];
      return 0;
    },
    arrayNew(length = 0, fill = 0, lower = 0) {
      const { n, lo } = checkedArrayShape(length, lower, true);
      const arr = Array(n).fill(fill);
      arr.__uxbLower = lo;
      return arr;
    },
    arrayResize(array, length, fill = 0, lower = 0, preserve = false) {
      if (!Array.isArray(array)) return fail("UXB_ARRAY_TARGET_MISSING", "REDIM target is not an array");
      const { n, lo } = checkedArrayShape(length, lower, true) /* S-385: REDIM a(-1) / ERASE a empties the array */;
      const { lo: oldLo, hi: oldHi } = arrayBounds(array);
      // Construct the replacement before mutating the original descriptor.
      const next = Array(n).fill(fill);
      if (preserve) {
        const first = Math.max(lo, oldLo), last = Math.min(lo + n - 1, oldHi);
        for (let i = first; i <= last; i++) next[i-lo] = array[i-oldLo];
      }
    // REF aliases keep the old array generation alive; REDIM returns a replacement.
    if ((array.__uxbRefCount|0) > 0) { array.__uxbRefStale = true; next.__uxbLower = lo; return next; }
    // Preserve descriptor identity for forwarded array parameters.
      array.length = n;
      for (let i = 0; i < n; i++) array[i] = next[i];
      array.__uxbLower = lo;
      return array;
    },
    arrayLoad(array, index) {
      const i = arrayIndex(array, index);
      return array[i] ?? 0;
    },
    arrayStore(array, index, value) {
      const i = arrayIndex(array, index);
      array[i] = value;
      return value;
    },
    inlineFieldStore(root, index, field, value, lower, count, type) {
      const i = Number(index) - Number(lower);
      if (i < 0 || i >= Number(count)) return fail("UXB_REF_BOUNDS", "REF index out of bounds: " + field);
      const key = String(root).toUpperCase() + "." + String(field).toUpperCase();
      if (!this._inlineFields) this._inlineFields = Object.create(null);
      if (!this._inlineFields[key]) this._inlineFields[key] = Array(Number(count)).fill(String(type).toUpperCase().indexOf("STRING") >= 0 ? "" : 0);
      this._inlineFields[key][i] = String(type).toUpperCase().indexOf("STRING") >= 0 ? String(value) : value;
      return value;
    },
    // S-332: byte offset of an element of an array field inside a UNION (checked like any inline field index).
    unionIndexOffset(index, lower, count, stride, field) {
      const i = Number(index) - Number(lower);
      if (i < 0 || i >= Number(count)) return fail("UXB_REF_BOUNDS", "REF index out of bounds: " + field);
      return i * Number(stride);
    },
    inlineFieldLoad(root, index, field, lower, count, type) {
      const i = Number(index) - Number(lower);
      if (i < 0 || i >= Number(count)) return fail("UXB_REF_BOUNDS", "REF index out of bounds: " + field);
      const key = String(root).toUpperCase() + "." + String(field).toUpperCase();
      if (!this._inlineFields) this._inlineFields = Object.create(null);
      // S-800: an element never written reads as the zero value of its type ("" for STRING, 0 otherwise).
      if (!this._inlineFields[key]) this._inlineFields[key] = Array(Number(count)).fill(String(type).toUpperCase().indexOf("STRING") >= 0 ? "" : 0);
      return this._inlineFields[key][i] === undefined ? 0 : this._inlineFields[key][i];
    },
    inlineFieldRef(root, field, lower, count) {
      return { __uxbInlineRef: true, root, field, lower: Number(lower), count: Number(count) };
    },
    arrayFieldRecord(array, index) {
      if (array && array.__uxbRefStale) return fail("UXB_REF_STALE", "stale REF after REDIM");
      let record = this.arrayLoad(array, index);
      if (record === 0) { record = {}; this.arrayStore(array, index, record); }
      if (!record || typeof record !== "object") return fail("UXB_RECORD_ARRAY_TYPE", "inline record expected");
      return record;
    },
    arrayFieldLoad(array, index, field, offset, width, type) {
      const record = this.arrayFieldRecord(array, index);
      // Inline TYPE text fields contain immutable strings, not numeric union bytes.
      if (String(type).toUpperCase().replace(/^TYPE_/, "") === "STRING") return record[field] ?? "";
      return uxb.object.unionFieldLoad(record, field, offset, width, type);
    },
    arrayFieldStore(array, index, field, value, offset, width, type) {
      const record = this.arrayFieldRecord(array, index);
      if (String(type).toUpperCase().replace(/^TYPE_/, "") === "STRING") return record[field] = String(value);
      const stored = uxb.object.unionFieldStore(record, field, value, offset, width, type);
      record[field] = stored;
      return stored;
    },
    refAlias(array) {
      if (!Array.isArray(array)) return fail("UXB_REF_TARGET_MISSING", "REF requires an array");
      array.__uxbRefCount = (array.__uxbRefCount|0) + 1; return array;
    },
    // S-765 (2026-12-12): ERASE(a) is an UNALLOCATED DIM: the variable gets a fresh empty array. The old
    // array object may still be held by a REF alias or a forwarded array parameter; emptying it makes every
    // later access through such a holder fail with "array index out of bounds" (as on the other engines)
    // instead of reading/writing storage the program has released.
    arrayRelease(array) {
      if (Array.isArray(array)) { array.length = 0; }
      return 0;
    },
    // S-101: LBOUND/UBOUND of an array whose bounds exist only at run time (REDIM'd array,
    // `arr AS T[]` parameter). Compile-time bounds are folded to constants by the lowering.
    arrayLBound(array) {
      return arrayBounds(array).lo;
    },
    arrayUBound(array) {
      return arrayBounds(array).hi;
    },
    memoryRefArray(array, elementBytes = 8) {
      if (!Array.isArray(array)) return fail("UXB_ARRAY_MEMORY_REF", "memoryRefArray requires an array");
      const w = Number(elementBytes)|0; if (![1,2,4,8].includes(w)) return fail("UXB_ARRAY_MEMORY_REF_WIDTH", `unsupported array memory width: ${w}`);
      return { __uxbMemoryRef: "ARRAY", array, elementBytes: w, byteLength: array.length*w };
    },
  };

  // Collections use stable runtime handles so generated JS, browser and
  // native-facing host calls share one LIST/DICT/SET contract.
  uxb.collections = {
    nextId: 1,
    values: new Map(),
    create(kind = "LIST") {
      const id = `c${this.nextId++}`;
      const k = String(kind || "LIST").toUpperCase();
      this.values.set(id, { kind: k, value: k === "DICT" ? new Map() : k === "SET" ? new Set() : [] });
      return id;
    },
    op(op, id, ...args) {
      const c = this.values.get(String(id));
      if (!c) return fail("UXB_COLLECTION_MISSING", `collection not found: ${id}`);
      const o = String(op || "").toUpperCase();
      if (c.kind === "LIST") {
        // S-652: degistirici islemler (ADD/PUSH/SET/REMOVE/CLEAR) basarida dilin DOGRU degeri -1'i dondurur (AST, MIR, x64 ile ayni);
        // gecersiz dizin AST ve MIR gibi calisma anı hatasidir.
        if (o === "ADD" || o === "PUSH") { c.value.push(args[0]); return -1; }
        if (o === "GET") { const i = Number(args[0]); if (!Number.isSafeInteger(i) || i < 0 || i >= c.value.length) return fail("UXB_COLLECTION_INDEX", "LIST index out of range"); return c.value[i]; }
        if (o === "SET") {
          const i = Number(args[0]);
          if (!Number.isSafeInteger(i) || i < 0 || i >= c.value.length) return fail("UXB_COLLECTION_INDEX", "LIST index out of range");
          c.value[i] = args[1];
          return -1;
        }
        if (o === "REMOVE") {
          const i = Number(args[0]);
          if (!Number.isSafeInteger(i) || i < 0 || i >= c.value.length) return fail("UXB_COLLECTION_INDEX", "LIST index out of range");
          c.value.splice(i, 1);
          return -1;
        }
        if (o === "CLEAR") { c.value.length = 0; return -1; }
        if (o === "LEN") return c.value.length;
      } else if (c.kind === "DICT") {
        if (o === "SET") { c.value.set(String(args[0]), args[1]); return -1; }
        if (o === "GET") {
          const key = String(args[0]);
          if (!c.value.has(key)) return fail("UXB_COLLECTION_KEY", "DICT key not found");
          return c.value.get(key);
        }
        if (o === "KEYAT") { const i = Number(args[0]) | 0; const keys = Array.from(c.value.keys()); if (i < 0 || i >= keys.length) return fail("UXB_COLLECTION_INDEX", "DICT key index out of range"); return keys[i]; }
        if (o === "VALUEAT") { const i = Number(args[0]) | 0; const values = Array.from(c.value.values()); if (i < 0 || i >= values.length) return fail("UXB_COLLECTION_INDEX", "DICT value index out of range"); return values[i]; }
        if (o === "HAS") return c.value.has(String(args[0])) ? -1 : 0;   // S-569/S-246: dilde DOGRU = -1 (AST, MIR, x64 ile ayni)
        if (o === "REMOVE") { c.value.delete(String(args[0])); return -1; }   // DICTREMOVE: olmayan anahtar hata degil (SETREMOVE gibi)
        if (o === "CLEAR") { c.value.clear(); return -1; }
        if (o === "LEN") return c.value.size;
      } else if (c.kind === "SET") {
        if (o === "ADD") { c.value.add(args[0]); return -1; }
        if (o === "MEMBERAT") { const i = Number(args[0]) | 0; const values = Array.from(c.value.values()); if (i < 0 || i >= values.length) return fail("UXB_COLLECTION_INDEX", "SET member index out of range"); return values[i]; }
        if (o === "HAS") return c.value.has(args[0]) ? -1 : 0;   // S-569/S-246: dilde DOGRU = -1
        if (o === "REMOVE") { c.value.delete(args[0]); return -1; }
        if (o === "CLEAR") { c.value.clear(); return -1; }
        if (o === "LEN") return c.value.size;
      }
      return fail("UXB_COLLECTION_OP", `unsupported ${c.kind} operation: ${o}`);
    },
  };

  // K3 iterator ABI: handles are independent from collection handles; NEXT
  // always returns an explicit hasValue bit.
  uxb.iterators = {
    nextId: 1,
    values: new Map(),
    create(source, kind, policy = "LIVE") {
      const k = String(kind || "").toUpperCase();
      const baseKind = k.startsWith("ARRAY:") ? "ARRAY" : k;
      const p = String(policy || "LIVE").toUpperCase();
      if (p !== "LIVE" && p !== "SNAPSHOT") return fail("UXB_ITER_POLICY", `invalid iterator policy: ${policy}`);
      let values = [], keys = [], liveArray = null;
      if (baseKind === "STRING") values = Array.from(String(source ?? ""));
      else if (baseKind === "ARRAY") {
        if (!Array.isArray(source)) return fail("UXB_ITER_PROVIDER", "ARRAY source is not an array");
        if (p === "SNAPSHOT") values = Array.from(source);
        else liveArray = source;
      }
      else {
        const c = this._collection(source, baseKind);
        if (!c) return fail("UXB_ITER_PROVIDER", `unsupported iterator provider: ${baseKind}`);
        if (baseKind === "DICT") { keys = Array.from(c.value.keys()); values = Array.from(c.value.values()); }
        else if (baseKind === "SET") values = Array.from(c.value.values());
        else values = Array.from(c.value);
      }
      if (p === "SNAPSHOT") { values = values.slice(); keys = keys.slice(); }
      const id = `i${this.nextId++}`;
      this.values.set(id, { kind: baseKind, values, keys, liveArray, cursor: 0, closed: false, aux: 0 });
      return id;
    },
    _collection(id, kind) {
      const c = uxb.collections.values.get(String(id));
      return c && c.kind === kind ? c : null;
    },
    next(id) {
      const it = this.values.get(String(id));
      if (!it || it.closed) return fail("UXB_ITER_HANDLE", "invalid or closed iterator handle");
      if (it.kind === "ARRAY" && it.liveArray !== null) {
        if (it.cursor >= it.liveArray.length) return { hasValue: 0, value: 0 };
        return { hasValue: -1, value: it.liveArray[it.cursor++] };
      }
      if (it.cursor >= it.values.length) return { hasValue: 0, value: 0 };
      const n = it.cursor++;
      it.aux = it.kind === "DICT" ? it.values[n] : (it.kind === "SET" ? n : 0);
      return { hasValue: -1, value: it.kind === "DICT" ? it.keys[n] : it.values[n] };
    },
    aux(id) {
      const it = this.values.get(String(id));
      if (!it || it.closed) return fail("UXB_ITER_HANDLE", "invalid or closed iterator handle");
      return it.aux ?? 0;
    },
    close(id) {
      const it = this.values.get(String(id));
      if (!it) return 1;
      it.closed = true;
      return 1;
    },
  };

  uxb.memory = {
    size: 1048576,
    bytes: new Uint8Array(1048576),
    _isRef(value) { return !!(value && typeof value === "object" && value.__uxbMemoryRef === "ARRAY"); },
    _arrayBytes(ref) { const a=ref.array,w=ref.elementBytes|0,out=new Uint8Array(a.length*w),dv=new DataView(out.buffer); for(let i=0;i<a.length;i++){const v=a[i]??0,p=i*w;if(w===1)out[p]=Number(v)&255;else if(w===2)dv.setUint16(p,Number(v)&65535,true);else if(w===4)dv.setUint32(p,Number(v)>>>0,true);else if(w===8)dv.setBigUint64(p,BigInt(v),true);} return out; },
    _writeArrayBytes(ref,bytes) { const a=ref.array,w=ref.elementBytes|0,dv=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength); for(let i=0;i<a.length&&i*w<bytes.byteLength;i++){const p=i*w;if(w===1)a[i]=bytes[p];else if(w===2)a[i]=dv.getUint16(p,true);else if(w===4)a[i]=dv.getUint32(p,true);else if(w===8)a[i]=dv.getBigUint64(p,true);} return 1; },
    _mode(mode) {
      const m = String(mode || "AUTO").toUpperCase();
      if (m === "NATIVE") return fail("UXB_JS_NATIVE_MEMORY_UNAVAILABLE", "native process memory is unavailable on JavaScript target");
      return m === "VIRTUAL" ? "VIRTUAL" : "AUTO";
    },
    _range(addr, count) {
      const a = Number(addr); const n = Number(count);
      if (!Number.isSafeInteger(a) || !Number.isSafeInteger(n) || a < 0 || n < 0 || a > this.size || n > this.size - a) return fail("UXB_MEMORY_RANGE", `memory range out of bounds: ${a}+${n}`);
      return a;
    },
    load(mode, addr, width) {
      this._mode(mode); const w = Number(width);
      if (this._isRef(addr)) { const b = this._arrayBytes(addr); const dv = new DataView(b.buffer); if (w === 1) return b[0] ?? 0; if (w === 2) return dv.getUint16(0, true); if (w === 4) return dv.getUint32(0, true); if (w === 8) return dv.getBigUint64(0, true); return fail("UXB_MEMORY_WIDTH", `unsupported memory load width: ${width}`); }
      const a = this._range(addr, w); const dv = new DataView(this.bytes.buffer);
      if (w === 1) return this.bytes[a];
      if (w === 2) return dv.getUint16(a, true);
      if (w === 4) return dv.getUint32(a, true);
      if (w === 8) return dv.getBigUint64(a, true);
      return fail("UXB_MEMORY_WIDTH", `unsupported memory load width: ${width}`);
    },
    store(mode, addr, value, width) {
      this._mode(mode); const w = Number(width);
      if (this._isRef(addr)) { const b = new Uint8Array(w); const dv = new DataView(b.buffer); if (w === 1) b[0] = Number(value) & 255; else if (w === 2) dv.setUint16(0, Number(value) & 65535, true); else if (w === 4) dv.setUint32(0, Number(value) >>> 0, true); else if (w === 8) dv.setBigUint64(0, BigInt(value), true); else return fail("UXB_MEMORY_WIDTH", `unsupported memory store width: ${width}`); return this._writeArrayBytes(addr, b); }
      const a = this._range(addr, w); const dv = new DataView(this.bytes.buffer);
      if (w === 1) this.bytes[a] = Number(value) & 255;
      else if (w === 2) dv.setUint16(a, Number(value) & 65535, true);
      else if (w === 4) dv.setUint32(a, Number(value) >>> 0, true);
      else if (w === 8) dv.setBigUint64(a, BigInt(value), true);
      else return fail("UXB_MEMORY_WIDTH", `unsupported memory store width: ${width}`);
      return 1;
    },
    copy(mode, src, dst, count, width) {
      this._mode(mode); const n=Number(count)*Number(width); if(this._isRef(src)||this._isRef(dst)){const tmp=this._isRef(src)?this._arrayBytes(src).slice(0,n):this.bytes.slice(this._range(src,n),this._range(src,n)+n);if(this._isRef(dst))return this._writeArrayBytes(dst,tmp);const d=this._range(dst,n);this.bytes.set(tmp,d);return 1;} const s0=this._range(src,n),d0=this._range(dst,n);this.bytes.copyWithin(d0,s0,s0+n);return 1;
    },
    fill(mode, dst, value, count, width) {
      this._mode(mode); const w = Number(width); const n = Number(count); const total = n * w;
      if (this._isRef(dst)) { const b = new Uint8Array(total); const dv = new DataView(b.buffer); for (let i = 0; i < n; i++) { const p = i * w; if (w === 1) b[p] = Number(value) & 255; else if (w === 2) dv.setUint16(p, Number(value) & 65535, true); else if (w === 4) dv.setUint32(p, Number(value) >>> 0, true); else if (w === 8) dv.setBigUint64(p, BigInt.asUintN(64, BigInt(value)), true); else return fail("UXB_MEMORY_WIDTH", `unsupported memory fill width: ${width}`); } return this._writeArrayBytes(dst, b); }
      // S-821: MEMFILLQ (8 bayt) PEEKQ/POKEQ ile ayni BigInt yolunu kullanir.
      const d = this._range(dst, total); const dv = new DataView(this.bytes.buffer); const v = Number(value); const q = w === 8 ? BigInt.asUintN(64, BigInt(value)) : 0n;
      for (let i = 0; i < n; i++) { const p = d + i * w; if (w === 1) this.bytes[p] = v & 255; else if (w === 2) dv.setUint16(p, v & 65535, true); else if (w === 4) dv.setUint32(p, v >>> 0, true); else if (w === 8) dv.setBigUint64(p, q, true); else return fail("UXB_MEMORY_WIDTH", `unsupported memory fill width: ${width}`); }
      return n;
    },
    readSequence(mode, addr, length) {
      this._mode(mode); const n = Number(length); const a = this._range(addr, n); let out = ""; for (let i = 0; i < n; i++) out += String.fromCharCode(this.bytes[a + i]); return out;
    },
    writeSequence(mode, dst, source, length) {
      this._mode(mode); const text = String(source ?? ""); const n = Number(length); if (!Number.isSafeInteger(n) || n < 0 || n > text.length) return fail("UXB_MEMORY_SEQUENCE_LENGTH", "sequence length exceeds source string length"); const d = this._range(dst, n); for (let i = 0; i < n; i++) this.bytes[d + i] = text.charCodeAt(i) & 255; return 1;
    },
  };

  uxb.object = {
    classes: new Map(),
    unions: new Map(),
    recordBytes: new WeakMap(),
    resolveUserRoutine(name, internal = false) {
      const key = String(name || "").toUpperCase();
      if (internal && globalObject.uxb && globalObject.uxb.__internalFunctions) {
        const fn = globalObject.uxb.__internalFunctions[key];
        if (typeof fn === "function") return fn;
      }
      return uxb.exports[key];
    },
    async _create(className, args, internal) {
      const name = String(className || "OBJECT").toUpperCase();
      const spec = this.classes.get(name);
      if (!spec) return fail("UXB_CLASS_NOT_REGISTERED", name);
      const object = { __uxbClass: name, __uxbVTable: spec.slots.slice() };
      // S-485 / S-487 (P0.2): only the constructor of the class being created runs here; the base constructors are called from inside its body
      // (the front end writes `SUPER.CONSTRUCTOR(args)` as its first statement), so every engine runs the same chain.
      const construct = async (key) => { const cur = this.classes.get(String(key).toUpperCase()); if (!cur) return fail("UXB_CLASS_NOT_REGISTERED", key); if (cur.ctor) { const fn = this.resolveUserRoutine(cur.ctor, internal); if (typeof fn !== "function") return fail("UXB_CONSTRUCTOR_NOT_FOUND", cur.ctor); await fn(object, ...args.slice(0, cur.ctorParamCount)); } };
      await construct(name);
      return object;
    },
    async create(className = "OBJECT", ...args) { return this._create(className, args, false); },
    async createInternal(className = "OBJECT", args = []) { return this._create(className, Array.isArray(args) ? args : [], true); },
    registerClass(className, slots = [], ctor = "", dtor = "", base = "", ctorParamCount = 0) {
      this.classes.set(String(className || "OBJECT").toUpperCase(), {slots: Array.isArray(slots) ? slots.slice() : [], ctor: String(ctor || "").toUpperCase(), dtor: String(dtor || "").toUpperCase(), base: String(base || "").toUpperCase(), ctorParamCount: Math.max(0, Number(ctorParamCount)|0)});
      return 1;
    },
    // S-574 (2026-10-17): a DELETEd object (`__uxbDeleted`, set by `delete` below) is the same error as a NULL reference in field and method access.
    fieldLoad(object, key, dflt = 0) {
      // S-573: reading a field of a NULL / DELETEd class reference used to return `undefined` silently
      // (AST, MIR, x64 and the legacy backend stop with "field access on a null object reference").
      if (!object || object.__uxbDeleted) return fail("UXB_OBJECT_TARGET_MISSING", "fieldLoad target is missing (field access on a null object reference)");
      // S-598: a field that was never written reads as the zero value of its type (AST, MIR, native x64, WASM and legacy x64 allocate
      // zero-filled objects); a JS object starts empty, so the emitter passes the typed default. Without it `x.n = x.n + 1` was NaN.
      const v = object[key];
      return v === undefined ? dflt : v;
    },
    fieldStore(object, key, value) {
      if (!object || object.__uxbDeleted) return fail("UXB_OBJECT_TARGET_MISSING", "fieldStore target is missing (field access on a null object reference)");
      object[key] = value;
      return value;
    },
    unionFieldLoad(root, field, offset, width, type) {
      const isRecord = root !== null && typeof root === "object";
      const rootKey = isRecord ? root : String(root || "").toUpperCase();
      const off = Number(offset) | 0;
      const w = Number(width) | 0;
      const t = String(type || "").toUpperCase().replace(/^TYPE_/, "");
      if (!rootKey || !String(field || "") || off < 0 || ![1, 2, 4, 8].includes(w) || (!isRecord && off + w > 256)) return fail("UXB_UNION_FIELD_RANGE", "invalid UNION field range");
      const buffers = isRecord ? this.recordBytes : this.unions;
      let bytes = buffers.get(rootKey);
      if (!bytes || bytes.byteLength < off + w) {
        const grown = new ArrayBuffer(isRecord ? off + w : 256);
        if (bytes) new Uint8Array(grown).set(new Uint8Array(bytes));
        buffers.set(rootKey, bytes = grown);
      }
      const dv = new DataView(bytes);
      if (t === "F32" || t === "SINGLE") { if (w !== 4) return fail("UXB_UNION_FIELD_TYPE", "F32 UNION field must be 4 bytes"); return dv.getFloat32(off, true); }
      if (t === "F64" || t === "DOUBLE") { if (w !== 8) return fail("UXB_UNION_FIELD_TYPE", "F64 UNION field must be 8 bytes"); return dv.getFloat64(off, true); }
      if (t === "I8" || t === "BYTE" || t === "SBYTE") return w === 1 ? dv.getInt8(off) : fail("UXB_UNION_FIELD_TYPE", "I8 UNION field must be 1 byte");
      if (t === "I16" || t === "SHORT") return w === 2 ? dv.getInt16(off, true) : fail("UXB_UNION_FIELD_TYPE", "I16 UNION field must be 2 bytes");
      if (t === "I32" || t === "INTEGER" || t === "INT" || t === "LONG") return w === 4 ? dv.getInt32(off, true) : fail("UXB_UNION_FIELD_TYPE", "I32 UNION field must be 4 bytes");
      if (t === "U8" || t === "UBYTE" || t === "BOOLEAN" || t === "BOOL") return w === 1 ? dv.getUint8(off) : fail("UXB_UNION_FIELD_TYPE", "U8 UNION field must be 1 byte");
      if (t === "U16" || t === "USHORT") return w === 2 ? dv.getUint16(off, true) : fail("UXB_UNION_FIELD_TYPE", "U16 UNION field must be 2 bytes");
      if (t === "U32" || t === "UINTEGER" || t === "UINT" || t === "ULONG") return w === 4 ? dv.getUint32(off, true) : fail("UXB_UNION_FIELD_TYPE", "U32 UNION field must be 4 bytes");
      if (t === "I64" || t === "LONGINT") return w === 8 ? dv.getBigInt64(off, true) : fail("UXB_UNION_FIELD_TYPE", "I64 UNION field must be 8 bytes");
      if (t === "U64" || t === "ULONGINT") return w === 8 ? dv.getBigUint64(off, true) : fail("UXB_UNION_FIELD_TYPE", "U64 UNION field must be 8 bytes");
      return fail("UXB_UNION_FIELD_TYPE", `unsupported UNION field type: ${type}`);
    },
    unionFieldStore(root, field, value, offset, width, type) {
      const isRecord = root !== null && typeof root === "object";
      const rootKey = isRecord ? root : String(root || "").toUpperCase();
      const off = Number(offset) | 0;
      const w = Number(width) | 0;
      const t = String(type || "").toUpperCase().replace(/^TYPE_/, "");
      if (!rootKey || !String(field || "") || off < 0 || ![1, 2, 4, 8].includes(w) || (!isRecord && off + w > 256)) return fail("UXB_UNION_FIELD_RANGE", "invalid UNION field range");
      const buffers = isRecord ? this.recordBytes : this.unions;
      let bytes = buffers.get(rootKey);
      if (!bytes || bytes.byteLength < off + w) {
        const grown = new ArrayBuffer(isRecord ? off + w : 256);
        if (bytes) new Uint8Array(grown).set(new Uint8Array(bytes));
        buffers.set(rootKey, bytes = grown);
      }
      const dv = new DataView(bytes);
      const n = Number(value);
      if (t === "F32" || t === "SINGLE") { if (w !== 4) return fail("UXB_UNION_FIELD_TYPE", "F32 UNION field must be 4 bytes"); dv.setFloat32(off, n, true); return value; }
      if (t === "F64" || t === "DOUBLE") { if (w !== 8) return fail("UXB_UNION_FIELD_TYPE", "F64 UNION field must be 8 bytes"); dv.setFloat64(off, n, true); return value; }
      if (t === "I8" || t === "BYTE" || t === "SBYTE") { if (w !== 1) return fail("UXB_UNION_FIELD_TYPE", "I8 UNION field must be 1 byte"); dv.setInt8(off, n); return value; }
      if (t === "I16" || t === "SHORT") { if (w !== 2) return fail("UXB_UNION_FIELD_TYPE", "I16 UNION field must be 2 bytes"); dv.setInt16(off, n, true); return value; }
      if (t === "I32" || t === "INTEGER" || t === "INT" || t === "LONG") { if (w !== 4) return fail("UXB_UNION_FIELD_TYPE", "I32 UNION field must be 4 bytes"); dv.setInt32(off, n, true); return value; }
      if (t === "U8" || t === "UBYTE" || t === "BOOLEAN" || t === "BOOL") { if (w !== 1) return fail("UXB_UNION_FIELD_TYPE", "U8 UNION field must be 1 byte"); dv.setUint8(off, n); return value; }
      if (t === "U16" || t === "USHORT") { if (w !== 2) return fail("UXB_UNION_FIELD_TYPE", "U16 UNION field must be 2 bytes"); dv.setUint16(off, n, true); return value; }
      if (t === "U32" || t === "UINTEGER" || t === "UINT" || t === "ULONG") { if (w !== 4) return fail("UXB_UNION_FIELD_TYPE", "U32 UNION field must be 4 bytes"); dv.setUint32(off, n, true); return value; }
      if (t === "I64" || t === "LONGINT") { if (w !== 8) return fail("UXB_UNION_FIELD_TYPE", "I64 UNION field must be 8 bytes"); dv.setBigInt64(off, typeof value === "bigint" ? value : BigInt(Math.trunc(n)), true); return value; }
      if (t === "U64" || t === "ULONGINT") { if (w !== 8) return fail("UXB_UNION_FIELD_TYPE", "U64 UNION field must be 8 bytes"); dv.setBigUint64(off, typeof value === "bigint" ? value : BigInt(Math.trunc(n)), true); return value; }
      return fail("UXB_UNION_FIELD_TYPE", `unsupported UNION field type: ${type}`);
    },
    async callStaticMethod(target, args = [], internal = false) {
      const fn = this.resolveUserRoutine(target, internal);
      if (typeof fn !== "function") return fail("UXB_STATIC_METHOD_NOT_FOUND", target);
      return await fn(...(Array.isArray(args) ? args : []));
    },
    async callMethod(object, target, args = [], internal = false) {
      if (!object || object.__uxbDeleted) return fail("UXB_OBJECT_TARGET_MISSING", "callMethod target is missing (method call on a null object reference)");
      const fn = this.resolveUserRoutine(target, internal);
      if (typeof fn !== "function") return fail("UXB_METHOD_NOT_FOUND", `method not found: ${target}`);
      return await fn(object, ...(Array.isArray(args) ? args : []));
    },
    async virtualCall(object, slot, args = [], internal = false) {
      if (!object || object.__uxbDeleted) return fail("UXB_OBJECT_TARGET_MISSING", "virtualCall target is missing (method call on a null object reference)");
      const index = Number(slot) | 0;
      const target = object.__uxbVTable && object.__uxbVTable[index];
      if (!target) return fail("UXB_VTABLE_SLOT_MISSING", `vtable slot ${index} is not bound for ${object.__uxbClass}`);
      const fn = this.resolveUserRoutine(target, internal);
      if (typeof fn !== "function") return fail("UXB_METHOD_NOT_FOUND", `vtable target not found: ${target}`);
      return await fn(object, ...(Array.isArray(args) ? args : []));
    },
    // S-547: -1 when the object's REAL class is the target class or derives from it; 0 for any other class,
    // an empty reference or a DELETEd object (the AST, MIR and native engines answer the same).
    instanceOf(object, className) {
      const target = String(className || "").toUpperCase();
      if (!this.classes.has(target)) return fail("UXB_CLASS_NOT_REGISTERED", `INSTANCEOF unknown class ${target}`);
      if (!object || typeof object !== "object" || object.__uxbDeleted || !object.__uxbClass) return 0;
      let cur = String(object.__uxbClass).toUpperCase();
      for (let hop = 0; hop <= 64 && cur; hop++) {
        if (cur === target) return -1;
        const spec = this.classes.get(cur);
        const base = spec ? spec.base : "";
        if (!base || base === cur) break;
        cur = base;
      }
      return 0;
    },
    async delete(object, internal = false) {
      // S-616: a DELETE of the same object from inside its own destructor does nothing (the chain is already running).
      if (!object || object.__uxbDeleted || object.__uxbDestroying) return 0;
      object.__uxbDestroying = true;
      const destroy = async (key) => { const cur = this.classes.get(String(key).toUpperCase()); if (!cur) return fail("UXB_CLASS_NOT_REGISTERED", key); if (cur.dtor) { const fn = this.resolveUserRoutine(cur.dtor, internal); if (typeof fn !== "function") return fail("UXB_DESTRUCTOR_NOT_FOUND", cur.dtor); await fn(object); } if (cur.base) await destroy(cur.base); };
      try { await destroy(object.__uxbClass); } finally { object.__uxbDeleted = true; object.__uxbDestroying = false; }
      return 0;
    },
  };

  uxb.canvas = {
    screen(width = 800, height = 600) {
      if (typeof globalObject.document === "undefined") {
        return fail("UXB_BROWSER_DOM_REQUIRED", "SCREEN requires a browser DOM provider");
      }
      let canvas = globalObject.document.getElementById("ux-canvas");
      if (!canvas) {
        canvas = globalObject.document.createElement("canvas");
        canvas.id = "ux-canvas";
        globalObject.document.body.appendChild(canvas);
      }
      canvas.width = Number(width) || 800;
      canvas.height = Number(height) || 600;
      state.canvas = canvas;
      state.ctx = canvas.getContext("2d");
      if (!state.ctx) return fail("UXB_CANVAS2D_UNAVAILABLE", "Canvas2D context is unavailable");
      return canvas;
    },
    clear() {
      if (state.ctx && state.canvas) state.ctx.clearRect(0, 0, state.canvas.width, state.canvas.height);
      return 0;
    },
    fillRect(x, y, width, height) {
      if (!state.ctx) uxb.canvas.screen();
      state.ctx.fillRect(Number(x) || 0, Number(y) || 0, Number(width) || 0, Number(height) || 0);
      return 0;
    },
    text(x, y, value) {
      if (!state.ctx) uxb.canvas.screen();
      state.ctx.fillText(String(value ?? ""), Number(x) || 0, Number(y) || 0);
      return 0;
    },
  };

  uxb.json = {
    parse(text) {
      return JSON.parse(String(text));
    },
    stringify(value, space = 0) {
      return JSON.stringify(value, (_key, item) => {
        if (typeof item === "bigint") return { $uxbType: "bigint", value: item.toString() };
        return item;
      }, space);
    },
  };

  // S-788: Node terminal provider (R2 motor sozlesmesi, "Konsol, klavye, saat": Node terminal veya browser
  // adapter; INKEY beklemez, GETKEY bekler, olay dongusu kilitlenmez; saglayici yoksa acik ret). It serves
  // INPUT, GETKEY, INKEY, ARGC, ARGV and ENVIRON when the program runs under Node and no host provider was
  // installed with uxb.host.install(...). Without Node and without a provider these stay
  // UXB_HOST_BINDING_MISSING. The rules are the native runtime's (native/uxb_runtime/uxb_runtime_mir.cpp):
  // keys and INPUT share one stream of standard-input bytes, CR LF is one Enter (13), a lone LF is 13,
  // INPUT takes one whole line without its line end, GETKEY fails when standard input has ended.
  const nodeProcess = (typeof process !== "undefined" && process && process.versions && process.versions.node) ? process : null;
  const nodeTerminal = nodeProcess ? {
    bytes: [],
    ended: false,
    started: false,
    gotData: false,
    lastWasCr: false,
    raw: false,
    waiters: [],
    handles(name) {
      return name === "INPUT_PROMPT" || name === "GETKEY" || name === "INKEY" || name === "ARGC" || name === "ARGV" || name === "ENVIRON" || name === "SHELL_OPT" || name === "SHELL_RUN";
    },
    // Terminal escape sequences of the navigation keys become the two codes a Windows console gives (224, n).
    keySequences: { "[A": 72, "[B": 80, "[C": 77, "[D": 75, "[H": 71, "[F": 79, "OH": 71, "OF": 79, "[2~": 82, "[3~": 83, "[5~": 73, "[6~": 81 },
    push(chunk) {
      this.gotData = true;
      if (this.raw && chunk.length > 1 && chunk[0] === 27) {
        const code = this.keySequences[Buffer.from(chunk.subarray(1)).toString("latin1")];
        if (code !== undefined) { this.bytes.push(224, code); return; }
      }
      for (const b of chunk) this.bytes.push(b);
    },
    start() {
      if (this.started) return;
      this.started = true;
      const stdin = nodeProcess.stdin;
      stdin.on("data", chunk => { this.push(chunk); this.wake(); });
      stdin.on("end", () => { this.ended = true; this.wake(); });
      stdin.on("error", () => { this.ended = true; this.wake(); });
      nodeProcess.on("exit", () => this.setRaw(false));
    },
    wake() {
      const waiting = this.waiters;
      this.waiters = [];
      for (const resolve of waiting) resolve();
    },
    setRaw(on) {
      const stdin = nodeProcess.stdin;
      if (!stdin || !stdin.isTTY || typeof stdin.setRawMode !== "function" || this.raw === on) return;
      stdin.setRawMode(on);
      this.raw = on;
    },
    // Waits (without blocking the event loop) until ready() holds or standard input ends; the stream is
    // paused again afterwards so a program that has finished reading can exit.
    async fill(ready) {
      this.start();
      const stdin = nodeProcess.stdin;
      stdin.resume();
      while (!ready() && !this.ended) await new Promise(resolve => this.waiters.push(resolve));
      stdin.pause();
    },
    // One key from the byte stream: an LF right after a CR belongs to that Enter, a lone LF is Enter (13).
    takeKey() {
      while (this.bytes.length) {
        const b = this.bytes.shift();
        if (b === 10 && this.lastWasCr) { this.lastWasCr = false; continue; }
        this.lastWasCr = b === 13;
        return b === 10 ? 13 : b;
      }
      return null;
    },
    hasKey() {
      return this.bytes.length > 1 || (this.bytes.length === 1 && !(this.bytes[0] === 10 && this.lastWasCr));
    },
    async getkey() {
      this.setRaw(true);
      for (;;) {
        await this.fill(() => this.hasKey());
        const key = this.takeKey();
        if (key !== null) return key;
        if (this.ended) return fail("UXB_GETKEY_NO_INPUT", "UXB_GETKEY_NO_INPUT: GETKEY() has no key to wait for: standard input ended");
      }
    },
    async inkey(flags) {
      const flagValue = Number(flags ?? 0);
      if (flagValue !== 0 && flagValue !== 1) return fail("UXB_INKEY_FLAGS", `UXB_INKEY_FLAGS: INKEY flags must be 0 or 1, not ${String(flags)}`);
      this.setRaw(true);
      this.start();
      const stdin = nodeProcess.stdin;
      stdin.resume();
      if (!this.gotData && !this.ended && !stdin.isTTY) {
        // Bytes a pipe or file already holds are "waiting" keys (PeekNamedPipe in the native runtime); give the
        // first read a short, bounded chance to deliver them.
        await Promise.race([new Promise(resolve => this.waiters.push(resolve)), new Promise(resolve => setTimeout(resolve, 50))]);
      } else {
        await new Promise(resolve => setImmediate(resolve));
      }
      stdin.pause();
      const key = this.takeKey();
      return key === null ? 0 : key;
    },
    async inputLine() {
      this.setRaw(false);
      await this.fill(() => this.bytes.indexOf(10) >= 0);
      if (this.lastWasCr && this.bytes[0] === 10) this.bytes.shift();
      let end = this.bytes.indexOf(10);
      if (end < 0) end = this.bytes.length;
      const lineBytes = this.bytes.splice(0, end + (end < this.bytes.length ? 1 : 0));
      if (lineBytes.length && lineBytes[lineBytes.length - 1] === 10) lineBytes.pop();
      if (lineBytes.length && lineBytes[lineBytes.length - 1] === 13) lineBytes.pop();
      this.lastWasCr = false;
      return Buffer.from(lineBytes).toString("utf8");
    },
    // INPUT converts the line to its target's type like the native runtime: the leading number is used,
    // text that does not start with one gives 0.
    async input(typeName) {
      const line = await this.inputLine();
      const t = String(typeName || "").toUpperCase();
      if (t === "F32" || t === "F64" || t === "F80" || t === "F128") {
        const m = /^\s*[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?/.exec(line);
        return m ? Number(m[0]) : 0;
      }
      if (/^[IU](8|16|32|64)$/.test(t) || t === "BOOLEAN") {
        const m = /^\s*[+-]?\d+/.exec(line);
        if (!m) return 0;
        return (t === "I64" || t === "U64") ? BigInt(m[0].trim()) : Number(m[0]);
      }
      return line;
    },
    argv(index) {
      const i = Number(index);
      if (!Number.isInteger(i) || i < 0) return "";
      if (i === 0) return String(nodeProcess.argv[1] ?? "");
      return String(nodeProcess.argv[i + 1] ?? "");
    },
    // S-829 (R2 E): SHELL with the native runtime's rules (native/uxb_runtime/uxb_runtime_shell.cpp): the command
    // runs as `cmd.exe /d /s /c "<command>"` (POSIX: sh -c), RUNPATH is its folder, TIMEOUT ms ends it with
    // "SHELL failed: shell timeout", OUTPATH/ERRPATH receive non-empty output, NOWAIT starts it and returns.
    shell: { nowait: false, timeout: 0, runPath: "", outPath: "", errPath: "" },
    shellReset() { this.shell = { nowait: false, timeout: 0, runPath: "", outPath: "", errPath: "" }; },
    shellOpt(kind, value) {
      if (kind === "NOWAIT") this.shell.nowait = true;
      else if (kind === "TIMEOUT") this.shell.timeout = Math.max(0, Math.trunc(Number(value) || 0));
      else if (kind === "RUNPATH") this.shell.runPath = String(value ?? "");
      else if (kind === "OUTPATH") this.shell.outPath = String(value ?? "");
      else if (kind === "ERRPATH") this.shell.errPath = String(value ?? "");
      return 0;
    },
    shellRun(command) {
      const opt = this.shell;
      this.shellReset();
      if (command.trim() === "") return fail("UXB_SHELL_FAILED", "SHELL failed: empty shell command");
      const cp = require("child_process");
      const fs = require("fs");
      const win = nodeProcess.platform === "win32";
      const file = win ? "cmd.exe" : "sh";
      const argv = win ? ["/d", "/s", "/c", `"${command}"`] : ["-c", command];
      const base = { cwd: opt.runPath || undefined, windowsVerbatimArguments: win, windowsHide: true };
      if (opt.nowait) {
        const out = opt.outPath ? fs.openSync(opt.outPath, "w") : "ignore";
        const err = opt.errPath ? fs.openSync(opt.errPath, "w") : "ignore";
        const child = cp.spawn(file, argv, { ...base, detached: true, stdio: ["ignore", out, err] });
        child.unref();
        return { out: "", err: "", code: 0 };
      }
      const r = cp.spawnSync(file, argv, { ...base, timeout: opt.timeout > 0 ? opt.timeout : undefined, encoding: "utf8", maxBuffer: 1 << 30 });
      if (r.error && r.error.code === "ETIMEDOUT") return fail("UXB_SHELL_FAILED", "SHELL failed: shell timeout");
      if (r.error) return fail("UXB_SHELL_FAILED", "SHELL failed: " + r.error.message);
      const out = String(r.stdout ?? ""), err = String(r.stderr ?? "");
      if (opt.outPath && out.trim() !== "") fs.writeFileSync(opt.outPath, out);
      if (opt.errPath && err.trim() !== "") fs.writeFileSync(opt.errPath, err);
      return { out, err, code: r.status ?? 0 };
    },
    async call(name, args) {
      switch (name) {
        case "INPUT_PROMPT": return await this.input(args[0]);
        case "GETKEY": return await this.getkey();
        case "INKEY": return await this.inkey(args[0]);
        case "ARGC": return Math.max(0, nodeProcess.argv.length - 2);
        case "ARGV": return this.argv(args[0]);
        case "ENVIRON": return String(nodeProcess.env[String(args[0] ?? "")] ?? "");
        case "SHELL_OPT": return this.shellOpt(String(args[0] ?? ""), args[1]);
        case "SHELL_RUN": return this.shellRun(String(args[0] ?? ""));
      }
      return fail("UXB_HOST_BINDING_MISSING", `UXB host binding missing: ${name}`);
    },
  } : null;

  // S-831 (R2 H): file I/O on Node with the rules of the WASM provider and the native runtime: channels 1..255,
  // OPEN modes INPUT/OUTPUT/APPEND/BINARY/RANDOM (LEN = record length, default 4), PRINT # with ";" "," " "
  // separators, INPUT # reads one line, BINARY/RANDOM GET/PUT move 1, 2 or 4 bytes (default 4 or the record
  // length) at 1-based positions, 4-byte values are signed I32, reading past the end is an error.
  // Without a file system (browser) every file statement fails with UXB_FILE_PROVIDER_MISSING.
  const fileOps = new Set(["OPEN", "CLOSE", "EOF", "LOF", "SEEK", "GET", "PUT", "INPUTF", "FILE_PRINT_BEGIN", "FILE_PRINT_ITEM", "FILE_PRINT_END", "__UXB_KILL", "__UXB_MKDIR", "__UXB_RMDIR", "__UXB_NAME", "__UXB_DIR_FIRST", "__UXB_DIR_NEXT", "__UXB_OPEN_ERROR"]);
  const nodeFiles = nodeProcess ? {
    files: new Map(),
    printing: [],
    fs() { return require("fs"); },
    channel(value) {
      const c = Number(value);
      if (!Number.isInteger(c) || c < 1 || c > 255) return fail("UXB_FILE_CHANNEL_RANGE", `UXB_FILE_CHANNEL_RANGE: channel must be in 1..255, not ${String(value)}`);
      return c;
    },
    state(value) {
      const c = this.channel(value);
      const file = this.files.get(c);
      if (!file) return fail("UXB_FILE_NOT_OPEN", `UXB_FILE_NOT_OPEN: channel ${c} is not open`);
      return file;
    },
    size(file) { return this.fs().fstatSync(file.fd).size; },
    write(file, bytes) {
      if (!file.writable) return fail("UXB_FILE_NOT_WRITABLE", "UXB_FILE_NOT_WRITABLE: the channel is not open for writing");
      let done = 0;
      while (done < bytes.length) {
        const count = this.fs().writeSync(file.fd, bytes, done, bytes.length - done, file.position);
        if (count <= 0) return fail("UXB_FILE_IO", "UXB_FILE_IO: short write");
        done += count;
        file.position += count;
      }
      if (file.mode === "APPEND") file.position = this.size(file);
      return bytes.length;
    },
    offset(file, position) {
      const p = Number(position);
      if (!Number.isInteger(p) || p < 1) return fail("UXB_FILE_POSITION", "UXB_FILE_POSITION: position must be at least 1");
      return (p - 1) * (file.mode === "RANDOM" ? file.recordLength : 1);
    },
    binary(file, op) {
      if (file.mode !== "BINARY" && file.mode !== "RANDOM") return fail("UXB_FILE_BINARY_MODE", `UXB_FILE_BINARY_MODE: ${op} requires BINARY or RANDOM`);
    },
    width(file, value) {
      let w = file.mode === "RANDOM" ? file.recordLength : 4;
      if (value !== undefined && Number(value) > 0) w = Number(value);
      if (![1, 2, 4].includes(w) || (file.mode === "RANDOM" && w !== file.recordLength))
        return fail("UXB_FILE_TRANSFER_WIDTH", "UXB_FILE_TRANSFER_WIDTH: requires 1, 2 or 4 bytes and matching RANDOM length");
      return w;
    },
    closeAll() {
      for (const [c, file] of this.files) { this.fs().closeSync(file.fd); this.files.delete(c); }
      this.printing.length = 0;
    },
    call(name, args) {
      const fs = this.fs();
      switch (name) {
        case "OPEN": {
          // S-434: a failed OPEN leaves its message for __UXB_OPEN_ERROR(); the statement the parser put after OPEN
          // throws it (catchable by TRY, same text as the MIR interpreter, native x64 and WASM).
          this.openError = "";
          const path = String(args[0] ?? ""), raw = String(args[1] ?? "").toUpperCase();
          const mode = ({ I: "INPUT", IN: "INPUT", O: "OUTPUT", A: "APPEND", B: "BINARY", R: "RANDOM", RAND: "RANDOM" })[raw] || raw;
          const chNum = Math.trunc(Number(args[2]));
          if (!(chNum >= 1 && chNum <= 255)) { this.openError = `UXB_FILE_OPEN: channel must be in 1..255, not ${Number.isFinite(chNum) ? chNum : 0}`; return 0; }
          const c = this.channel(args[2]);
          if (this.files.has(c)) return fail("UXB_FILE_CHANNEL_IN_USE", `UXB_FILE_CHANNEL_IN_USE: channel ${c} is already open`);
          const flags = { INPUT: "r", OUTPUT: "w", APPEND: "a", BINARY: "r+", RANDOM: "r+" }[mode];
          if (!flags) return fail("UXB_FILE_MODE", `UXB_FILE_MODE: unknown OPEN mode ${mode}`);
          let recordLength = 0;
          if (mode === "RANDOM") {
            recordLength = args.length >= 4 ? Number(args[3]) : 4;
            if (!Number.isInteger(recordLength) || recordLength < 1) return fail("UXB_FILE_RECORD_LENGTH", "UXB_FILE_RECORD_LENGTH: record length must be at least 1");
          }
          let fd;
          try { fd = fs.openSync(path, flags); }
          catch (error) {
            if ((mode !== "BINARY" && mode !== "RANDOM") || error.code !== "ENOENT") { this.openError = `UXB_FILE_OPEN: could not open ${path} (missing, no access, or the folder does not exist)`; return 0; }
            try { fd = fs.openSync(path, "w+"); }
            catch { this.openError = `UXB_FILE_OPEN: could not open ${path} (missing, no access, or the folder does not exist)`; return 0; }
          }
          const position = mode === "APPEND" ? fs.fstatSync(fd).size : 0;
          this.files.set(c, { fd, mode, position, recordLength, readable: mode !== "OUTPUT" && mode !== "APPEND", writable: mode !== "INPUT" });
          return 0;
        }
        case "CLOSE": {
          if (!args.length) { this.closeAll(); return 0; }
          const c = this.channel(args[0]);
          const file = this.state(c);
          fs.closeSync(file.fd);
          this.files.delete(c);
          return 0;
        }
        case "FILE_PRINT_BEGIN": {
          const file = this.state(args[0]);
          if (!file.writable) return fail("UXB_FILE_NOT_WRITABLE", "UXB_FILE_NOT_WRITABLE: the channel is not open for writing");
          this.printing.push({ channel: args[0], text: "", sep: "" });
          return 0;
        }
        case "FILE_PRINT_ITEM": {
          const ctx = this.printing[this.printing.length - 1];
          if (!ctx) return fail("UXB_FILE_PRINT_CONTEXT", "UXB_FILE_PRINT_CONTEXT: PRINT # item outside PRINT #");
          const v = args[0];
          ctx.text += typeof v === "string" ? v : formatNumber(v);
          ctx.sep = String(args[1] ?? "");
          if (ctx.sep === ",") ctx.text += "\t";
          else if (ctx.sep === " ") ctx.text += " ";
          return 0;
        }
        case "FILE_PRINT_END": {
          const ctx = this.printing.pop();
          if (!ctx) return fail("UXB_FILE_PRINT_CONTEXT", "UXB_FILE_PRINT_CONTEXT: PRINT # end without PRINT #");
          const lineEnd = nodeProcess.platform === "win32" ? "\r\n" : "\n";
          const tail = ctx.sep === ";" || ctx.sep === "," ? "" : lineEnd;
          this.write(this.state(ctx.channel), Buffer.from(ctx.text + tail, "utf8"));
          return 0;
        }
        case "EOF": { const file = this.state(args[0]); return file.position >= this.size(file) ? -1 : 0; }
        case "LOF": return this.size(this.state(args[0]));
        // S-362: KILL / MKDIR / RMDIR / NAME answer 1 (done) or 0 (failed); the parser turns 0 into THROW "UXB_FILE_...".
        case "__UXB_KILL": try { if (!fs.statSync(String(args[0] ?? "")).isFile()) return 0; fs.unlinkSync(String(args[0] ?? "")); return 1; } catch { return 0; }
        case "__UXB_MKDIR": try { fs.mkdirSync(String(args[0] ?? "")); return 1; } catch { return 0; }
        case "__UXB_RMDIR": try { fs.rmdirSync(String(args[0] ?? "")); return 1; } catch { return 0; }
        // S-362: DIR(pattern) / DIR() -- plain files matching the last path part (* and ?, case-insensitive, "*.*" = "*"),
        // sorted with ASCII case folding, the same list the MIR interpreter and the native runtime hand out.
        case "__UXB_DIR_FIRST": {
          this.dirList = []; this.dirPos = 0;
          const pat = String(args[0] ?? "");
          if (pat === "") return "";
          const cut = Math.max(pat.lastIndexOf("/"), pat.lastIndexOf("\\"));
          const dir = cut >= 0 ? pat.slice(0, cut + 1) : "";
          let mask = cut >= 0 ? pat.slice(cut + 1) : pat;
          if (mask === "*.*") mask = "*";
          const re = new RegExp("^" + mask.replace(/[.+^${}()|[\]\\]/g, "\\$&").replace(/\*/g, ".*").replace(/\?/g, ".") + "$", "i");
          const fold = (s) => s.replace(/[A-Z]/g, (c) => c.toLowerCase());
          try {
            this.dirList = fs.readdirSync(dir === "" ? "." : dir, { withFileTypes: true })
              .filter((e) => e.isFile() && re.test(e.name)).map((e) => e.name)
              .sort((a, b) => { const x = fold(a), y = fold(b); return x < y ? -1 : x > y ? 1 : 0; });
          } catch { this.dirList = []; }
          if (this.dirList.length === 0) return "";
          this.dirPos = 1;
          return this.dirList[0];
        }
        case "__UXB_OPEN_ERROR": return String(this.openError ?? "");
        case "__UXB_DIR_NEXT": { const l = this.dirList || []; if ((this.dirPos | 0) >= l.length) return ""; return l[this.dirPos++]; }
        case "__UXB_NAME": try { const from = String(args[0] ?? ""), to = String(args[1] ?? ""); if (from === "" || to === "" || fs.existsSync(to)) return 0; fs.renameSync(from, to); return 1; } catch { return 0; }
        case "SEEK": {
          const file = this.state(args[0]);
          if (args.length >= 2) {
            this.binary(file, "SEEK");
            file.position = this.offset(file, args[1]);
          }
          return file.mode === "RANDOM" ? Math.floor(file.position / file.recordLength) + 1 : file.position + 1;
        }
        case "INPUTF": {
          const file = this.state(args[0]);
          if (!file.readable) return fail("UXB_FILE_NOT_READABLE", "UXB_FILE_NOT_READABLE: the channel is not open for reading");
          const parts = [], buffer = Buffer.alloc(4096);
          for (;;) {
            const count = fs.readSync(file.fd, buffer, 0, buffer.length, file.position);
            if (!count) break;
            const nl = buffer.subarray(0, count).indexOf(10);
            const length = nl < 0 ? count : nl;
            parts.push(Buffer.from(buffer.subarray(0, length)));
            file.position += length + (nl < 0 ? 0 : 1);
            if (nl >= 0) break;
          }
          let bytes = Buffer.concat(parts);
          if (bytes.length && bytes[bytes.length - 1] === 13) bytes = bytes.subarray(0, bytes.length - 1);
          return bytes.toString("utf8");
        }
        case "GET":
        case "PUT": {
          const isGet = name === "GET";
          const file = this.state(args[0]);
          this.binary(file, name);
          if (isGet && !file.readable) return fail("UXB_FILE_NOT_READABLE", "UXB_FILE_NOT_READABLE: the channel is not open for reading");
          // GET ch [pos [width]] ; PUT ch [pos [width]] value
          const extra = isGet ? args.slice(1) : args.slice(1, -1);
          const width = this.width(file, extra.length >= 2 ? extra[1] : undefined);
          if (extra.length >= 1 && Number(extra[0]) >= 0) file.position = this.offset(file, extra[0]);
          const buffer = Buffer.alloc(width);
          if (isGet) {
            const count = fs.readSync(file.fd, buffer, 0, width, file.position);
            if (count !== width) return fail("UXB_FILE_READ_PAST_END", "UXB_FILE_READ_PAST_END");
            file.position += count;
            return width === 4 ? buffer.readInt32LE(0) : buffer.readUIntLE(0, width);
          }
          let value = args[args.length - 1];
          if (typeof value === "bigint") value = Number(BigInt.asIntN(32, value));
          value = Math.trunc(Number(value));
          if (!Number.isSafeInteger(value)) return fail("UXB_FILE_BINARY_INTEGER_REQUIRED", "UXB_FILE_BINARY_INTEGER_REQUIRED: PUT needs an integer value");
          if (width === 4) buffer.writeInt32LE(value | 0, 0);
          else buffer.writeUIntLE((value >>> 0) & (width === 1 ? 255 : 65535), 0, width);
          return this.write(file, buffer);
        }
      }
      return fail("UXB_HOST_BINDING_MISSING", `UXB host binding missing: ${name}`);
    },
  } : null;

  // S-828 (2026-12-18): task model on the JS target, with the MIR interpreter's semantics
  // (src/interpreter/mir/mir_interp_task.fbs): SPAWN runs the THREAD lane at once and records DONE
  // with its value, or ERROR with the uncaught error text (the error stays in the task, it does not
  // reach the caller); RESULT/JOIN raise it; STATUS is PENDING/RUNNING/DONE/ERROR/CANCELLED; a
  // TASKGROUP raises its first failed member (in ADD order). An unspawned handle is 0 (NULL).
  // S-828: Node's worker_threads is the real JS product-engine task backend.
  // Browser bundles do not expose require(), so they keep the explicit host
  // binding path and must not pretend that a same-thread promise is parallel.
  const nodeWorkerThreads = (() => {
    try {
      if (typeof process !== "undefined" && process && process.versions && process.versions.node && typeof require === "function") {
        return require("worker_threads");
      }
    } catch (_) {}
    return null;
  })();

  uxb.tasks = {
    all: [],
    // K5 (as MIR/x64): at program end an ERROR task whose error was never read (RESULT/JOIN/STATUS/
    // ERRORTEXT/TASKGROUP.JOIN) ends the program with an error. A cancelled task is not an error.
    async finish() {
      // S-828/K5: MAIN can return while a real worker is still RUNNING. The
      // unread-error rule is an end-of-program rule, so wait for every
      // outstanding task before classifying its final status.
      for (const task of uxb.tasks.all) {
        if (task.promise) await task.promise;
      }
      for (const task of uxb.tasks.all) {
        if (task.status === "ERROR" && !task.read) return fail("UXB_TASK_UNREAD_ERROR", `okunmamis gorev hatasi (${task.name}): ${task.error}`);
      }
      return 0;
    },
    isTask(v) { return !!(v && typeof v === "object" && v.__uxbTask === "TASK"); },
    isGroup(v) { return !!(v && typeof v === "object" && v.__uxbTask === "TASKGROUP"); },
    failure(task) {
      if (task.status === "ERROR") { task.read = true; return `gorev hatasi (${task.name}): ${task.error}`; }
      if (task.status === "CANCELLED") { task.read = true; return `gorev iptal edildi (${task.name}): CANCELLED`; }
      return "";
    },
    async spawn(lane, kind, name, resultType, ...args) {
      const fns = (globalThis.uxb && globalThis.uxb.__internalFunctions) || null;
      const body = fns ? fns[String(lane)] : null;
      if (typeof body !== "function") return fail("UXB_TASK_SPAWN", `MIR: SPAWN hedef rutini bulunamadi: ${name} (${lane})`);
      const task = { __uxbTask: "TASK", name: String(name).toUpperCase(), kind: String(kind), status: "RUNNING", value: 0, error: "", read: false };
      uxb.tasks.all.push(task);
      const exported = globalThis.uxb.exports ? globalThis.uxb.exports[String(lane)] : null;
      if (nodeWorkerThreads && nodeWorkerThreads.isMainThread && typeof __filename !== "undefined") {
        task.worker = new nodeWorkerThreads.Worker(__filename, {
          workerData: { __uxbTaskLane: String(lane), __uxbTaskArgs: args }
        });
        task.promise = new Promise((resolve) => {
          task.worker.once("message", (message) => {
            if (message && message.ok) { task.value = message.value; task.status = "DONE"; }
            else { task.status = "ERROR"; task.error = message && message.error ? String(message.error) : "worker task failed"; }
            resolve(task);
          });
          task.worker.once("error", (err) => {
            task.status = "ERROR";
            task.error = err && err.message ? String(err.message) : String(err);
            resolve(task);
          });
          task.worker.once("exit", (code) => {
            if (task.status === "RUNNING") {
              task.status = "ERROR";
              task.error = `worker exited before completing (${code})`;
              resolve(task);
            }
          });
        });
        return task;
      }
      try {
        task.value = await (typeof exported === "function" ? exported(...args) : body(...args));
        task.status = "DONE";
      } catch (err) {
        if (err && err.uxbProgramEnd) throw err;
        task.status = "ERROR";
        task.error = err && err.message ? String(err.message) : String(err);
      }
      return task;
    },
    async one(name, task) {
      if (!uxb.tasks.isTask(task)) {
        if (name === "TASK_STATUS") return "PENDING";
        if (name === "TASK_ERROR") return "";
        const label = { TASK_WAIT: "TASK.WAIT()", TASK_JOIN: "TASK.JOIN()", TASK_RESULT: "TASK.RESULT", TASK_CANCEL: "TASK.CANCEL()" }[name] || name;
        return fail("UXB_TASK_NULL", `${label}: bos (NULL) gorev tutamaci`);
      }
      switch (name) {
        case "TASK_STATUS": if (task.status === "ERROR" || task.status === "CANCELLED") task.read = true; return task.status;
        case "TASK_ERROR": if (task.error !== "") task.read = true; return task.error;
        case "TASK_WAIT": if (task.promise) await task.promise; return 0;
        case "TASK_CANCEL": if (task.status === "PENDING" || task.status === "RUNNING") { if (task.worker) await task.worker.terminate(); task.status = "CANCELLED"; task.error = "CANCELLED"; } return 0;
        case "TASK_JOIN":
        case "TASK_RESULT": {
          if (task.promise) await task.promise;
          const f = uxb.tasks.failure(task);
          if (f !== "") return fail("UXB_TASK_FAILED", f);
          return task.value;
        }
      }
      return fail("UXB_TASK_OP", `unknown task operation: ${name}`);
    },
    groupCreate() { return { __uxbTask: "TASKGROUP", members: [] }; },
    groupAdd(group, member) {
      if (!uxb.tasks.isGroup(group)) return fail("UXB_TASK_NULL", "TASKGROUP.ADD(): bos (NULL) grup tutamaci");
      if (!uxb.tasks.isTask(member)) return fail("UXB_TASK_ARG", "TASKGROUP.ADD(): arguman bir TASK olmali");
      group.members.push(member);
      return 0;
    },
    async groupJoin(group) {
      if (!uxb.tasks.isGroup(group)) return fail("UXB_TASK_NULL", "TASKGROUP.JOIN(): bos (NULL) grup tutamaci");
      await Promise.all(group.members.map(m => m.promise || Promise.resolve(m)));
      for (const m of group.members) { const f = uxb.tasks.failure(m); if (f !== "") return fail("UXB_TASK_FAILED", f); }
      return 0;
    },
    async workerRun(lane, args) {
      const fns = (globalThis.uxb && globalThis.uxb.__internalFunctions) || null;
      const body = fns ? fns[String(lane)] : null;
      if (typeof body !== "function") throw new Error(`MIR: SPAWN hedef rutini bulunamadi (${lane})`);
      const exported = globalThis.uxb.exports ? globalThis.uxb.exports[String(lane)] : null;
      return await (typeof exported === "function" ? exported(...args) : body(...args));
    },
  };

  // S-341/S-146: the JS backend uses the same MIR lock protocol for explicit
  // LOCK blocks and compiler-generated STATIC initialization guards.  A
  // function invocation supplies its own owner token, so nested locks in one
  // invocation are re-entrant while a different async task waits in FIFO
  // order.  Lock keys are the canonical ordered id list produced by MIR.
  const lockRecords = new Map();
  const lockFrames = new WeakMap();
  const lockDefaultOwner = {};
  const lockOwnerFrames = owner => {
    const key = (owner && (typeof owner === "object" || typeof owner === "function")) ? owner : lockDefaultOwner;
    let frames = lockFrames.get(key);
    if (!frames) { frames = []; lockFrames.set(key, frames); }
    return frames;
  };
  const lockKeys = (ids, names, dynamic) => {
    const a = String(ids ?? "").split(",").map(x => x.trim()).filter(Boolean);
    const b = String(names ?? "").split(",").map(x => x.trim()).filter(Boolean);
    const out = [];
    for (let i = 0; i < Math.max(a.length, b.length); i++) {
      const id = a[i] ?? "";
      const name = b[i] ?? "";
      const key = id !== "" ? `id:${id}` : `name:${name}`;
      if (!out.includes(key)) out.push(key);
    }
    if (!out.length && dynamic) {
      for (const value of (Array.isArray(dynamic) ? dynamic : [dynamic])) {
        const key = `mutex:${String(value)}`;
        if (!out.includes(key)) out.push(key);
      }
    }
    return out;
  };
  const lockReleaseKey = (key, owner) => {
    const rec = lockRecords.get(key);
    if (!rec || rec.owner !== owner) return;
    rec.depth--;
    if (rec.depth > 0) return;
    const next = rec.queue.shift();
    if (next) { rec.owner = null; rec.depth = 0; next(); }
    else lockRecords.delete(key);
  };
  uxb.locks = {
    async enter(ids, names, dynamic = [], owner = lockDefaultOwner) {
      const actualOwner = (owner && (typeof owner === "object" || typeof owner === "function")) ? owner : lockDefaultOwner;
      const keys = lockKeys(ids, names, dynamic);
      const acquired = [];
      for (const key of keys) {
        let rec = lockRecords.get(key);
        if (!rec) { rec = { owner: null, depth: 0, queue: [] }; lockRecords.set(key, rec); }
        if (rec.owner !== null && rec.owner !== actualOwner) {
          await new Promise(resolve => rec.queue.push(resolve));
        }
        if (rec.owner === actualOwner) rec.depth++;
        else { rec.owner = actualOwner; rec.depth = 1; }
        acquired.push(key);
      }
      lockOwnerFrames(actualOwner).push(acquired);
      return 0;
    },
    leave(ids, names, dynamic = [], owner = lockDefaultOwner) {
      const actualOwner = (owner && (typeof owner === "object" || typeof owner === "function")) ? owner : lockDefaultOwner;
      const frames = lockOwnerFrames(actualOwner);
      const keys = frames.length ? frames.pop() : lockKeys(ids, names, dynamic);
      for (let i = keys.length - 1; i >= 0; i--) lockReleaseKey(keys[i], actualOwner);
      return 0;
    },
    mark(owner = lockDefaultOwner) { return lockOwnerFrames(owner).length; },
    releaseTo(mark, owner = lockDefaultOwner) {
      const actualOwner = (owner && (typeof owner === "object" || typeof owner === "function")) ? owner : lockDefaultOwner;
      const frames = lockOwnerFrames(actualOwner);
      const target = Math.max(0, Math.trunc(Number(mark) || 0));
      while (frames.length > target) {
        const keys = frames.pop();
        for (let i = keys.length - 1; i >= 0; i--) lockReleaseKey(keys[i], actualOwner);
      }
      return 0;
    },
    newMutex() { return { __uxbMutex: true, id: `m${Math.random()}` }; },
  };

  uxb.host = {
    _call: null,
    install(callFunction) {
      if (typeof callFunction !== "function") return fail("UXB_BAD_HOST_PROVIDER", "host provider must be a function");
      uxb.host._call = callFunction;
      return 1;
    },
    async call(name, args = []) {
      const normalized = String(name || "").toUpperCase();
      switch (normalized) {
        case "SCREEN": return uxb.canvas.screen(args[0], args[1]);
        case "CLS": uxb.console.clear(); return uxb.canvas.clear();
        case "FILLRECT": return uxb.canvas.fillRect(args[0], args[1], args[2], args[3]);
        case "TEXT": return uxb.canvas.text(args[0], args[1], args[2]);
        case "LIST_NEW": return uxb.collections.create("LIST");
        case "DICT_NEW": return uxb.collections.create("DICT");
        case "SET_NEW": return uxb.collections.create("SET");
        case "LISTADD": return uxb.collections.op("ADD", args[0], args[1]);
        case "LISTGET": return uxb.collections.op("GET", args[0], args[1]);
        case "LISTSET": return uxb.collections.op("SET", args[0], args[1], args[2]);
        case "LISTREMOVE": return uxb.collections.op("REMOVE", args[0], args[1]);
        case "LISTCLEAR": return uxb.collections.op("CLEAR", args[0]);
        case "LISTLEN": return uxb.collections.op("LEN", args[0]);
        case "DICTSET": return uxb.collections.op("SET", args[0], args[1], args[2]);
        case "DICTGET": return uxb.collections.op("GET", args[0], args[1]);
        case "DICTKEYAT": return uxb.collections.op("KEYAT", args[0], args[1]);
        case "DICTVALUEAT": return uxb.collections.op("VALUEAT", args[0], args[1]);
        case "DICTHAS": return uxb.collections.op("HAS", args[0], args[1]);
        case "DICTCLEAR": return uxb.collections.op("CLEAR", args[0]);
        case "DICTREMOVE": return uxb.collections.op("REMOVE", args[0], args[1]);
        case "DICTLEN": return uxb.collections.op("LEN", args[0]);
        case "SETADD": return uxb.collections.op("ADD", args[0], args[1]);
        case "SETHAS": return uxb.collections.op("HAS", args[0], args[1]);
        case "SETMEMBERAT": return uxb.collections.op("MEMBERAT", args[0], args[1]);
        case "SETREMOVE": return uxb.collections.op("REMOVE", args[0], args[1]);
        case "SETCLEAR": return uxb.collections.op("CLEAR", args[0]);
        case "SETLEN": return uxb.collections.op("LEN", args[0]);
        case "__UXB_DATA_APPEND": return uxb.data.dataAppend(args[0], ...args.slice(1));
        case "__UXB_DATA_READ": return uxb.data.dataRead(...args);
        case "__UXB_DATA_RESTORE": return uxb.data.dataRestore(args[0]);
        case "TASK_SPAWN": return await uxb.tasks.spawn(...args);
        case "TASK_WAIT":
        case "TASK_JOIN":
        case "TASK_CANCEL":
        case "TASK_STATUS":
        case "TASK_RESULT":
        case "TASK_ERROR": return uxb.tasks.one(normalized, args[0]);
        case "TASK_GROUP_CREATE": return uxb.tasks.groupCreate();
        case "TASK_GROUP_ADD": return uxb.tasks.groupAdd(args[0], args[1]);
        case "TASK_GROUP_JOIN": return uxb.tasks.groupJoin(args[0]);
        case "PROGRAM_END": {
          // S-538: END inside a SUB/FUNCTION ends the whole program. The signal unwinds every awaiting routine up to the
          // entry point, whose catch handler treats it as a normal end (no message, exit status 0).
          const programEnd = new Error("UXB_PROGRAM_END");
          programEnd.uxbProgramEnd = true;
          throw programEnd;
        }
        default:
          if (typeof uxb.host._call !== "function") {
            if (nodeTerminal && nodeTerminal.handles(normalized)) return await nodeTerminal.call(normalized, Array.isArray(args) ? args : []);
            if (fileOps.has(normalized)) {
              if (!nodeFiles) return fail("UXB_FILE_PROVIDER_MISSING", `UXB_FILE_PROVIDER_MISSING: ${normalized} requires a Node or browser host file provider`);
              return nodeFiles.call(normalized, Array.isArray(args) ? args : []);
            }
            return fail("UXB_HOST_BINDING_MISSING", `UXB host binding missing: ${name}`);
          }
          return await uxb.host._call(String(name), Array.isArray(args) ? args : []);
      }
    },
  };

  uxb.input.prompt = async (...args) => await uxb.host.call("INPUT_PROMPT", args);

  const compat = {
    get out() { return state.out; },
    get pending() { return state.pending; },
    set pending(value) { state.pending = String(value ?? ""); },
    get channel() { return state.channel; },
    set channel(value) { state.channel = String(value ?? "screen"); },
    get cursor() { return state.cursor; },
    get colorState() { return state.colorState; },
    get seed() { return state.seed; },
    get canvas() { return state.canvas; },
    get ctx() { return state.ctx; },
    get wasm() { return uxb.wasm.instance || null; },
    set wasm(value) { uxb.wasm.instance = value; },
    big: toBig,
    extBig,
    extBigText,
    extBigOp,
  shiftBig,
  powWrap,
    i64,
    u64,
    add64,
    sub64,
    mul64,
    div64,
    mod64,
    pow64,
    bit64,
    and64,
    or64,
    xor64,
    not64,
    // S-778: BIGINT arithmetic and comparison, the GMP (BIGI) rules of the AST/MIR/native engines:
    // Number integers are widened, / and \ truncate toward zero, MOD is never negative (mpz_mod),
    // division by zero and other operations stop with the same words.
    bigOp: (op, a, b) => {
      const symbols = { ADD: "+", SUB: "-", MUL: "*", DIV: "/", IDIV: "\\", MOD: "MOD", EQ: "=", NE: "<>", LT: "<", LE: "<=", GT: ">", GE: ">=" };
      const name = String(op).toUpperCase();
      if (!(name in symbols)) return fail("UXB_BIG_OP_UNSUPPORTED", `external-number operation unsupported: ${name}`);
      const toBigInteger = v => {
        if (typeof v === "bigint") return v;
        if (typeof v === "boolean") return v ? -1n : 0n;
        if (typeof v === "number" && Number.isInteger(v)) return BigInt(v);
        return fail("UXB_BIG_VALUE", `rejected value for BIGI: ${String(v)}`);
      };
      const x = toBigInteger(a), y = toBigInteger(b);
      switch (name) {
        case "ADD": return x + y;
        case "SUB": return x - y;
        case "MUL": return x * y;
        case "DIV": case "IDIV":
          if (y === 0n) return fail("UXB_BIG_OP_FAILED", `BIGI operation failed: ${symbols[name]}`);
          return x / y;
        case "MOD": {
          if (y === 0n) return fail("UXB_BIG_OP_FAILED", "BIGI operation failed: MOD");
          const r = x % y;
          return r < 0n ? r + (y < 0n ? -y : y) : r;
        }
        case "EQ": return x === y ? -1 : 0;
        case "NE": return x !== y ? -1 : 0;
        case "LT": return x < y ? -1 : 0;
        case "LE": return x <= y ? -1 : 0;
        case "GT": return x > y ? -1 : 0;
        default: return x >= y ? -1 : 0;
      }
    },
    print: (...args) => uxb.console.print(...args),
    println: (...args) => uxb.console.println(...args),
    printSeparator: kind => uxb.console.separator(kind),
    formatF32: value => uxb.console.formatF32(value),
    input: async (...args) => await uxb.input.prompt(...args),
    cls: () => { uxb.console.clear(); return uxb.canvas.clear(); },
    color: (...args) => { state.colorState = args; return 0; },
    locate: (row, col) => {
      state.cursor = { row: Math.max(1, Math.trunc(Number(row) || 1)), col: Math.max(1, Math.trunc(Number(col) || 1)) };
      state.printColumn = state.cursor.col - 1;
      if (state.sink && typeof state.sink.locate === "function") state.sink.locate(state.cursor.row, state.cursor.col);
      else if (typeof process !== "undefined" && process.stdout?.isTTY) process.stdout.write(`\x1b[${state.cursor.row};${state.cursor.col}H`);
      return 0;
    },
    randomize: value => uxb.random.seed(value),
    rnd: () => uxb.random.next(),
    typeOf: value => uxb.lang.typeOf(value),
    sizeOf: name => uxb.lang.sizeOf(name),
    offsetOf: (...args) => uxb.lang.offsetOf(...args),
    pointerOf: (...args) => uxb.lang.pointerOf(...args),
    arrayNew: (...args) => uxb.data.arrayNew(...args),
    arrayResize: (...args) => uxb.data.arrayResize(...args),
    refAlias: (...args) => uxb.data.refAlias(...args),
    arrayRelease: (...args) => uxb.data.arrayRelease(...args),
    arrayLoad: (...args) => uxb.data.arrayLoad(...args),
    arrayStore: (...args) => uxb.data.arrayStore(...args),
    arrayFieldLoad: (...args) => uxb.data.arrayFieldLoad(...args),
    inlineFieldLoad: (...args) => uxb.data.inlineFieldLoad(...args),
    unionIndexOffset: (...args) => uxb.data.unionIndexOffset(...args),
    inlineFieldStore: (...args) => uxb.data.inlineFieldStore(...args),
    inlineFieldRef: (...args) => uxb.data.inlineFieldRef(...args),
    arrayFieldStore: (...args) => uxb.data.arrayFieldStore(...args),
    arrayLBound: (...args) => uxb.data.arrayLBound(...args),
    arrayUBound: (...args) => uxb.data.arrayUBound(...args),
    memoryRefArray: (...args) => uxb.data.memoryRefArray(...args),
    memoryLoad: (...args) => uxb.memory.load(...args),
    memoryStore: (...args) => uxb.memory.store(...args),
    memoryCopy: (...args) => uxb.memory.copy(...args),
    memoryFill: (...args) => uxb.memory.fill(...args),
    memoryReadSequence: (...args) => uxb.memory.readSequence(...args),
    memoryWriteSequence: (...args) => uxb.memory.writeSequence(...args),
    objectNew: (...args) => uxb.object.create(...args),
    objectNewInternal: (className, args = []) => uxb.object.createInternal(className, args),
    instanceOf: (object, className) => uxb.object.instanceOf(object, className),
    fieldLoad: (...args) => uxb.object.fieldLoad(...args),
    fieldStore: (...args) => uxb.object.fieldStore(...args),
    unionFieldLoad: (...args) => uxb.object.unionFieldLoad(...args),
    unionFieldStore: (...args) => uxb.object.unionFieldStore(...args),
    registerClass: (...args) => uxb.object.registerClass(...args),
    callStaticMethod: (...args) => uxb.object.callStaticMethod(...args),
    callMethod: (...args) => uxb.object.callMethod(...args),
    virtualCall: (...args) => uxb.object.virtualCall(...args),
    objectDelete: (...args) => uxb.object.delete(...args),
    screen: (...args) => uxb.canvas.screen(...args),
    fillRect: (...args) => uxb.canvas.fillRect(...args),
    text: (...args) => uxb.canvas.text(...args),
    builtin: (...args) => uxb.lang.builtin(...args),
    callHost: async (...args) => await uxb.host.call(...args),
    lockEnter: async (...args) => await uxb.locks.enter(...args),
    lockLeave: (...args) => uxb.locks.leave(...args),
    lockMark: (...args) => uxb.locks.mark(...args),
    lockReleaseTo: (...args) => uxb.locks.releaseTo(...args),
    mutexNew: (...args) => uxb.locks.newMutex(...args),
    iterators: uxb.iterators,
  };

  Object.defineProperty(uxb, "compat", { value: compat, enumerable: false, configurable: false, writable: false });
  Object.defineProperty(globalObject, "uxb", { value: uxb, enumerable: true, configurable: true, writable: false });

  // Temporary migration bridge. New generated code must bind through globalThis.uxb.
  if (!globalObject.ux) globalObject.ux = compat;
})(globalThis);
