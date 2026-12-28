// uXBasic grafem kumesi tablo ureticisi (R2 D-056/057, v5 2.3: LEN(GRAPHEME,s) gercek grafem sayar).
// Kaynak: calistiran Node'un Intl.Segmenter'i (Unicode surumu process.versions.unicode). Ozellikler
// Segmenter'a kucuk sinama dizileri sorularak cikarilir; boylece tablo tahmin degil, o Unicode surumunun
// kendi davranisidir. Ardindan ayni kurallar (UAX #29 GB3..GB999, GB9c dahil) bu dosyadaki JS kopyasiyla
// uygulanir ve her kod noktasi icin Segmenter'a karsi denetlenir. Uyusmazlik varsa tablo YAZILMAZ.
//   node tools/unicode/uxb_grafem_tablo_uret.mjs [--root <uxb>] [--check]
// Cikti: src/common/uxb_grapheme_table_generated.fbs, native/uxb_runtime/uxb_grapheme_table_generated.h
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
const rootIdx = args.indexOf('--root');
const root = rootIdx >= 0 ? path.resolve(args[rootIdx + 1]) : path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const checkOnly = args.includes('--check');
if (typeof Intl === 'undefined' || typeof Intl.Segmenter !== 'function') {
  console.error('UXB_GRAPHEME_PROVIDER_MISSING: bu Node surumunde Intl.Segmenter yok');
  process.exit(2);
}
const seg = new Intl.Segmenter('und', { granularity: 'grapheme' });
const count = s => { let n = 0; for (const _ of seg.segment(s)) n++; return n; };
const one = s => count(s) === 1;
const ch = cp => String.fromCodePoint(cp);

// Ozellik kodlari (tablodaki deger). Bit 5 (32) = Extended_Pictographic, bit 6..7 = InCB.
const P = { OTHER: 0, CR: 1, LF: 2, CONTROL: 3, EXTEND: 4, ZWJ: 5, RI: 6, PREPEND: 7, SPACINGMARK: 8, L: 9, V: 10, T: 11, LV: 12, LVT: 13 };
const EXTPICT = 32, INCB_CONSONANT = 64, INCB_LINKER = 128, INCB_EXTEND = 192;

const reRI = /^\p{Regional_Indicator}$/u;
const reEP = /^\p{Extended_Pictographic}$/u;
const KA = 'क', VIRAMA = '्', ACUTE = '́', SMILE = '\u{1F600}';

function hangul(cp) {
  if ((cp >= 0x1100 && cp <= 0x115F) || (cp >= 0xA960 && cp <= 0xA97C)) return P.L;
  if ((cp >= 0x1160 && cp <= 0x11A7) || (cp >= 0xD7B0 && cp <= 0xD7C6)) return P.V;
  if ((cp >= 0x11A8 && cp <= 0x11FF) || (cp >= 0xD7CB && cp <= 0xD7FB)) return P.T;
  if (cp >= 0xAC00 && cp <= 0xD7A3) return ((cp - 0xAC00) % 28 === 0) ? P.LV : P.LVT;
  return -1;
}

function classify(cp) {
  if (cp === 0x0D) return P.CR;
  if (cp === 0x0A) return P.LF;
  if (cp === 0x200D) return P.ZWJ | INCB_EXTEND;
  const c = ch(cp);
  let base;
  const h = hangul(cp);
  if (h >= 0) base = h;
  else if (reRI.test(c)) base = P.RI;
  else if (!one(c + ACUTE)) base = P.CONTROL;               // GB4: Control'den sonra Extend bile ayrilir
  else if (one('a' + c)) {                                  // GB9/GB9a: onceki harfe yapisir
    base = one(SMILE + c + '‍' + SMILE) ? P.EXTEND : P.SPACINGMARK; // GB11 yalniz Extend'i gecirir
  } else if (one(c + 'a')) base = P.PREPEND;                 // GB9b: sonrakine yapisir
  else if (one(c + c)) {
    // Hangul araligi disinda L/V/T sinifi (Unicode 16: Kirat Rai unlu isaretleri V'dir): GB6..GB8 ile ayir.
    if (one('ᄀ' + c)) base = P.V;                       // L x V
    else if (one(c + 'ᅡ')) base = P.L;                  // L x V
    else if (one('가' + c)) base = P.T;                  // LV x T
    else base = P.OTHER;
  } else base = P.OTHER;
  let v = base;
  if (reEP.test(c)) v |= EXTPICT;
  // GB9c InCB: Consonant (Linker uzerinden baska Consonant'a baglanir), Linker, Extend.
  if (base === P.OTHER && one(KA + VIRAMA + c)) v |= INCB_CONSONANT;
  else if ((base === P.EXTEND) && one(KA + c + KA)) v |= INCB_LINKER;
  else if ((base === P.EXTEND) && one(KA + c + VIRAMA + KA)) v |= INCB_EXTEND;
  return v;
}

// Kural uygulamasi: FB ve C++ kopyalari ile ayni durum makinesi.
export function graphemeCount(cps, prop) {
  if (cps.length === 0) return 0;
  let n = 1;
  let prev = prop(cps[0]);
  let riRun = (prev & 31) === P.RI ? 1 : 0;
  let emoji = (prev & EXTPICT) ? 1 : 0;      // 1: ExtPict Extend*, 2: ... ZWJ
  let incb = ((prev & 192) === INCB_CONSONANT) ? 1 : 0; // 1: Consonant [Extend]*, 2: ... Linker gorulmus
  for (let i = 1; i < cps.length; i++) {
    const cur = prop(cps[i]);
    const pb = prev & 31, cb = cur & 31, ci = cur & 192;
    let brk = true;
    if (pb === P.CR && cb === P.LF) brk = false;                                   // GB3
    else if (pb === P.CR || pb === P.LF || pb === P.CONTROL) brk = true;           // GB4
    else if (cb === P.CR || cb === P.LF || cb === P.CONTROL) brk = true;           // GB5
    else if (pb === P.L && (cb === P.L || cb === P.V || cb === P.LV || cb === P.LVT)) brk = false; // GB6
    else if ((pb === P.LV || pb === P.V) && (cb === P.V || cb === P.T)) brk = false;   // GB7
    else if ((pb === P.LVT || pb === P.T) && cb === P.T) brk = false;              // GB8
    else if (cb === P.EXTEND || cb === P.ZWJ) brk = false;                         // GB9
    else if (cb === P.SPACINGMARK) brk = false;                                    // GB9a
    else if (pb === P.PREPEND) brk = false;                                        // GB9b
    else if (incb === 2 && ci === INCB_CONSONANT) brk = false;                     // GB9c
    else if (emoji === 2 && (cur & EXTPICT)) brk = false;                          // GB11
    else if (pb === P.RI && cb === P.RI && (riRun % 2) === 1) brk = false;         // GB12/13
    if (brk) n++;
    // durumlari ilerlet
    if (cb === P.RI) riRun = (brk ? 1 : riRun + 1); else riRun = 0;
    if (cur & EXTPICT) emoji = 1;
    else if (emoji === 1 && cb === P.EXTEND) emoji = 1;
    else if (emoji === 1 && cb === P.ZWJ) emoji = 2;
    else emoji = 0;
    if (ci === INCB_CONSONANT) incb = 1;
    else if (incb >= 1 && ci === INCB_LINKER) incb = 2;
    else if (incb >= 1 && ci === INCB_EXTEND) { /* durum korunur */ }
    else incb = 0;
    prev = cur;
  }
  return n;
}

const table = new Uint8Array(0x110000);
for (let cp = 0; cp < 0x110000; cp++) {
  if (cp >= 0xD800 && cp <= 0xDFFF) { table[cp] = P.CONTROL; continue; }
  table[cp] = classify(cp);
}
const prop = cp => table[cp];

// Dogrulama: her kod noktasi bes baglamda + ozel diziler.
const contexts = [c => c, c => 'a' + c, c => c + 'a', c => c + c, c => c + ACUTE, c => KA + VIRAMA + c, c => SMILE + '‍' + c, c => '\u{1F1F9}' + c];
let checked = 0, bad = 0; const badSamples = [];
const verify = s => {
  checked++;
  const cps = Array.from(s, x => x.codePointAt(0));
  const want = count(s), got = graphemeCount(cps, prop);
  if (want !== got) { bad++; if (badSamples.length < 20) badSamples.push(cps.map(x => x.toString(16)).join(' ') + ` want=${want} got=${got}`); }
};
for (let cp = 0; cp < 0x110000; cp++) {
  if (cp >= 0xD800 && cp <= 0xDFFF) continue;
  const c = ch(cp);
  for (const f of contexts) verify(f(c));
}
for (const s of ['mete', 'ü', 'é', '\u{1F1F9}\u{1F1F7}', '\u{1F469}‍\u{1F52C}', '\u{1F1F9}\u{1F1F7}\u{1F1FA}', '\r\n', 'a\r\nb',
  'क्ष', 'क्‍ष', 'कि', '각', '각', '\u{1F44D}\u{1F3FD}', 'Türkçe ğ ş ı İ',
  '\u{1F468}‍\u{1F469}‍\u{1F467}‍\u{1F466}', 'ä́b', '؀a', '\u{1F3F3}️‍\u{1F308}']) verify(s);

console.log(`unicode=${process.versions.unicode} denetim=${checked} uyusmaz=${bad}`);
if (bad) { console.log(badSamples.join('\n')); process.exit(1); }

// Araliklara sikistir
const ranges = [];
let start = 0;
for (let cp = 1; cp <= 0x110000; cp++) {
  if (cp === 0x110000 || table[cp] !== table[start]) {
    if (table[start] !== 0) ranges.push([start, cp - 1, table[start]]);
    start = cp;
  }
}
const hex = v => '&H' + v.toString(16).toUpperCase();
const stamp = `Unicode ${process.versions.unicode} (Node ${process.version} Intl.Segmenter); ${ranges.length} aralik; denetim ${checked}, uyusmaz 0`;

let fb = `' URETILMIS DOSYA - elle degistirme. tools/unicode/uxb_grafem_tablo_uret.mjs\n' ${stamp}\n`;
fb += `#ifndef UXB_GRAPHEME_TABLE_GENERATED_FBS\n#define UXB_GRAPHEME_TABLE_GENERATED_FBS\n`;
fb += `Const UXB_GRAPHEME_RANGE_COUNT = ${ranges.length}\n`;
fb += `Dim Shared UXBGraphemeRangeStart(0 To ${ranges.length - 1}) As Long = { _\n`;
const fbList = (sel) => { let out = ''; for (let i = 0; i < ranges.length; i += 12) out += '    ' + ranges.slice(i, i + 12).map(sel).join(', ') + (i + 12 < ranges.length ? ', _\n' : ' _\n'); return out; };
fb += fbList(r => hex(r[0])) + `}\n`;
fb += `Dim Shared UXBGraphemeRangeEnd(0 To ${ranges.length - 1}) As Long = { _\n` + fbList(r => hex(r[1])) + `}\n`;
fb += `Dim Shared UXBGraphemeRangeProp(0 To ${ranges.length - 1}) As UByte = { _\n` + fbList(r => String(r[2])) + `}\n`;
fb += `#endif\n`;

let h = `// URETILMIS DOSYA - elle degistirme. tools/unicode/uxb_grafem_tablo_uret.mjs\n// ${stamp}\n#pragma once\n#include <cstdint>\n`;
h += `static const int32_t uxb_grapheme_range_count = ${ranges.length};\n`;
h += `static const uint32_t uxb_grapheme_ranges[][3] = {\n`;
for (let i = 0; i < ranges.length; i += 6) h += '    ' + ranges.slice(i, i + 6).map(r => `{0x${r[0].toString(16)}u,0x${r[1].toString(16)}u,${r[2]}u}`).join(',') + ',\n';
h += `};\n`;

const out = [[path.join(root, 'src', 'common', 'uxb_grapheme_table_generated.fbs'), fb.replace(/\n/g, '\r\n')],
             [path.join(root, 'native', 'uxb_runtime', 'uxb_grapheme_table_generated.h'), h]];
for (const [p, text] of out) {
  const cur = fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : null;
  if (checkOnly) { console.log((cur === text ? '[GUNCEL] ' : '[ESKI] ') + p); continue; }
  fs.writeFileSync(p, text);
  console.log('[YAZILDI] ' + p);
}
