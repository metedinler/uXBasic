const advanceWasmCursor = value => {
  for (const ch of value) {
    if (ch === '\n') { printRow++; printColumn = 0; }
    else if (ch === '\r') printColumn = 0;
    else if (ch === '\t') printColumn += 8 - printColumn % 8;
    else if (ch === '\b') printColumn = Math.max(0, printColumn - 1);
    else if (ch.codePointAt(0) >= 32 && ch !== '\x7f') printColumn++;
  }
};

const formatWasmNumber = (value, digits) => {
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

// S-854: preserve the exact IEEE-754 F64 value when it enters an external
// BIGF/BIGD/BALL carrier. The ordinary number formatter stays compact; this
// path is only used by the external-number bridge.
const formatExactF64 = value => {
  if (!Number.isFinite(value)) return formatWasmNumber(value, 16);
  const bytes = new ArrayBuffer(8), view = new DataView(bytes);
  view.setFloat64(0, Number(value), false);
  const bits = view.getBigUint64(0, false), negative = (bits >> 63n) !== 0n;
  const exponent = (bits >> 52n) & 0x7ffn, fraction = bits & ((1n << 52n) - 1n);
  let mantissa, binaryExponent;
  if (exponent === 0n) { mantissa = fraction; binaryExponent = -1074; }
  else { mantissa = (1n << 52n) | fraction; binaryExponent = Number(exponent) - 1023 - 52; }
  if (mantissa === 0n) return '0';
  const sign = negative ? '-' : '';
  if (binaryExponent >= 0) return sign + (mantissa << BigInt(binaryExponent)).toString();
  const denominator = 1n << BigInt(-binaryExponent), whole = mantissa / denominator;
  let remainder = mantissa % denominator, digits = '';
  for (let i = 0; i < 80; i++) { remainder *= 10n; digits += (remainder / denominator).toString(); remainder %= denominator; }
  remainder *= 10n;
  let scaled = whole * (10n ** 80n) + BigInt(digits);
  if (remainder * 2n >= denominator) scaled++;
  let body = scaled.toString();
  if (body.length <= 80) body = '0'.repeat(81 - body.length) + body;
  body = body.slice(0, -80) + '.' + body.slice(-80);
  body = body.replace(/\.?0+$/, '');
  return sign + body;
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

// Included inside the generated WASM host closure. Values crossing the numeric
// ABI are JavaScript Numbers; i32 handles and keys are converted only at lookup.
const wasmMemory = () => {
  const memory = globalThis.uxbWasmInstance?.exports?.memory;
  if (!memory) throw new Error('UXB_WASM_MEMORY_UNBOUND');
  return memory;
};
const wasmManagedText = new Map();
const text = handle => {
  if (handle === 0) return '';
  if (wasmManagedText.has(handle | 0)) return wasmManagedText.get(handle | 0);
  const memory = wasmMemory();
  const h = handle >>> 0;
  if (h + 16 > memory.buffer.byteLength) throw new Error('UXB_WASM_STRING_DESCRIPTOR_BOUNDS');
  const descriptor = new DataView(memory.buffer, h, 16);
  const ptr = descriptor.getUint32(0, true);
  const length = descriptor.getUint32(4, true);
  if (ptr + length > memory.buffer.byteLength) throw new Error('UXB_WASM_STRING_DATA_BOUNDS');
  return new TextDecoder('utf-8', { fatal: true }).decode(new Uint8Array(memory.buffer, ptr, length));
};
// S-828: worker-side task failures use the same canonical WASM string decoder.
globalThis.uxbWasmText = text;
const internText = value => {
  const bytes = new TextEncoder().encode(String(value));
  if (bytes.length === 0) return 0;
  const handle = globalThis.uxbWasmInstance.exports.__uxb_str_alloc(bytes.length);
  const memory = wasmMemory(); // allocation can grow memory and detach the old view
  const ptr = new DataView(memory.buffer, handle, 16).getUint32(0, true);
  new Uint8Array(memory.buffer, ptr, bytes.length).set(bytes);
  wasmManagedText.set(handle | 0, String(value));
  return handle;
};
// S-764: SET members arrive with the emitter's value kind in the fourth host_call4
// argument, exactly like LISTADD/LISTSET: 3 = managed string handle, 2 = float,
// anything else = integer. Guessing "string handle first" turned the integers
// 7 and 9 into the same empty string, because any small integer is also a
// readable linear-memory address.
const setMember = (value, kind) => (kind|0) === 3 ? text(value) : ((kind|0) === 2 ? Number(value) : value|0);

// File services keep the canonical 1..255 channels and one-based positions.
// This is a host provider: bytes live in real Node files, strings stay in WASM
// linear memory. Browser hosts may supply the existing host_call16 contract.
const wasmFileFs = typeof require === 'function' && typeof process !== 'undefined' && process.versions?.node
  ? require('node:fs') : null;
// S-788: Node terminal provider for WASM (R2 motor sozlesmesi "Konsol, klavye, saat"). WASM host calls are
// synchronous, so standard input is read with blocking fs reads: INPUT and GETKEY wait as they do natively.
// Rules are the native runtime's: one shared byte stream, CR LF is one Enter (13), a lone LF is 13, INPUT
// takes one whole line, GETKEY fails when standard input has ended. A pipe or file is read to its end on first
// use (its bytes are the waiting keys); INKEY on a terminal keyboard cannot look without waiting inside a
// synchronous WASM call, so it is refused there instead of returning a false 0. Without Node every one of these
// is refused (UXB_HOST_BINDING_MISSING) unless the host supplies globalThis.uxbHostCall4.
const wasmTerminal = {
  bytes: [], ended: false, loaded: false, lastWasCr: false, raw: false,
  keySequences: { '[A': 72, '[B': 80, '[C': 77, '[D': 75, '[H': 71, '[F': 79, 'OH': 71, 'OF': 79, '[2~': 82, '[3~': 83, '[5~': 73, '[6~': 81 },
  node() {
    if (!wasmFileFs || !process.stdin) throw new Error('UXB_HOST_BINDING_MISSING: standard input needs the Node host or a host provider');
    return process.stdin;
  },
  isTty() { return !!this.node().isTTY; },
  setRaw(on) {
    const stdin = this.node();
    if (!stdin.isTTY || typeof stdin.setRawMode !== 'function' || this.raw === on) return;
    stdin.setRawMode(on);
    this.raw = on;
    if (on) process.once('exit', () => { try { stdin.setRawMode(false); } catch (_) {} });
  },
  readChunk() {
    const buf = Buffer.alloc(4096);
    for (;;) {
      try { return buf.subarray(0, wasmFileFs.readSync(0, buf, 0, buf.length, null)); }
      catch (error) { if (error && error.code === 'EAGAIN') continue; if (error && error.code === 'EOF') return buf.subarray(0, 0); throw error; }
    }
  },
  // Pipes and files: everything at once, the first time standard input is used.
  loadAll() {
    if (this.loaded || this.isTty()) return;
    this.loaded = true;
    for (;;) { const chunk = this.readChunk(); if (!chunk.length) break; for (const b of chunk) this.bytes.push(b); }
    this.ended = true;
  },
  // Terminal: one read (a key in raw mode, a line otherwise).
  readTty() {
    const chunk = this.readChunk();
    if (!chunk.length) { this.ended = true; return; }
    if (this.raw && chunk.length > 1 && chunk[0] === 27) {
      const code = this.keySequences[chunk.subarray(1).toString('latin1')];
      if (code !== undefined) { this.bytes.push(224, code); return; }
    }
    for (const b of chunk) this.bytes.push(b);
  },
  takeKey() {
    while (this.bytes.length) {
      const b = this.bytes.shift();
      if (b === 10 && this.lastWasCr) { this.lastWasCr = false; continue; }
      this.lastWasCr = b === 13;
      return b === 10 ? 13 : b;
    }
    return null;
  },
  getkey() {
    this.setRaw(true);
    this.loadAll();
    for (;;) {
      const key = this.takeKey();
      if (key !== null) return key;
      if (this.ended || !this.isTty()) throw new Error('UXB_GETKEY_NO_INPUT: GETKEY() has no key to wait for: standard input ended');
      this.readTty();
    }
  },
  inkey(flags) {
    if ((flags | 0) !== flags || (flags !== 0 && flags !== 1)) throw new Error('UXB_INKEY_FLAGS: INKEY flags must be 0 or 1, not ' + String(flags));
    if (this.isTty()) throw new Error('UXB_INKEY_HOST_UNSUPPORTED: INKEY() cannot check the terminal keyboard without waiting inside a WASM call; use GETKEY(), or the native or JS target');
    this.loadAll();
    const key = this.takeKey();
    return key === null ? 0 : key;
  },
  line() {
    this.setRaw(false);
    this.loadAll();
    if (this.lastWasCr && this.bytes[0] === 10) this.bytes.shift();
    while (this.bytes.indexOf(10) < 0 && !this.ended && this.isTty()) this.readTty();
    let end = this.bytes.indexOf(10);
    const lineBytes = this.bytes.splice(0, end < 0 ? this.bytes.length : end + 1);
    if (lineBytes.length && lineBytes[lineBytes.length - 1] === 10) lineBytes.pop();
    if (lineBytes.length && lineBytes[lineBytes.length - 1] === 13) lineBytes.pop();
    this.lastWasCr = false;
    return Buffer.from(lineBytes).toString('utf8');
  },
  // INPUT into a number: the leading number of the line, 0 when it does not start with one (native rule).
  inputFloat() { const m = /^\s*[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?/.exec(this.line()); return m ? Number(m[0]) : 0; },
  inputInt() { const m = /^\s*[+-]?\d+/.exec(this.line()); return m ? Number(m[0]) | 0 : 0; },
};
// S-362: DIR listing state (host ids 65/66).
let wasmDirList = [];
let wasmDirPos = 0;
// S-434: message of the last OPEN ("" = it worked), read by __UXB_OPEN_ERROR() (host id 67).
let wasmOpenError = '';
// host_call4 services of the terminal provider; undefined = not a terminal id.
const wasmTerminalCall4 = (id, a) => {
  if (!wasmFileFs && typeof globalThis.uxbHostCall4 === 'function') return undefined;   // a browser host's own provider
  switch (id | 0) {
    case 2: return (a | 0) === 3 ? internText(wasmTerminal.line()) : wasmTerminal.inputInt();
    case 190: return wasmTerminal.getkey();
    case 191: return wasmTerminal.inkey(a);
    case 192: wasmTerminal.node(); return Math.max(0, process.argv.length - 2);
    case 193: { wasmTerminal.node(); const i = a | 0; return internText(i < 0 ? '' : String(process.argv[i === 0 ? 1 : i + 1] ?? '')); }
    case 194: wasmTerminal.node(); return internText(String(process.env[text(a)] ?? ''));
  }
  return undefined;
};
// S-778: BIGINT on the WASM target. The value is a managed decimal-text handle (0 = never assigned = 0); host_call4
// id 195 does the exact BigInt work with the GMP (BIGI) rules of the native engines: / and \ truncate toward zero,
// MOD is never negative (mpz_mod), and the error words match theirs.
//   a = operation, b and c = operands (text handles), d = 1 when the caller wants an I32 number instead of text.
//   0 BIGINIT, 1 +, 2 -, 3 *, 4 /, 5 \, 6 MOD, 7 =, 8 <>, 9 <, 10 <=, 11 >, 12 >=, 13 negate, 14 text, 15 as I32, 16 from I32
const wasmBigValue = handle => {
  const source = text(handle).trim();
  if (source === '') return 0n;
  if (!/^[+-]?\d+$/.test(source)) throw new Error(`rejected value for BIGI: ${source}`);
  return BigInt(source);
};
const wasmBigNumber = value => {
  if (value < -2147483648n || value > 2147483647n) throw new Error(`BIGI value does not fit a 32-bit number: ${value}`);
  return Number(value);
};
const wasmExtBigParse = handle => {
  let source = text(handle).trim().toLowerCase(); if (source === '') source = '0';
  let exp = 0; const em = source.match(/e([+-]?\d+)$/);
  if (em) { exp = Number(em[1]); source = source.slice(0, em.index); }
  let sign = ''; if (source[0] === '-' || source[0] === '+') { sign = source[0] === '-' ? '-' : ''; source = source.slice(1); }
  const parts = source.split('.'); const whole = parts[0] || '0'; const frac = parts[1] || '';
  const digits = (whole + frac).replace(/^0+(?=\d)/, '') || '0'; let scale = frac.length - exp;
  let c = BigInt((sign === '-' ? '-' : '') + digits); if (c === 0n) scale = 0;
  while (scale > 0 && c % 10n === 0n) { c /= 10n; scale--; } return { c, s: scale };
};
const wasmExtPow10 = n => { let p = 1n; for (let i = 0; i < n; i++) p *= 10n; return p; };
const wasmExtText = v => { let c=v.c, neg=c<0n; if(neg)c=-c; let z=c.toString();
  if(v.s>0){if(z.length<=v.s)z='0'.repeat(v.s+1-z.length)+z;z=z.slice(0,-v.s)+'.'+z.slice(-v.s);} else if(v.s<0)z+='0'.repeat(-v.s);
  return (neg&&z!=='0'?'-':'')+z; };
const wasmExtBinaryConfig = (kind,precision=0) => { const k=kind|0; if(k===6)return {p:64,max:16383,minS:-16445,d:21}; if(k===7)return {p:113,max:16383,minS:-16494,d:36}; if((k===3||k===5)&&precision>0){const p=k===5?Math.max(256,precision):precision;return {p,max:null,minS:null,d:Math.floor(p*0.30103)+2};} return {p:256,max:null,minS:null,d:79}; };
const wasmExtBinaryRound = (m,e,kind=3,precision=0) => {
  const cfg=wasmExtBinaryConfig(kind,precision); if(m===0n)return {m:0n,e:0};
  const neg=m<0n; let q=neg?-m:m,p=cfg.p;
  if(cfg.minS!==null&&e<cfg.minS){
    const sh=cfg.minS-e,den=1n<<BigInt(sh); let z=q/den,r=q%den,h=den/2n;
    if(r>h||(r===h&&(z&1n)!==0n))z++; if(z===0n)return {m:0n,e:0}; q=z;e=cfg.minS;
  }
  let b=q.toString(2).length;
  if(b>p){
    const sh=b-p,mask=(1n<<BigInt(sh))-1n,r=q&mask,h=1n<<BigInt(sh-1); q>>=BigInt(sh);
    if(r>h||(r===h&&(q&1n)!==0n))q++; e+=sh; if(q>=(1n<<BigInt(p))){q>>=1n;e++;}
  } else if(b<p){const sh=p-b;q<<=BigInt(sh);e-=sh;}
  if(cfg.max!==null&&e+p-1>cfg.max)return {special:'INF',negative:neg};
  return {m:neg?-q:q,e};
};
const wasmExtBinaryFromText = (handle,kind=3,precision=0) => {
  let s=text(handle).trim(),neg=1n;
  if(/^[-+]?inf$/i.test(s))return {special:'INF',negative:s[0]==='-'};
  if(/^nan$/i.test(s))return {special:'NAN',negative:false};
  if(s[0]==='+')s=s.slice(1);else if(s[0]==='-'){neg=-1n;s=s.slice(1);}
  let e10=0,ep=s.search(/[eE]/);if(ep>=0){e10=Number(s.slice(ep+1));s=s.slice(0,ep);}const dot=s.indexOf('.'),fd=dot<0?0:s.length-dot-1,d=(dot<0?s:s.slice(0,dot)+s.slice(dot+1)).replace(/^0+(?=\d)/,'')||'0';
  let n=BigInt(d),den=10n**BigInt(Math.max(0,fd-e10));
  if(fd-e10<0)n*=10n**BigInt(-(fd-e10)); if(n===0n)return {m:0n,e:0};
  let e=n.toString(2).length-den.toString(2).length;
  const below=e>=0?n<(den<<BigInt(e)):(n<<BigInt(-e))<den;if(below)e--;
  const p=wasmExtBinaryConfig(kind,precision).p,sh=p-1-e;let sn=n,sd=den;
  if(sh>=0)sn<<=BigInt(sh);else sd<<=BigInt(-sh);
  let m=sn/sd,r=sn%sd,h=sd/2n;if(r>h||(r===h&&(m&1n)!==0n))m++;
  return wasmExtBinaryRound(neg*m,e-(p-1),kind,precision);
};
const wasmExtBinaryText = v => {
  if(v.special==='INF')return v.negative?'-INF':'INF';if(v.special==='NAN')return 'NAN';
  let m=v.m,e=v.e;if(m===0n)return '0';const neg=m<0n;if(neg)m=-m;let n=m,den=1n;
  if(e>=0)n<<=BigInt(e);else den<<=BigInt(-e);
  const cfg=wasmExtBinaryConfig(v.kind||3,v.precision||0),significant=cfg.d;
  const cmpPow10=k=>k>=0?(n<den*10n**BigInt(k)?-1:n>den*10n**BigInt(k)?1:0):(n*10n**BigInt(-k)<den?-1:n*10n**BigInt(-k)>den?1:0);
  let de=Math.floor((m.toString(2).length-1+e)*Math.log10(2));while(cmpPow10(de)<0)de--;while(cmpPow10(de+1)>=0)de++;
  let sn=n*10n**BigInt(significant-1),sd=den;if(de>=0)sd*=10n**BigInt(de);else sn*=10n**BigInt(-de);
  let q=sn/sd,r=sn%sd,h=sd/2n;if(r>h||(r===h&&(q&1n)!==0n))q++;if(q>=10n**BigInt(significant)){q/=10n;de++;}
  let z=q.toString().padStart(significant,'0'),tail=z.slice(1).replace(/0+$/,''),out;
  if(de<-4||de>=significant)out=z[0]+(tail?'.'+tail:'')+'e'+(de>=0?'+':'')+de;else{const pos=de+1;if(pos<=0)out='0.'+'0'.repeat(-pos)+z;else if(pos>=z.length)out=z+'0'.repeat(pos-z.length);else out=z.slice(0,pos)+'.'+z.slice(pos);out=out.replace(/(\.[0-9]*?)0+$/,'$1').replace(/\.$/,'');}
  return (neg?'-':'')+out;
};
const wasmExtBinaryOp = (op,a,b,want,kind=3,precision=0) => {
  const x=wasmExtBinaryFromText(a,kind,precision),y=wasmExtBinaryFromText(b,kind,precision);
  if(op===0||op===14)return internText(wasmExtBinaryText({...x,kind,precision}));
  if(op===13)return internText(wasmExtBinaryText(x.special?{...x,negative:!x.negative,kind,precision}:{m:-x.m,e:x.e,kind,precision}));
  if(x.special||y.special) {
    if(op>=7&&op<=12) {
      // S-878: IEEE comparisons with NaN are unordered; infinities compare
      // by sign against finite values and against each other.
      if(x.special==='NAN'||y.special==='NAN') return op===8?-1:0;
      const sign = v => v.negative ? -1 : 1;
      let cmp;
      if(x.special==='INF'&&y.special==='INF') cmp=sign(x)<sign(y)?-1:sign(x)>sign(y)?1:0;
      else if(x.special==='INF') cmp=sign(x)<0?-1:1;
      else if(y.special==='INF') cmp=sign(y)<0?1:-1;
      else cmp=0;
      const ok=op===7?cmp===0:op===8?cmp!==0:op===9?cmp<0:op===10?cmp<=0:op===11?cmp>0:cmp>=0;
      return ok?-1:0;
    }
    return internText('NAN');
  }
  const cmp=(u,v)=>{const e=Math.min(u.e,v.e),a=u.m<<BigInt(u.e-e),b=v.m<<BigInt(v.e-e);return a<b?-1:a>b?1:0;};
  if(op>=7&&op<=12){const c=cmp(x,y),ok=op===7?c===0:op===8?c!==0:op===9?c<0:op===10?c<=0:op===11?c>0:c>=0;return ok?-1:0;}
  let m,e;if(op===1||op===2){e=Math.min(x.e,y.e);m=(x.m<<BigInt(x.e-e))+(op===1?y.m<<BigInt(y.e-e):-(y.m<<BigInt(y.e-e)));}
  else if(op===3){m=x.m*y.m;e=x.e+y.e;}else if(op===4||op===5){
    // S-854: IEEE zero division belongs only to the F80/F128 extensions.
    // BIGF/BIGD remain exact external-number carriers and must reject / 0.
    if(y.m===0n) {
      if(kind!==6 && kind!==7) throw new Error('BIGF operation failed: /');
      return internText(x.m===0n?'NAN':((x.m<0n)!==(y.m<0n)?'-':'')+'INF');
    }
    const sh=kind===6||kind===7?Math.max(128,wasmExtBinaryConfig(kind).p+16):kind===5?wasmExtBinaryConfig(kind,precision).p+8:264;
    m=((x.m<0n)!==(y.m<0n)?-1n:1n)*((x.m<0n?-x.m:x.m)<<BigInt(sh))/(y.m<0n?-y.m:y.m);e=x.e-y.e-sh;
  }else throw new Error('external-number operation unsupported: '+op);
  const z=wasmExtBinaryRound(m,e,kind,precision);return internText(wasmExtBinaryText({...z,kind,precision}));
};
const wasmExtBinaryBallParse = (handle,kind=5,precision=0) => { const s=text(handle).trim(), p=s.split(/\s*\+\/\-\s*/); return { mid: wasmExtBinaryFromText(internText(p[0]||'0'),kind,precision), rad: wasmExtBinaryFromText(internText(p[1]||'0'),kind,precision) }; };
const wasmExtBinaryBallCalc = (op,x,y,kind=5,precision=0) => wasmExtBinaryFromText(wasmExtBinaryOp(op,internText(wasmExtBinaryText({...x,kind,precision})),internText(wasmExtBinaryText({...y,kind,precision})),0,kind,precision),kind,precision);
const wasmExtBinaryBallText = v => wasmExtBinaryText({...v.mid,kind:v.kind||5,precision:v.precision||0})+' +/- '+wasmExtBinaryText({...v.rad,kind:v.kind||5,precision:v.precision||0});
const wasmExtBinaryBallOp = (op,a,b,kind=5,precision=0) => {
  const x=wasmExtBinaryBallParse(a,kind,precision), y=wasmExtBinaryBallParse(b,kind,precision);
  if(op===0||op===14) return internText(wasmExtBinaryBallText({...x,kind,precision}));
  if(op>=7&&op<=12) return wasmExtBinaryOp(op,internText(wasmExtBinaryText({...x.mid,kind,precision})),internText(wasmExtBinaryText({...y.mid,kind,precision})),0,kind,precision);
  let mid,rad;
  if(op===1||op===2) { mid=wasmExtBinaryBallCalc(op,x.mid,y.mid,kind,precision); rad=wasmExtBinaryBallCalc(1,x.rad,y.rad,kind,precision); }
  else if(op===3) { mid=wasmExtBinaryBallCalc(3,x.mid,y.mid,kind,precision); const ax={...x.mid,m:x.mid.m<0n?-x.mid.m:x.mid.m}, ay={...y.mid,m:y.mid.m<0n?-y.mid.m:y.mid.m}; rad=wasmExtBinaryBallCalc(1,wasmExtBinaryBallCalc(3,ax,y.rad,kind,precision),wasmExtBinaryBallCalc(3,ay,x.rad,kind,precision),kind,precision); rad=wasmExtBinaryBallCalc(1,rad,wasmExtBinaryBallCalc(3,x.rad,y.rad,kind,precision),kind,precision); }
  else if(op===4||op===5) { if(y.mid.m===0n) throw new Error('BALL operation failed: /'); mid=wasmExtBinaryBallCalc(op,x.mid,y.mid,kind,precision); rad=wasmExtBinaryBallCalc(1,x.rad,y.rad,kind,precision); }
  else if(op===13) { mid=wasmExtBinaryBallCalc(13,x.mid,x.mid,kind,precision); rad=x.rad; }
  else throw new Error('external-number operation unsupported: '+op);
  return internText(wasmExtBinaryBallText({mid,rad,kind,precision}));
};
const wasmExtOp = (op,a,b,d,precision=0) => { const x=wasmExtBigParse(a), y=wasmExtBigParse(b), s=Math.max(x.s,y.s);
  const ax=x.c*wasmExtPow10(s-x.s), ay=y.c*wasmExtPow10(s-y.s); let q, scale;
  if(op===0||op===14)return internText(wasmExtText(x)); if(op===13)return (d|0)===1?wasmBigNumber(-x.c):internText(wasmExtText({c:-x.c,s:x.s}));
  if(op===1||op===2){q=op===1?ax+ay:ax-ay;scale=s;} else if(op===3){q=x.c*y.c;scale=x.s+y.s;}
  else if(op===4||op===5){if(y.c===0n)throw new Error('BIGF operation failed: /');const sg=(x.c<0n)!==(y.c<0n)?-1n:1n,px=x.c<0n?-x.c:x.c,py=y.c<0n?-y.c:y.c,n=precision>0?precision:80;q=sg*(px*wasmExtPow10(n))/py;scale=x.s-y.s+n;} 
  else if(op>=7&&op<=12){const cmp=ax<ay?-1:ax>ay?1:0,ok=op===7?cmp===0:op===8?cmp!==0:op===9?cmp<0:op===10?cmp<=0:op===11?cmp>0:cmp>=0;return ok?-1:0;}
  else throw new Error('external-number operation unsupported: '+op);
  const out={c:q,s:scale};while(out.s>0&&out.c%10n===0n){out.c/=10n;out.s--;} return (d|0)===1?wasmBigNumber(out.c/wasmExtPow10(out.s)):internText(wasmExtText(out));
};
const wasmBigCall4 = (id, a, b, c, d) => {
  if ((id | 0) !== 195) return undefined;
  const op = a | 0;
  if (op === 16) return internText(String(b | 0));
  // c=0 is the unused second operand for BIGINIT/negation; do not decode
  // it as a string descriptor before the operation branch.
  const bx=b===0?'0':text(b).trim(), by=c===0?'0':text(c).trim();
  const mode=d|0, hasPrecision=mode>=10000, kind=hasPrecision?Math.floor(mode/10000):(mode>=10?Math.floor(mode/10):0), precision=hasPrecision?Math.floor((mode%10000)/10):0, want=hasPrecision?mode%10:(mode>=10?mode%10:mode);
  if(kind===3||kind===6||kind===7)return wasmExtBinaryOp(op,b,c,want,kind,precision);
  if(kind===5)return wasmExtBinaryBallOp(op,b,c,kind,precision);
  if (kind===5 || want === 2 || /[.eE]/.test(bx) || /[.eE]/.test(by)) {
    const result = wasmExtOp(op,b,c,0,precision);
    if (kind===5 && op===14) return internText(text(result) + ' +/- 0');
    return result;
  }
  const x = wasmBigValue(b);
  if (op === 0 || op === 14) return internText(x.toString());
  if (op === 15) return wasmBigNumber(x);
  if (op === 13) return (d | 0) === 1 ? wasmBigNumber(-x) : internText((-x).toString());
  const y = wasmBigValue(c);
  let r;
  switch (op) {
    case 1: r = x + y; break;
    case 2: r = x - y; break;
    case 3: r = x * y; break;
    case 4: case 5:
      if (y === 0n) throw new Error(`BIGI operation failed: ${op === 4 ? '/' : '\\'}`);
      r = x / y; break;
    case 6: {
      if (y === 0n) throw new Error('BIGI operation failed: MOD');
      const m = x % y;
      r = m < 0n ? m + (y < 0n ? -y : y) : m; break;
    }
    case 7: return x === y ? -1 : 0;
    case 8: return x !== y ? -1 : 0;
    case 9: return x < y ? -1 : 0;
    case 10: return x <= y ? -1 : 0;
    case 11: return x > y ? -1 : 0;
    case 12: return x >= y ? -1 : 0;
    default: throw new Error(`external-number operation unsupported: ${op}`);
  }
  return (d | 0) === 1 ? wasmBigNumber(r) : internText(r.toString());
};
const wasmFiles = new Map();
const wasmFilePrint = [];
const fileInteger = (value, label, minimum = 0) => {
  if (!Number.isSafeInteger(value) || value < minimum) throw new Error('UXB_WASM_FILE_ARGUMENT: ' + label);
  return value;
};
const fileChannel = value => {
  const channel = fileInteger(value, 'channel must be in 1..255', 1);
  if (channel > 255) throw new Error('UXB_WASM_FILE_CHANNEL_RANGE: channel must be in 1..255, not ' + channel);
  return channel;
};
const fileState = channel => {
  channel = fileChannel(channel);
  const file = wasmFiles.get(channel);
  if (!file) throw new Error('UXB_WASM_FILE_NOT_OPEN: ' + channel);
  return file;
};
const fileCloseAll = () => {
  let failure;
  for (const [channel, file] of wasmFiles) {
    try { wasmFileFs.closeSync(file.fd); } catch (error) { failure ??= error; }
    wasmFiles.delete(channel);
  }
  wasmFilePrint.length = 0;
  if (failure) throw failure;
};
const fileWrite = (file, bytes) => {
  if (!file.writable) throw new Error('UXB_WASM_FILE_NOT_WRITABLE');
  let done = 0;
  while (done < bytes.length) {
    const count = wasmFileFs.writeSync(file.fd, bytes, done, bytes.length - done, file.position);
    if (count <= 0) throw new Error('UXB_WASM_FILE_SHORT_WRITE');
    done += count;
    file.position += count;
  }
  if (file.mode === 'APPEND') file.position = wasmFileFs.fstatSync(file.fd).size;
};
const filePosition = (file, position) => {
  position = fileInteger(position, 'position must be at least 1', 1);
  const offset = (position - 1) * (file.mode === 'RANDOM' ? file.recordLength : 1);
  fileInteger(offset, 'position overflow');
  return offset;
};
const wasmFileCall = (id, args) => {
  if (typeof globalThis.uxbHostCall16 === 'function') {
    const value = globalThis.uxbHostCall16(id, ...args);
    if (typeof value !== 'number' || Number.isNaN(value)) throw new Error('UXB_WASM_FILE_PROVIDER_RESULT');
    return value;
  }
  if (!wasmFileFs) throw new Error('UXB_WASM_FILE_PROVIDER_MISSING: file I/O requires a Node or browser host provider');
  const argc = args[8] | 0;
  try {
    if (id === 67) return internText(wasmOpenError);
    if (id === 50) {
      // S-434: a failed OPEN leaves its message for __UXB_OPEN_ERROR(); the statement the parser put after OPEN
      // throws it (catchable by TRY, same text as the MIR interpreter, native x64 and JS).
      wasmOpenError = '';
      const path = text(args[0]), rawMode = text(args[1]).toUpperCase();
      const mode = ({I:'INPUT', IN:'INPUT', O:'OUTPUT', A:'APPEND', B:'BINARY', R:'RANDOM', RAND:'RANDOM'})[rawMode] || rawMode;
      const chNum = Math.trunc(Number(args[2]));
      if (!(chNum >= 1 && chNum <= 255)) { wasmOpenError = 'UXB_FILE_OPEN: channel must be in 1..255, not ' + (Number.isFinite(chNum) ? chNum : 0); return 0; }
      const channel = fileChannel(args[2]);
      if (wasmFiles.has(channel)) throw new Error('UXB_WASM_FILE_CHANNEL_IN_USE: ' + channel);
      const flags = {INPUT:'r', OUTPUT:'w', APPEND:'a', BINARY:'r+', RANDOM:'r+'}[mode];
      if (!flags) throw new Error('UXB_WASM_FILE_MODE: ' + mode);
      const recordLength = mode === 'RANDOM' ? (argc === 4 ? fileInteger(args[3], 'record length', 1) : 4) : 0;
      let fd;
      const openMsg = 'UXB_FILE_OPEN: could not open ' + path + ' (missing, no access, or the folder does not exist)';
      try { fd = wasmFileFs.openSync(path, flags); }
      catch (error) {
        if ((mode !== 'BINARY' && mode !== 'RANDOM') || error.code !== 'ENOENT') { wasmOpenError = openMsg; return 0; }
        try { fd = wasmFileFs.openSync(path, 'w+'); } catch { wasmOpenError = openMsg; return 0; }
      }
      try {
        const position = mode === 'APPEND' ? wasmFileFs.fstatSync(fd).size : 0;
        wasmFiles.set(channel, {fd, mode, position, recordLength,
          readable:mode !== 'OUTPUT' && mode !== 'APPEND', writable:mode !== 'INPUT'});
      } catch (error) { wasmFileFs.closeSync(fd); throw error; }
      return 1;
    }
    if (id === 51) {
      if (!argc) { fileCloseAll(); return 1; }
      const channel = fileChannel(args[0]), file = fileState(channel);
      wasmFileFs.closeSync(file.fd);
      wasmFiles.delete(channel);
      return 1;
    }
    if (id === 60) {
      const context = wasmFilePrint.pop();
      if (!context) throw new Error('UXB_WASM_FILE_PRINT_CONTEXT');
      const lineEnd = typeof process !== 'undefined' && process.platform === 'win32' ? '\r\n' : '\n';
      const tail = context.sep === ';' || context.sep === ',' ? '' : lineEnd;
      fileWrite(fileState(context.channel), new TextEncoder().encode(context.text + tail));
      return 1;
    }
    if (id === 59) {
      const context = wasmFilePrint[wasmFilePrint.length - 1];
      if (!context) throw new Error('UXB_WASM_FILE_PRINT_CONTEXT');
      const kind = args[9] | 0;
      context.text += kind === 1 ? text(args[0]) : kind === 2 ? formatWasmNumber(Math.fround(args[0]), 7) : fmtNum(args[0]);
      context.sep = text(args[1]);
      if (context.sep === ',') context.text += '\t';
      else if (context.sep === ' ') context.text += ' ';
      return 0;
    }
    // S-362: KILL / MKDIR / RMDIR / NAME answer 1 (done) or 0 (failed); the parser turns 0 into THROW "UXB_FILE_...".
    if (id >= 61 && id <= 64) {
      try {
        const p = text(args[0]);
        if (id === 61) { if (!wasmFileFs.statSync(p).isFile()) return 0; wasmFileFs.unlinkSync(p); return 1; }
        if (id === 62) { wasmFileFs.mkdirSync(p); return 1; }
        if (id === 63) { wasmFileFs.rmdirSync(p); return 1; }
        const q = text(args[1]);
        if (p === '' || q === '' || wasmFileFs.existsSync(q)) return 0;
        wasmFileFs.renameSync(p, q); return 1;
      } catch { return 0; }
    }
    // S-362: DIR(pattern) / DIR() -- the same list and order as ux_runtime_core.js and the native runtime.
    if (id === 65) {
      wasmDirList = []; wasmDirPos = 0;
      const pat = text(args[0]);
      if (pat === '') return internText('');
      const cut = Math.max(pat.lastIndexOf('/'), pat.lastIndexOf('\\'));
      const dir = cut >= 0 ? pat.slice(0, cut + 1) : '';
      let mask = cut >= 0 ? pat.slice(cut + 1) : pat;
      if (mask === '*.*') mask = '*';
      const re = new RegExp('^' + mask.replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*').replace(/\?/g, '.') + '$', 'i');
      const fold = (s) => s.replace(/[A-Z]/g, (c) => c.toLowerCase());
      try {
        wasmDirList = wasmFileFs.readdirSync(dir === '' ? '.' : dir, { withFileTypes: true })
          .filter((e) => e.isFile() && re.test(e.name)).map((e) => e.name)
          .sort((a, b) => { const x = fold(a), y = fold(b); return x < y ? -1 : x > y ? 1 : 0; });
      } catch { wasmDirList = []; }
      if (wasmDirList.length === 0) return internText('');
      wasmDirPos = 1;
      return internText(wasmDirList[0]);
    }
    if (id === 66) return internText(wasmDirPos < wasmDirList.length ? wasmDirList[wasmDirPos++] : '');
    const file = fileState(args[0]);
    if (id === 58) {
      if (!file.writable) throw new Error('UXB_WASM_FILE_NOT_WRITABLE');
      wasmFilePrint.push({channel:args[0], text:'', sep:''});
      return 0;
    }
    if (id === 55) return file.position >= wasmFileFs.fstatSync(file.fd).size ? -1 : 0;
    if (id === 56) return wasmFileFs.fstatSync(file.fd).size;
    if (id === 54) {
      if (argc === 2) {
        if (file.mode !== 'BINARY' && file.mode !== 'RANDOM') throw new Error('UXB_WASM_FILE_SEEK_MODE');
        file.position = filePosition(file, args[1]);
      }
      return file.mode === 'RANDOM' ? Math.floor(file.position / file.recordLength) + 1 : file.position + 1;
    }
    if (id === 57) {
      if (!file.readable) throw new Error('UXB_WASM_FILE_NOT_READABLE');
      const parts = [], buffer = Buffer.alloc(4096);
      for (;;) {
        const count = wasmFileFs.readSync(file.fd, buffer, 0, buffer.length, file.position);
        if (!count) break;
        const newline = buffer.subarray(0, count).indexOf(10);
        const length = newline < 0 ? count : newline;
        parts.push(Buffer.from(buffer.subarray(0, length)));
        file.position += length + (newline < 0 ? 0 : 1);
        if (newline >= 0) break;
      }
      let bytes = Buffer.concat(parts);
      if (bytes.length && bytes[bytes.length - 1] === 13) bytes = bytes.subarray(0, bytes.length - 1);
      return internText(new TextDecoder('utf-8', {fatal:true, ignoreBOM:true}).decode(bytes));
    }
    if (id === 52 || id === 53) {
      if (file.mode !== 'BINARY' && file.mode !== 'RANDOM') throw new Error('UXB_WASM_FILE_BINARY_MODE');
      const isGet = id === 52;
      if (isGet && !file.readable) throw new Error('UXB_WASM_FILE_NOT_READABLE');
      if (!isGet && !file.writable) throw new Error('UXB_WASM_FILE_NOT_WRITABLE');
      const hasPosition = argc >= (isGet ? 2 : 3);
      const hasWidth = argc === (isGet ? 3 : 4);
      const width = hasWidth ? args[2] : file.mode === 'RANDOM' ? file.recordLength : 4;
      if (![1,2,4].includes(width) || (file.mode === 'RANDOM' && width !== file.recordLength))
        throw new Error('UXB_WASM_FILE_TRANSFER_WIDTH: requires 1, 2 or 4 bytes and matching RANDOM length');
      if (hasPosition && args[1] >= 0) file.position = filePosition(file, args[1]);
      const buffer = Buffer.alloc(width);
      if (isGet) {
        const count = wasmFileFs.readSync(file.fd, buffer, 0, width, file.position);
        if (count !== width) throw new Error('UXB_WASM_FILE_READ_PAST_END');
        file.position += count;
        return width === 4 ? buffer.readInt32LE() : buffer.readUIntLE(0, width);
      }
      const value = args[argc - 1];
      if (!Number.isSafeInteger(value)) throw new Error('UXB_WASM_FILE_BINARY_INTEGER_REQUIRED');
      if (width === 4) buffer.writeInt32LE(value | 0);
      else buffer.writeUIntLE((value >>> 0) & (width === 1 ? 255 : 65535), 0, width);
      fileWrite(file, buffer);
      return width;
    }
    throw new Error('UXB_WASM_FILE_OPERATION_UNBOUND: ' + id);
  } catch (error) {
    throw new Error('UXB_WASM_FILE_IO: ' + error.message, {cause:error});
  }
};
globalThis.uxbWasmCloseFiles = fileCloseAll;
const radixText = (value, base) => {
  let q = typeof value === 'bigint' ? value : BigInt(Math.trunc(Number(value) || 0));
  if (q < 0n) q = BigInt.asUintN(64, q);
  const out = q.toString(base | 0);
  return (base | 0) === 16 ? out.toUpperCase() : out;
};
const stringOp = (id, a, b) => {
  switch (id | 0) {
    case 1: return internText(text(a) + text(b));
    case 2: return text(a) === text(b) ? 0 : text(a) < text(b) ? -1 : 1;
    case 3: { const r = (typeof arrays !== 'undefined' && arrays.get) ? arrays.get(a|0) : null; return r ? r.data.length : text(a).length; }
    case 4: { const s = text(a); if (!s.length) throw new Error("ASC empty string"); return s.codePointAt(0); } // S-841: ilk kod noktasi (text() UTF-8 cozulmus Unicode dizesi verir)
    case 5: { const cp = Number(a); if (!Number.isInteger(cp) || cp < 0 || cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) throw new Error("UXB_CHR_RANGE: CHR code point must be 0..&H10FFFF and not a surrogate"); return internText(String.fromCodePoint(cp)); } // S-841: internText UTF-8 e kodlar
    case 6: return internText(text(a).slice(0, Math.max(0, b | 0)));
    case 7: return internText(b > 0 ? text(a).slice(-b) : '');
    // S-857: ASCII-only case mapping, the same bytes as MIR and the native runtime.
    case 8: return internText(text(a).replace(/[a-z]/g, (c) => c.toUpperCase()));
    case 9: return internText(text(a).replace(/[A-Z]/g, (c) => c.toLowerCase()));
    // S-824: TRIM ailesi yalniz bosluk (CHR(32)) kirpar; sekme/satir sonu korunur (AST/MIR/native ile ayni).
    case 10: return internText(text(a).replace(/^ +| +$/g, ''));
    case 11: return internText(text(a).replace(/^ +/, ''));
    case 12: return internText(text(a).replace(/ +$/, ''));
    case 13: return internText(radixText(a, 16));
    case 14: return internText(radixText(a, 8));
    case 15: return internText(radixText(a, 2));
    case 16: { const raw = new TextEncoder().encode(text(a)); const p = b|0; if (p < 0 || p >= raw.length) return 1; const c = raw[p]; return c < 192 ? 1 : c < 224 ? 2 : c < 240 ? 3 : 4; }
    // S-823: SPACE(n) -> n bosluk; n <= 0 bos metin (AST/MIR/native ile ayni).
    case 17: return internText(' '.repeat(Math.max(0, a | 0)));
    // S-807: CPLEN(s) / LEN(CODEPOINT, s) -> kod noktasi sayisi. text() UTF-8'i JS metnine cozer; vekil ciftler
    // (BMP disi) tek kod noktasidir, bu yuzden Array.from ile sayilir.
    case 18: return Array.from(text(a)).length;
    // R2 D-056/057: LEN(GRAPHEME, s) -> Unicode bolutleyicisiyle grafem kumesi sayisi; saglayici yoksa acik hata.
    case 19: {
      if (typeof Intl === 'undefined' || typeof Intl.Segmenter !== 'function') throw new Error('UXB_GRAPHEME_PROVIDER_MISSING: LEN(GRAPHEME) needs Intl.Segmenter');
      let n = 0; for (const _ of new Intl.Segmenter('und', { granularity: 'grapheme' }).segment(text(a))) n++; return n;
    }
    // R2 v5: metin ROL(20)/ROR(21)/SHL(22)/SHR(23) grafem birimiyle; negatif miktar yonu cevirir; bosluk dolgusu.
    case 20: case 21: case 22: case 23: {
      if (typeof Intl === 'undefined' || typeof Intl.Segmenter !== 'function') throw new Error('UXB_GRAPHEME_PROVIDER_MISSING: text ROL/ROR/SHL/SHR needs Intl.Segmenter');
      const g = Array.from(new Intl.Segmenter('und', { granularity: 'grapheme' }).segment(text(a)), (x) => x.segment);
      let amt = Math.trunc(Number(b)); let kind = (id | 0) - 20;
      if (amt < 0) { amt = -amt; kind = kind === 0 ? 1 : kind === 1 ? 0 : kind === 2 ? 3 : 2; }
      const n = g.length; let out;
      if (n === 0) out = '';
      else if (kind === 0 || kind === 1) { let k = amt % n; if (kind === 1) k = (n - k) % n; out = g.slice(k).join('') + g.slice(0, k).join(''); }
      else if (amt >= n) out = ' '.repeat(n);
      else if (kind === 2) out = g.slice(amt).join('') + ' '.repeat(amt);
      else out = ' '.repeat(amt) + g.slice(0, n - amt).join('');
      return internText(out);
    }
    case 99: throw new Error(text(a));
    default: throw new Error('UXB_WASM_STRING_OPERATION_UNBOUND:' + id);
  }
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

// S-341/S-163: WASM uses the same xoshiro256** + SplitMix64 stream as MIR,
// native x64 and JS. Math.random() made explicit RANDOMIZE seeds diverge.
const wasmRngMask = 0xffffffffffffffffn;
const wasmRngRotl = (v, n) => ((v << BigInt(n)) | (v >> BigInt(64 - n))) & wasmRngMask;
const wasmRngSplitMix = value => {
  const x = (value + 0x9e3779b97f4a7c15n) & wasmRngMask;
  let z = x;
  z = ((z ^ (z >> 30n)) * 0xbf58476d1ce4e5b9n) & wasmRngMask;
  z = ((z ^ (z >> 27n)) * 0x94d049bb133111ebn) & wasmRngMask;
  return [((z ^ (z >> 31n)) & wasmRngMask), x];
};
let wasmRng0 = 0n, wasmRng1 = 0n, wasmRng2 = 0n, wasmRng3 = 0n;
const wasmRngSeed = seed => {
  let x; try { x = BigInt(seed ?? 1); } catch (_) { x = 1n; }
  let q = wasmRngSplitMix(x); wasmRng0 = q[0]; q = wasmRngSplitMix(q[1]); wasmRng1 = q[0];
  q = wasmRngSplitMix(q[1]); wasmRng2 = q[0]; q = wasmRngSplitMix(q[1]); wasmRng3 = q[0];
};
const wasmRngNext = () => {
  const result = (wasmRngRotl((wasmRng1 * 5n) & wasmRngMask, 7) * 9n) & wasmRngMask;
  const t = (wasmRng1 << 17n) & wasmRngMask;
  wasmRng2 = (wasmRng2 ^ wasmRng0) & wasmRngMask;
  wasmRng3 = (wasmRng3 ^ wasmRng1) & wasmRngMask;
  wasmRng1 = (wasmRng1 ^ wasmRng2) & wasmRngMask;
  wasmRng0 = (wasmRng0 ^ wasmRng3) & wasmRngMask;
  wasmRng2 = (wasmRng2 ^ t) & wasmRngMask;
  wasmRng3 = wasmRngRotl(wasmRng3, 45);
  return Number(result >> 11n) / 9007199254740992;
};
wasmRngSeed(0x5eed0000c0ffee01n);

const hostNumber4 = (id, a, b, c, d) => {
  switch (id | 0) {
    case 1: write(a); return a;
    case 2: return wasmTerminal.inputFloat(); // S-788: INPUT into F32/F64
    case 3: { const d = new Date(); return d.getHours() * 3600 + d.getMinutes() * 60 + d.getSeconds() + d.getMilliseconds() / 1000; } // S-624: TIMER = yerel gece yarisindan beri kesirli saniye
    case 4: return wasmRngNext();
    case 5: wasmRngSeed(a); return a;
    case 10: return Math.abs(a);
    case 11: return Math.sqrt(a);
    case 12: return Math.sin(a);
    case 13: return Math.cos(a);
    case 14: return Math.tan(a);
    case 15: return Math.atan(a);
    case 16: return Math.log(a);
    case 17: return Math.exp(a);
    case 18: return Math.pow(a, b);
    case 19: return Math.trunc(a);
    case 20: return Math.floor(a);
    case 21: case 22: {
      const lower = Math.floor(a);
      const fraction = a - lower;
      return fraction < 0.5 ? lower : fraction > 0.5 ? lower + 1 : lower % 2 === 0 ? lower : lower + 1;
    }
    case 23: return Math.sign(a);
    // TIP-P1b: BOOLEAN -1/0 over the f64 ABI (UXBWasmConvert F64->BOOLEAN keeps -1/0).
    case 36: return Number.isNaN(a) ? -1 : 0;
    case 37: return a === Infinity || a === -Infinity ? -1 : 0;
    case 38: return Number.isFinite(a) ? -1 : 0;
    case 24: return a;
    case 25: return Math.fround(a);
    case 26: case 27: case 28: case 29: case 30: { const mode = (id|0)===27 ? 1 : (id|0)===28 ? 2 : (id|0)===29 ? 3 : (id|0)===30 ? 4 : Number(b || 0); if (mode === 2) return Math.trunc(a); if (mode === 3) return Math.floor(a); if (mode === 4) return Math.ceil(a); const lo = Math.floor(a); const f = a - lo; return f < 0.5 ? lo : f > 0.5 ? lo + 1 : (mode === 1 ? (a < 0 ? lo : lo + 1) : (lo % 2 === 0 ? lo : lo + 1)); }
    case 33: return uxbVal(text(a));
    // TIP-P2b: tipli parse; F64 tasiyici (I64/U64 2^53 ustu S085 genis I64 ile birlikte acik).
    case 39: return uxbParseNum.raw(text(a), b | 0, c | 0)[0];
    case 40: case 41: case 42: case 43: case 44: case 45: case 46: case 47: case 48: case 49: {
      const r = uxbParseNum(text(a), (id | 0) - 39, b | 0); return r[0] ? 0 : Number(r[1]);
    }
    // Collection calls can arrive through the numeric lane when their MIR
    // result is inferred as a scalar handle/value. Keep the same handle ABI
    // as host_call4 so LIST/DICT/SET lowering is target-consistent.
    case 110: { const h=nextHandle++; collections.set(h,{kind:'LIST',value:[]}); return h; }
    // d carries the static collection element kind: 1=I64, 2=F64, 3=STRING.
    case 111: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.push((d|0)===3?text(b):((d|0)===2?Number(b):b|0)); return -1; }
    case 112: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); const v=c.value[b|0]; return (d|0)===3?internText(String(v??'')):((d|0)===2?Number(v??0):Number(v??0)|0); }
    case 113: { const col=collections.get(a|0); if(!col) throw new Error('UXB_COLLECTION_MISSING:'+a); col.value[b|0]=(d|0)===3?text(c):((d|0)===2?Number(c):c|0); return -1; }
    case 114: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.splice(b|0,1); return -1; }
    case 115: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.length=0; return -1; }
    case 116: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return c.value.length; }
    case 120: { const h=nextHandle++; collections.set(h,{kind:'DICT',value:new Map()}); return h; }
    case 121: { const col=collections.get(a|0); if(!col) throw new Error('UXB_COLLECTION_MISSING:'+a); col.value.set(text(b|0),c|0); return -1; }
    case 122: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); const k=text(b|0); if(!c.value.has(k)) throw new Error('UXB_COLLECTION_KEY: DICT key not found'); return Number(c.value.get(k)); }
    case 123: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return c.value.has(text(b|0))?-1:0; }
    case 124: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.clear(); return -1; }
    case 125: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return c.value.size; }
    case 126: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return internText(Array.from(c.value.keys())[b|0]??''); }
    case 127: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return Number(Array.from(c.value.values())[b|0]??0); }
    case 128: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.delete(text(b)); return -1; }
    case 130: { const h=nextHandle++; collections.set(h,{kind:'SET',value:new Set()}); return h; }
    case 131: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.add(setMember(b, d)); return -1; }
    case 132: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return c.value.has(setMember(b, d))?-1:0; }
    case 133: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.delete(setMember(b, d)); return -1; }
    case 134: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.clear(); return -1; }
    case 135: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return c.value.size; }
    case 136: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return internText(String(Array.from(c.value.values())[b|0]??'')); }
    case 34: return internText(fmtNum(a));
    // S-854: BIGF ingress must follow the source-decimal -> 256-bit carrier
    // contract shared with JS. String(number) is the shortest round-trip
    // decimal; wasmExtBinaryFromText performs the canonical 256-bit rounding.
    case 198: return internText(Number.isFinite(a) ? String(a) : formatExactF64(a));
    case 35: return internText(formatWasmNumber(Math.fround(a), 7));
    case 86: case 87: {
      const array = arrays.get(a | 0);
      if (!array) throw new Error('UXB_WASM_ARRAY_MISSING:' + a);
      if (array.stale) throw new Error('UXB_REF_STALE: stale REF after REDIM');
      const index = (b | 0) - array.lower;
      if (index < 0 || index >= array.data.length) throw new Error('array index out of bounds');
      const code = c % 16, offset = Math.floor(c / 16);
      // STRING stores its stable linear-memory descriptor handle in an ABI-sized slot.
      const spec = {1:['Int8',1],2:['Uint8',1],3:['Int16',2],4:['Uint16',2],5:['Int32',4],6:['Uint32',4],9:['Float32',4],10:['Float64',8],11:['Uint32',8]}[code];
      if (!spec || offset < 0 || !Number.isSafeInteger(offset)) throw new Error('UXB_WASM_RECORD_FIELD_RANGE');
      let bytes = array.data[index];
      if (bytes !== 0 && !(bytes instanceof ArrayBuffer)) throw new Error('UXB_WASM_RECORD_ARRAY_TYPE');
      if (!bytes || bytes.byteLength < offset + spec[1]) {
        const grown = new ArrayBuffer(offset + spec[1]);
        if (bytes) new Uint8Array(grown).set(new Uint8Array(bytes));
        array.data[index] = bytes = grown;
      }
      const view = new DataView(bytes);
      if (id === 87) view['set' + spec[0]](offset, d, true);
      return view['get' + spec[0]](offset, true);
    }
    case 81: case 82: {
      const array = arrays.get(a | 0);
      if (!array) throw new Error('UXB_WASM_ARRAY_MISSING:' + a);
      const index = (b | 0) - array.lower;
      if (index < 0 || index >= array.data.length) throw new Error('array index out of bounds');
      if (id === 82) array.data[index] = c;
      return Number(array.data[index] ?? 0);
    }
    default: throw new Error('UXB_WASM_NUMERIC_OPERATION_UNBOUND:' + id);
  }
};
