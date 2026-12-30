(() => {
const objects = new Map(); const arrays = new Map(); const inlineFields = new Map(); const collections = new Map(); const iterators = new Map(); const rationals = new Map(); const dataItems = []; const dataLabels = new Map(); let dataCursor = 0; let iteratorLastHasValue = 0; let iteratorLastAggregateIndex = -1; let nextHandle = 1; let nextRational = 1;
const ratNorm=(n,d)=>{n=BigInt(n);d=BigInt(d);if(d===0n)throw new Error('RATIONAL divide by zero');if(d<0n){n=-n;d=-d;}let a=n<0n?-n:n,b=d;while(b){const t=a%b;a=b;b=t;}return [n/a,d/a];}; const ratNew=(n,d)=>{const p=ratNorm(n,d),h=nextRational++;rationals.set(h,p);return h;}; const rat=(h)=>{const p=rationals.get(h|0);return p||[BigInt(h|0),1n];};
const classes = new Map();
const fields = new Map();
const rngMask=0xffffffffffffffffn; const rngRot=(v,n)=>((v<<BigInt(n))|(v>>BigInt(64-n)))&rngMask; const rngSm=(v)=>{const x=(v+0x9e3779b97f4a7c15n)&rngMask;let z=x;z=((z^(z>>30n))*0xbf58476d1ce4e5b9n)&rngMask;z=((z^(z>>27n))*0x94d049bb133111ebn)&rngMask;return [(z^(z>>31n))&rngMask,x];}; let rng0=0n,rng1=0n,rng2=0n,rng3=0n; const rngSeed=(seed)=>{let x;try{x=BigInt(seed??1)}catch(_){x=1n}let q=rngSm(x);rng0=q[0];q=rngSm(q[1]);rng1=q[0];q=rngSm(q[1]);rng2=q[0];q=rngSm(q[1]);rng3=q[0];}; const rngNext=()=>{const r=(rngRot((rng1*5n)&rngMask,7)*9n)&rngMask,t=(rng1<<17n)&rngMask;rng2=(rng2^rng0)&rngMask;rng3=(rng3^rng1)&rngMask;rng1=(rng1^rng2)&rngMask;rng0=(rng0^rng3)&rngMask;rng2=(rng2^t)&rngMask;rng3=rngRot(rng3,45);return Number(r>>11n)/9007199254740992;}; rngSeed(0x5eed0000c0ffee01n);
const fmtNum = (v) => { if(typeof v!=='number') return String(v); if(v===0) return '0'; if(Number.isNaN(v)) return 'NAN'; if(!Number.isFinite(v)) return v<0?'-INF':'INF'; if(Number.isSafeInteger(v)) return String(v); const d=16; const p=v.toExponential(d-1).split('e'); const x=Number(p[1]); if(x<-4||x>=d){ const m=p[0].indexOf('.')>=0?p[0].replace(/\.?0+$/,''):p[0]; const e=String(Math.abs(x)); return m+'e'+(x<0?'-':'+')+(e.length<2?'0'+e:e); } const f=v.toFixed(Math.max(0,d-1-x)); return f.indexOf('.')>=0?f.replace(/\.?0+$/,''):f; };
let printColumn=0, printRow=1;
const write = (v) => { const t=fmtNum(v); advanceWasmCursor(t); if(globalThis.ux&&typeof globalThis.ux.print==='function') globalThis.ux.print(t); else if(typeof process!=='undefined'&&process.stdout) process.stdout.write(t); else console.log(t); };
const hashField = (v) => { let h=0x811c9dc5; for(const c of String(v).toUpperCase()){ h ^= c.charCodeAt(0); h = Math.imul(h,0x01000193); } return h|0; };
let wasmRtTrapOn=false, wasmRtTrapPending=false, wasmRtTrapMsg='';
const hostCall4 = (id,a,b,c,d) => {
  switch(id|0) {
    case 1: { const rp=rationals.get(a|0); if(rp) write(rp[0].toString()+'/'+rp[1].toString()); else write(a|0); return a|0; } case 170: return ratNew(BigInt(a|0),1n); case 171: return ratNew(BigInt(a|0),BigInt(b|0)); case 172: {const x=rat(a),y=rat(b);return ratNew(x[0]*y[1]+y[0]*x[1],x[1]*y[1]);} case 173: {const x=rat(a),y=rat(b);return ratNew(x[0]*y[1]-y[0]*x[1],x[1]*y[1]);} case 174: {const x=rat(a),y=rat(b);return ratNew(x[0]*y[0],x[1]*y[1]);} case 175: {const x=rat(a),y=rat(b);return ratNew(x[0]*y[1],x[1]*y[0]);} case 176: {const x=rat(a),y=rat(b);return x[0]===y[0]&&x[1]===y[1]?-1:0;} case 177: {const x=rat(a),y=rat(b);return x[0]*y[1]>y[0]*x[1]?-1:0;} case 1000: if(globalThis.ux&&globalThis.ux.println) { globalThis.ux.println(); advanceWasmCursor('\n'); } else write((typeof process!=='undefined'&&process.platform==='win32')?'\r\n':'\n'); return 0;
    case 1001: write(' '.repeat(14-(printColumn%14))); return 0; case 1002: write(' '); return 0;
    case 3: { const d=new Date(); return (d.getHours()*3600+d.getMinutes()*60+d.getSeconds())|0; } case 4: return rngNext(); case 5: rngSeed(a); return a|0;
    case 6: return printRow; case 7: return printColumn+1;
    case 69: wasmRtTrapOn=true; return 0; case 70: return wasmRtTrapPending?1:0; case 71: { const m=wasmRtTrapMsg; wasmRtTrapPending=false; wasmRtTrapMsg=''; return internText(m); } case 72: { if(!wasmRtTrapOn){ const e=new Error('division by zero'); e.uxbRuntimeError=true; throw e; } wasmRtTrapPending=true; wasmRtTrapMsg='division by zero'; return 0; }
    case 68: { const e=new Error('memory range out of bounds: '+(a>>>0)+'+'+(b>>>0)); e.uxbRuntimeError=true; throw e; }
    case 8: printRow=1; printColumn=0; if(typeof globalThis.ux?.cls==='function') globalThis.ux.cls(); else if(typeof process!=='undefined'&&process.stdout?.isTTY) process.stdout.write('\x1b[2J\x1b[H'); return 0;
    case 9: printRow=Math.max(1,a|0); printColumn=Math.max(1,b|0)-1; if(typeof globalThis.ux?.locate==='function') globalThis.ux.locate(printRow,printColumn+1); else if(typeof process!=='undefined'&&process.stdout?.isTTY) process.stdout.write('\x1b['+printRow+';'+(printColumn+1)+'H'); return 0;
    case 10: return Math.abs(a|0)|0; case 11: return Math.sqrt(a|0)|0; case 12: return Math.sin(a|0)|0; case 13: return Math.cos(a|0)|0;
    case 14: return Math.tan(a|0)|0; case 15: return Math.atan(a|0)|0; case 16: return Math.log(a|0)|0; case 17: return Math.exp(a|0)|0;
    case 18: { let x=BigInt(a|0), e=b|0; if(e<0){ if(x===0n) throw new Error('UXB_DIV_ZERO: division by zero'); if(x===1n) return 1; if(x===-1n) return (e%2===0)?1:-1; return 0; } let r=1n; while(e>0){ if(e&1) r=BigInt.asIntN(64,r*x); e=Math.floor(e/2); if(e>0) x=BigInt.asIntN(64,x*x); } return Number(BigInt.asIntN(32,r))|0; }
    case 80: { const h=nextHandle++; const n=Math.max(0,a|0); arrays.set(h,{lower:c|0,data:new Array(n).fill(b|0)}); return h|0; }
    case 81: { const r=arrays.get(a|0); if(!r) throw new Error('UXB_WASM_ARRAY_MISSING:'+a); const i=(b|0)-(r.lower|0); if(i<0||i>=r.data.length) throw new Error('array index out of bounds'); return Number(r.data[i]||0)|0; }
    case 82: { const r=arrays.get(a|0); if(!r) throw new Error('UXB_WASM_ARRAY_MISSING:'+a); const i=(b|0)-(r.lower|0); if(i<0||i>=r.data.length) throw new Error('array index out of bounds'); r.data[i]=c|0; return c|0; }
    case 83: { const r=arrays.get(a|0); if(!r) throw new Error('UXB_WASM_ARRAY_MISSING:'+a); return r.lower|0; }
    case 84: { const r=arrays.get(a|0); if(!r) throw new Error('UXB_WASM_ARRAY_MISSING:'+a); return ((r.lower|0)+r.data.length-1)|0; }
    case 85: { const r=arrays.get(a|0); if(!r) throw new Error('UXB_WASM_ARRAY_MISSING:'+a); const lo=b|0, hi=c|0, n=hi-lo+1; if(n<0||n>268435455) throw new Error('array invalid bounds or byte size overflow'); const data=new Array(n).fill(0); if(d){const start=Math.max(lo,r.lower),end=Math.min(hi,r.lower+r.data.length-1); for(let i=start;i<=end;i++) data[i-lo]=r.data[i-r.lower];} if((r.refs|0)>0){ r.stale=true; const h=nextHandle++; arrays.set(h,{lower:lo,data}); return h|0; } r.data=data; r.lower=lo; return a|0; }
    case 86: { const r=arrays.get(a|0); if(!r) throw new Error('UXB_WASM_ARRAY_MISSING:'+a); return r.data.length|0; }
    case 88: { const r=arrays.get(a|0); if(!r) throw new Error('UXB_WASM_ARRAY_MISSING:'+a); r.refs=(r.refs|0)+1; return a|0; }
    case 89: { const r=arrays.get(a|0); if(r){ r.data=[]; } return 0; }
    case 110: { const h=nextHandle++; collections.set(h,{kind:'LIST',value:[]}); return h|0; }
    case 111: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.push((d|0)===3?text(b):((d|0)===2?Number(b):b|0)); return -1; }
    case 112: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); const v=c.value[b|0]; return (d|0)===3?internText(String(v??'')):((d|0)===2?Number(v??0):Number(v??0)|0); }
    case 113: { const col=collections.get(a|0); if(!col) throw new Error('UXB_COLLECTION_MISSING:'+a); col.value[b|0]=(d|0)===3?text(c):((d|0)===2?Number(c):c|0); return -1; }
    case 114: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.splice(b|0,1); return -1; }
    case 115: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.length=0; return -1; }
    case 116: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return c.value.length|0; }
    case 120: { const h=nextHandle++; collections.set(h,{kind:'DICT',value:new Map()}); return h|0; }
    case 121: { const col=collections.get(a|0); if(!col) throw new Error('UXB_COLLECTION_MISSING:'+a); col.value.set(text(b),c|0); return -1; }
    case 122: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); const k=text(b); if(!c.value.has(k)) throw new Error('UXB_COLLECTION_KEY: DICT key not found'); return Number(c.value.get(k))|0; }
    case 123: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return c.value.has(text(b))?-1:0; }
    case 124: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.clear(); return -1; }
    case 125: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return c.value.size|0; }
    case 126: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return internText(Array.from(c.value.keys())[b|0]??''); }
    case 127: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return Number(Array.from(c.value.values())[b|0]??0)|0; }
    case 130: { const h=nextHandle++; collections.set(h,{kind:'SET',value:new Set()}); return h|0; }
    case 131: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.add(setMember(b, d)); return -1; }
    case 132: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return c.value.has(setMember(b, d))?-1:0; }
    case 133: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.delete(setMember(b, d)); return -1; }
    case 134: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); c.value.clear(); return -1; }
    case 135: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return c.value.size|0; }
    case 136: { const c=collections.get(a|0); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+a); return internText(String(Array.from(c.value.values())[b|0]??'')); }
    case 143: { const it=iterators.get(a|0); return it&&it.lastHasValue?-1:0; }
    case 142: { const it=iterators.get(a|0); if(!it) return 0; it.closed=true; it.values=[]; it.lastHasValue=0; return 0; }
    case 144: { const it=iterators.get(a|0); if(!it||it.closed) throw new Error('UXB_ITER_HANDLE'); return typeof it.aux==='string'?internText(it.aux):Number(it.aux??0); }
    case 96: { if(!objects.has(a|0)) throw new Error('UXB_OBJECT_TARGET_MISSING: method call on a null object reference'); return a|0; }
    case 97: { const e=new Error('UXB_PROGRAM_END'); e.uxbProgramEnd=true; throw e; }
    case 200: { const k=a|0; if(k===1) wasmShell.timeout=Math.max(0,b|0); else if(k===2) wasmShell.runPath=text(b); else if(k===3) wasmShell.outPath=text(b); else if(k===4) wasmShell.errPath=text(b); else if(k===5) wasmShell.nowait=true; return 0; }
    case 201: { const o=wasmShell; wasmShell={nowait:false,timeout:0,runPath:'',outPath:'',errPath:''}; const cmd=text(a); if(cmd.trim()==='') throw new Error('SHELL failed: empty shell command');
 const cp=require('child_process'), fs=require('fs'); const win=process.platform==='win32'; const file=win?'cmd.exe':'sh'; const argv=win?['/d','/s','/c','"'+cmd+'"']:['-c',cmd];
 const base={cwd:o.runPath||undefined,windowsVerbatimArguments:win,windowsHide:true}; if(o.nowait){ const so=o.outPath?fs.openSync(o.outPath,'w'):'ignore', se=o.errPath?fs.openSync(o.errPath,'w'):'ignore'; const ch=cp.spawn(file,argv,{...base,detached:true,stdio:['ignore',so,se]}); ch.unref(); wasmShellOut=''; wasmShellErr=''; return 0; }
 const r=cp.spawnSync(file,argv,{...base,timeout:o.timeout>0?o.timeout:undefined,encoding:'utf8',maxBuffer:1<<30}); if(r.error&&r.error.code==='ETIMEDOUT') throw new Error('SHELL failed: shell timeout'); if(r.error) throw new Error('SHELL failed: '+r.error.message);
 wasmShellOut=String(r.stdout??''); wasmShellErr=String(r.stderr??''); if(o.outPath&&wasmShellOut.trim()!=='') fs.writeFileSync(o.outPath,wasmShellOut); if(o.errPath&&wasmShellErr.trim()!=='') fs.writeFileSync(o.errPath,wasmShellErr); return (r.status??0)|0; }
    case 202: return internText(wasmShellOut);
    case 203: return internText(wasmShellErr);
    case 160: { const k=a|0; if(k!==0 && !dataLabels.has(text(k))) dataLabels.set(text(k),dataItems.length); dataItems.push(b|0); return b|0; }
    case 161: { if(dataCursor>=dataItems.length) throw new Error('UXB_DATA_EXHAUSTED'); return dataItems[dataCursor++]|0; }
    case 162: { const k=a|0; if(k===0){ dataCursor=0; return 0; } const n=text(k); if(!dataLabels.has(n)) throw new Error('UXB_DATA_LABEL_UNKNOWN: '+n); dataCursor=dataLabels.get(n); return 0; }
  }
  { const term = wasmTerminalCall4(id, a); if (term !== undefined) return term|0; } // S-788: INPUT, GETKEY, INKEY, ARGC, ARGV, ENVIRON
  { const big = wasmBigCall4(id, a, b, c, d); if (big !== undefined) return big|0; } // S-778: BIGINT (BigInt text handles)
  if(typeof globalThis.uxbHostCall4==='function') return globalThis.uxbHostCall4(id,a,b,c,d)|0;
  throw new Error('uXBasic WASM host import is not bound: id='+id);
};
let wasmShell = {nowait:false,timeout:0,runPath:'',outPath:'',errPath:''}; let wasmShellOut = ''; let wasmShellErr = '';
const wasmTasks = new Map(); let wasmTaskPendingI64 = null; let wasmTaskLast = 0;
const wasmTaskFailure = (t) => { if(t.status==='ERROR'){ t.read=true; return 'gorev hatasi ('+t.name+'): '+t.error; } if(t.status==='CANCELLED'){ t.read=true; return 'gorev iptal edildi ('+t.name+'): CANCELLED'; } return ''; };
globalThis.uxbWasmTasksFinish = () => { for(const t of wasmTasks.values()){ if(t.kind==='TASK' && t.status==='ERROR' && !t.read) throw new Error('okunmamis gorev hatasi ('+t.name+'): '+t.error); } };
const hostCall16 = (id,...a) => {
  const x = a.concat(new Array(16).fill(0)).slice(0,16).map(Number);
  if(id>=50&&id<=67) return wasmFileCall(id,x);   /* S-362: 61..64 KILL/MKDIR/RMDIR/NAME, 65/66 DIR; S-434: 67 OPEN error */
  switch(id|0) {
    case 145: { const k=(x[0]|0)+'|'+(x[1]|0), r=inlineFields.get(k); if(!r){ const j=(x[2]|0)-(x[3]|0); if(j<0||j>=Math.max(0,x[4]|0)) throw new Error('array index out of bounds'); return 0; } const i=(x[2]|0)-(r.lower|0); if(i<0||i>=r.data.length) throw new Error('array index out of bounds'); return Number(r.data[i]??0); }
    case 146: { const k=(x[0]|0)+'|'+(x[1]|0), lo=x[4]|0, n=Math.max(0,x[5]|0); let r=inlineFields.get(k); if(!r){ r={lower:lo,data:new Array(n).fill(0)}; inlineFields.set(k,r); } const i=(x[2]|0)-(r.lower|0); if(i<0||i>=r.data.length) throw new Error('array index out of bounds'); r.data[i]=x[3]; return x[3]; }
    case 147: { const k=(x[0]|0)+'|'+(x[1]|0), lo=x[2]|0, n=Math.max(0,x[3]|0); let r=inlineFields.get(k); if(!r){ r={lower:lo,data:new Array(n).fill(0)}; inlineFields.set(k,r); } const h=nextHandle++; arrays.set(h,{lower:r.lower,data:r.data,inlineKey:k}); return h|0; }
    case 148: { const suffix='|'+(x[0]|0); for(const it of iterators.values()){ if(iteratorLastAggregateIndex<0||iteratorLastAggregateIndex>=it.values.length) continue; const cell=it.values[iteratorLastAggregateIndex]; if(cell instanceof ArrayBuffer){ const dv=new DataView(cell); return dv.byteLength>=4?dv.getInt32(0,true):0; } } for(const [k,r] of inlineFields){ if(!k.endsWith(suffix)) continue; const i=iteratorLastAggregateIndex-(r.lower|0); if(i<0||i>=r.data.length) throw new Error('array index out of bounds'); return Number(r.data[i]??0); } return 0; }
    case 90: { const classId=x[0]; const spec=classes.get(classId); if(!spec) throw new Error('UXB_CLASS_NOT_REGISTERED:'+classId); const obj={__uxbClassId:classId,__uxbFields:new Map()}; const h=nextHandle++; objects.set(h,obj); const inst=globalThis.uxbWasmInstance; const construct=(id)=>{ const cur=classes.get(id); if(!cur) throw new Error('UXB_CLASS_NOT_REGISTERED:'+id); if(cur.ctor){ const fn=wasmExport(inst,cur.ctor); if(typeof fn!=='function') throw new Error('UXB_CONSTRUCTOR_NOT_FOUND:'+cur.ctor); fn(h,...Array.from({length:cur.ctorParamCount},(_,i)=>x[2+i])); } }; construct(classId); return h|0; }
    case 91: { const o=objects.get(x[0]); if(!o) throw new Error('UXB_OBJECT_TARGET_MISSING: field access on a null object reference'); return Number(o.__uxbFields.get(x[1])??0); }
    case 92: { const o=objects.get(x[0]); if(!o) throw new Error('UXB_OBJECT_TARGET_MISSING: field access on a null object reference'); o.__uxbFields.set(x[1],x[2]); return x[2]; }
    case 94: { const o=objects.get(x[0]); if(!o) throw new Error('UXB_OBJECT_TARGET_MISSING: method call on a null object reference'); const slot=x[1]; const spec=classes.get(o.__uxbClassId); const fnName=spec&&spec.slots&&spec.slots[slot]; if(!fnName) throw new Error('UXB_VTABLE_SLOT_MISSING:'+slot); const inst=globalThis.uxbWasmInstance; const fn=wasmExport(inst,fnName); if(typeof fn!=='function') throw new Error('UXB_METHOD_NOT_FOUND:'+fnName); const rv=fn(x[0],x[2],x[3],x[4],x[5],x[6],x[7],x[8],x[9],x[10],x[11],x[12],x[13],x[14],x[15]); if(Array.isArray(rv)){ globalThis.uxbByRefTail=rv.slice(1); return Number(rv[0]??0); } globalThis.uxbByRefTail=null; return Number(rv??0); }
    case 95: { const o=objects.get(x[0]); if(!o||o.__uxbDestroying) return 0; o.__uxbDestroying=true; const inst=globalThis.uxbWasmInstance; const destroy=(id)=>{ const cur=classes.get(id); if(!cur) throw new Error('UXB_CLASS_NOT_REGISTERED:'+id); if(cur.dtor){ const fn=wasmExport(inst,cur.dtor); if(typeof fn!=='function') throw new Error('UXB_DESTRUCTOR_NOT_FOUND:'+cur.dtor); fn(x[0]); } if(cur.base>=0) destroy(cur.base); }; destroy(o.__uxbClassId); objects.delete(x[0]); return 0; }
    case 98: { const target=x[1]|0; if(!classes.has(target)) throw new Error('UXB_CLASS_NOT_REGISTERED: INSTANCEOF unknown class '+target); const o=objects.get(x[0]); if(!o) return 0; let cur=o.__uxbClassId|0; for(let hop=0;hop<=64&&cur>=0;hop++){ if(cur===target) return -1; const s=classes.get(cur); if(!s) break; cur=s.base|0; } return 0; }
    case 140: { const source=x[0]|0, rawKind=text(x[1]).toUpperCase(), kind=rawKind.startsWith('ARRAY:')?'ARRAY':rawKind, policy=text(x[2]).toUpperCase(); let values=[]; let aux=[]; let live=null; if(kind==='STRING'){ values=Array.from(text(source)); } else if(kind==='ARRAY'){ const a=arrays.get(source); if(!a) throw new Error('UXB_ARRAY_MISSING:'+source); values=a.data; live=a; } else { const c=collections.get(source); if(!c) throw new Error('UXB_COLLECTION_MISSING:'+source); if(kind==='DICT'){ values=Array.from(c.value.keys(), k=>internText(k)); aux=Array.from(c.value.values()); } else { values=Array.from(c.value.values()); if(kind==='SET') aux=values.map((_,i)=>i); } live=c; } const snapshot=policy==='SNAPSHOT'; const it={values:snapshot?values.slice():values, auxValues:snapshot?aux.slice():aux, live, cursor:0, closed:false, snapshot, lastHasValue:0, aux:0}; const h=nextHandle++; iterators.set(h,it); return h|0; }
    case 141: { const it=iterators.get(x[0]|0); if(!it||it.closed||it.cursor>=it.values.length){ if(it) it.lastHasValue=0; iteratorLastHasValue=0; iteratorLastAggregateIndex=-1; return 0; } const n=it.cursor++, v=it.values[n]; it.aux=it.auxValues&&it.auxValues.length>n?it.auxValues[n]:0; it.lastHasValue=1; iteratorLastHasValue=1; iteratorLastAggregateIndex=n; return typeof v==='string'?internText(v):(typeof v==='number'&&Number.isFinite(v)&&!Number.isInteger(v)&&Math.abs(v)<2147483648?v:(Number(v??0)|0)); }   /* S-853: a fractional F64 element stays whole (host_number16); integers keep the I32 wrap */
    case 142: { const it=iterators.get(x[0]|0); if(!it) return 0; it.closed=true; it.values=[]; it.lastHasValue=0; return 0; }
    case 180: { const h=nextHandle++; let err=''; if(x[1]){ try { err=text(x[2]|0); } catch(e) { err=String(x[2]); } } const v=wasmTaskPendingI64!==null?wasmTaskPendingI64:x[0]; wasmTaskPendingI64=null; wasmTasks.set(h,{kind:'TASK',name:text(x[3]|0).toUpperCase(),status:x[1]?'ERROR':'DONE',value:v,error:err,read:false}); return h; }
    case 181: { const t=wasmTasks.get(x[0]|0); if(!t||t.kind!=='TASK') throw new Error((x[2]?'TASK.JOIN()':'TASK.RESULT')+': bos (NULL) gorev tutamaci'); const f=wasmTaskFailure(t); if(f) throw new Error(f); wasmTaskLast=t.value; return Number(t.value); }
    case 182: { const t=wasmTasks.get(x[0]|0); if(!t||t.kind!=='TASK') return internText('PENDING'); if(t.status==='ERROR'||t.status==='CANCELLED') t.read=true; return internText(t.status); }
    case 183: { const t=wasmTasks.get(x[0]|0); if(!t||t.kind!=='TASK') return internText(''); if(t.error!=='') t.read=true; return internText(t.error); }
    case 184: { const t=wasmTasks.get(x[0]|0); if(!t||t.kind!=='TASK') throw new Error('TASK.WAIT(): bos (NULL) gorev tutamaci'); return 0; }
    case 185: { const t=wasmTasks.get(x[0]|0); if(!t||t.kind!=='TASK') throw new Error('TASK.CANCEL(): bos (NULL) gorev tutamaci'); if(t.status==='PENDING'){ t.status='CANCELLED'; t.error='CANCELLED'; } return 0; }
    case 186: { const h=nextHandle++; wasmTasks.set(h,{kind:'TASKGROUP',members:[]}); return h; }
    case 187: { const g=wasmTasks.get(x[0]|0); if(!g||g.kind!=='TASKGROUP') throw new Error('TASKGROUP.ADD(): bos (NULL) grup tutamaci'); const t=wasmTasks.get(x[1]|0); if(!t||t.kind!=='TASK') throw new Error('TASKGROUP.ADD(): arguman bir TASK olmali'); g.members.push(t); return 0; }
    case 188: { const g=wasmTasks.get(x[0]|0); if(!g||g.kind!=='TASKGROUP') throw new Error('TASKGROUP.JOIN(): bos (NULL) grup tutamaci'); for(const m of g.members){ const f=wasmTaskFailure(m); if(f) throw new Error(f); } return 0; }
  }
  if(typeof globalThis.uxbHostCall16==='function') return globalThis.uxbHostCall16(id,...x)|0;
  throw new Error('uXBasic WASM host_call16 is not bound: id='+id);
};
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
const text = handle => {
  if (handle === 0) return '';
  const memory = wasmMemory();
  const h = handle >>> 0;
  if (h + 16 > memory.buffer.byteLength) throw new Error('UXB_WASM_STRING_DESCRIPTOR_BOUNDS');
  const descriptor = new DataView(memory.buffer, h, 16);
  const ptr = descriptor.getUint32(0, true);
  const length = descriptor.getUint32(4, true);
  if (ptr + length > memory.buffer.byteLength) throw new Error('UXB_WASM_STRING_DATA_BOUNDS');
  return new TextDecoder('utf-8', { fatal: true }).decode(new Uint8Array(memory.buffer, ptr, length));
};
const internText = value => {
  const bytes = new TextEncoder().encode(String(value));
  if (bytes.length === 0) return 0;
  const handle = globalThis.uxbWasmInstance.exports.__uxb_str_alloc(bytes.length);
  const memory = wasmMemory(); // allocation can grow memory and detach the old view
  const ptr = new DataView(memory.buffer, handle, 16).getUint32(0, true);
  new Uint8Array(memory.buffer, ptr, bytes.length).set(bytes);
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
const wasmExtBinaryRound = (m,e) => { if(m===0n)return {m:0n,e:0}; const neg=m<0n; let q=neg?-m:m,b=q.toString(2).length;
  if(b>256){const sh=b-256,mask=(1n<<BigInt(sh))-1n,r=q&mask,h=1n<<BigInt(sh-1);q>>=BigInt(sh);if(r>h||(r===h&&(q&1n)!==0n))q++;e+=sh;if(q>=(1n<<256n)){q>>=1n;e++;}}
  else if(b<256){const sh=256-b;q<<=BigInt(sh);e-=sh;} return {m:neg?-q:q,e}; };
const wasmExtBinaryFromText = handle => { let s=text(handle).trim(),neg=1n;if(s[0]==='+')s=s.slice(1);else if(s[0]==='-'){neg=-1n;s=s.slice(1);}
  let e10=0,ep=s.search(/[eE]/);if(ep>=0){e10=Number(s.slice(ep+1));s=s.slice(0,ep);}const dot=s.indexOf('.'),fd=dot<0?0:s.length-dot-1,d=(dot<0?s:s.slice(0,dot)+s.slice(dot+1)).replace(/^0+(?=\d)/,'')||'0';
  let n=BigInt(d),den=10n**BigInt(Math.max(0,fd-e10));if(fd-e10<0)n*=10n**BigInt(-(fd-e10));if(n===0n)return {m:0n,e:0};let e=n.toString(2).length-den.toString(2).length;const below=e>=0?n<(den<<BigInt(e)):(n<<BigInt(-e))<den;if(below)e--;const sh=255-e;let sn=n,sd=den;if(sh>=0)sn<<=BigInt(sh);else sd<<=BigInt(-sh);let m=sn/sd,r=sn%sd,h=sd/2n;if(r>h||(r===h&&(m&1n)!==0n))m++;if(m>=(1n<<256n)){m>>=1n;e++;}return wasmExtBinaryRound(neg*m,e-255); };
const wasmExtBinaryText = v => { let m=v.m,e=v.e;if(m===0n)return '0';const neg=m<0n;if(neg)m=-m;let n=m,den=1n;if(e>=0)n<<=BigInt(e);else den<<=BigInt(-e);const scale=79,sc=n*(10n**BigInt(scale));let q=sc/den,r=sc%den;if(r*2n>=den)q++;let z=q.toString();if(z.length<=scale)z='0'.repeat(scale+1-z.length)+z;let out=z.slice(0,-scale)+'.'+z.slice(-scale);out=out.replace(/(\.[0-9]*?)0+$/,'$1').replace(/\.$/,'');return (neg?'-':'')+out; };
const wasmExtBinaryOp = (op,a,b,want) => { const x=wasmExtBinaryFromText(a),y=wasmExtBinaryFromText(b);if(op===0||op===14)return internText(wasmExtBinaryText(x));if(op===13)return internText(wasmExtBinaryText({m:-x.m,e:x.e}));const cmp=(u,v)=>{const e=Math.min(u.e,v.e),a=u.m<<BigInt(u.e-e),b=v.m<<BigInt(v.e-e);return a<b?-1:a>b?1:0;};if(op>=7&&op<=12){const c=cmp(x,y),ok=op===7?c===0:op===8?c!==0:op===9?c<0:op===10?c<=0:op===11?c>0:c>=0;return ok?-1:0;}let m,e;if(op===1||op===2){e=Math.min(x.e,y.e);m=(x.m<<BigInt(x.e-e))+(op===1?y.m<<BigInt(y.e-e):-(y.m<<BigInt(y.e-e)));}else if(op===3){m=x.m*y.m;e=x.e+y.e;}else if(op===4||op===5){if(y.m===0n)throw new Error('BIGF operation failed: /');const sh=264;m=((x.m<0n)!==(y.m<0n)?-1n:1n)*((x.m<0n?-x.m:x.m)<<BigInt(sh))/(y.m<0n?-y.m:y.m);e=x.e-y.e-sh;}else throw new Error('external-number operation unsupported: '+op);const z=wasmExtBinaryRound(m,e);return internText(wasmExtBinaryText(z)); };
const wasmExtBinaryBallParse = handle => { const s=text(handle).trim(), p=s.split(/\s*\+\/\-\s*/); return { mid: wasmExtBinaryFromText(internText(p[0]||'0')), rad: wasmExtBinaryFromText(internText(p[1]||'0')) }; };
const wasmExtBinaryBallCalc = (op,x,y) => wasmExtBinaryFromText(wasmExtBinaryOp(op,internText(wasmExtBinaryText(x)),internText(wasmExtBinaryText(y)),0));
const wasmExtBinaryBallText = v => wasmExtBinaryText(v.mid)+' +/- '+wasmExtBinaryText(v.rad);
const wasmExtBinaryBallOp = (op,a,b) => {
  const x=wasmExtBinaryBallParse(a), y=wasmExtBinaryBallParse(b);
  if(op===0||op===14) return internText(wasmExtBinaryBallText(x));
  if(op>=7&&op<=12) return wasmExtBinaryOp(op,internText(wasmExtBinaryText(x.mid)),internText(wasmExtBinaryText(y.mid)),0);
  let mid,rad;
  if(op===1||op===2) { mid=wasmExtBinaryBallCalc(op,x.mid,y.mid); rad=wasmExtBinaryBallCalc(1,x.rad,y.rad); }
  else if(op===3) { mid=wasmExtBinaryBallCalc(3,x.mid,y.mid); const ax={...x.mid,m:x.mid.m<0n?-x.mid.m:x.mid.m}, ay={...y.mid,m:y.mid.m<0n?-y.mid.m:y.mid.m}; rad=wasmExtBinaryBallCalc(1,wasmExtBinaryBallCalc(3,ax,y.rad),wasmExtBinaryBallCalc(3,ay,x.rad)); rad=wasmExtBinaryBallCalc(1,rad,wasmExtBinaryBallCalc(3,x.rad,y.rad)); }
  else if(op===4||op===5) { if(y.mid.m===0n) throw new Error('BALL operation failed: /'); mid=wasmExtBinaryBallCalc(op,x.mid,y.mid); rad=wasmExtBinaryBallCalc(1,x.rad,y.rad); }
  else if(op===13) { mid=wasmExtBinaryBallCalc(13,x.mid,x.mid); rad=x.rad; }
  else throw new Error('external-number operation unsupported: '+op);
  return internText(wasmExtBinaryBallText({mid,rad}));
};
const wasmExtOp = (op,a,b,d) => { const x=wasmExtBigParse(a), y=wasmExtBigParse(b), s=Math.max(x.s,y.s);
  const ax=x.c*wasmExtPow10(s-x.s), ay=y.c*wasmExtPow10(s-y.s); let q, scale;
  if(op===0||op===14)return internText(wasmExtText(x)); if(op===13)return (d|0)===1?wasmBigNumber(-x.c):internText(wasmExtText({c:-x.c,s:x.s}));
  if(op===1||op===2){q=op===1?ax+ay:ax-ay;scale=s;} else if(op===3){q=x.c*y.c;scale=x.s+y.s;}
  else if(op===4||op===5){if(y.c===0n)throw new Error('BIGF operation failed: /');const sg=(x.c<0n)!==(y.c<0n)?-1n:1n,px=x.c<0n?-x.c:x.c,py=y.c<0n?-y.c:y.c,n=80;q=sg*(px*wasmExtPow10(n))/py;scale=x.s-y.s+n;}
  else if(op>=7&&op<=12){const cmp=ax<ay?-1:ax>ay?1:0,ok=op===7?cmp===0:op===8?cmp!==0:op===9?cmp<0:op===10?cmp<=0:op===11?cmp>0:cmp>=0;return ok?-1:0;}
  else throw new Error('external-number operation unsupported: '+op);
  const out={c:q,s:scale};while(out.s>0&&out.c%10n===0n){out.c/=10n;out.s--;} return (d|0)===1?wasmBigNumber(out.c/wasmExtPow10(out.s)):internText(wasmExtText(out));
};
const wasmBigCall4 = (id, a, b, c, d) => {
  if ((id | 0) !== 195) return undefined;
  const op = a | 0;
  if (op === 16) return internText(String(b | 0));
  const bx=text(b).trim(), by=text(c).trim();
  const mode=d|0, kind=mode>=10?Math.floor(mode/10):0, want=mode>=10?mode%10:mode;
  if(kind===3)return wasmExtBinaryOp(op,b,c,want);
  if(kind===5)return wasmExtBinaryBallOp(op,b,c);
  if (kind===5 || want === 2 || /[.eE]/.test(bx) || /[.eE]/.test(by)) {
    const result = wasmExtOp(op,b,c,0);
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
const i64Params = {"MAIN":[]};
const toI64 = (v) => typeof v==='bigint' ? BigInt.asIntN(64,v) : BigInt.asIntN(64,BigInt(Math.trunc(Number(v)||0)));
const wasmExport = (inst,name) => { const fn=inst&&inst.exports&&inst.exports[name]; const sig=i64Params[name]; if(typeof fn!=='function'||!sig) return fn; return (...a)=>{ const r=fn(...a.map((v,i)=>sig[i]?toI64(v):v)); return r; }; };
const arrayI64 = (op,h,i,v) => { const r=arrays.get(h|0); if(!r) throw new Error('UXB_WASM_ARRAY_MISSING:'+h); const k=(i|0)-(r.lower|0); if(k<0||k>=r.data.length) throw new Error('array index out of bounds'); if(op===1){ r.data[k]=v; return v; } return toI64(r.data[k]??0); };
const strRadixI64 = (v,b,u) => { let q=typeof v==='bigint'?v:BigInt(Math.trunc(Number(v)||0)); q=BigInt.asUintN(64,q); const t=q.toString(b|0); return internText((b|0)===16?t.toUpperCase():t); };
globalThis.uxbWasmImports = { ux: { host_call4: hostCall4, host_call16: hostCall16, host_number4: hostNumber4, host_number16: hostCall16, string_op: stringOp, print_string:(v)=>write(text(v)), print_i32: (v)=>write(v|0), print_f64:(v)=>write(Number(v)), print_f32:(v)=>write(formatWasmNumber(Math.fround(v),7)), print_i64:(v)=>write(String(v)), print_u64:(v)=>write(String(BigInt.asUintN(64,v))), str_i64:(v,u)=>internText(String(u?BigInt.asUintN(64,v):v)), str_radix_i64:strRadixI64, array_i64:arrayI64,byref_i32:(i)=>{ const q=globalThis.uxbByRefTail; const v=q?q[i]:0; return Number(typeof v==='bigint'?BigInt.asIntN(32,v):v??0)|0; }, byref_i64:(i)=>{ const q=globalThis.uxbByRefTail; const v=q?q[i]:0n; return typeof v==='bigint'?v:BigInt(Math.trunc(Number(v??0))); }, byref_f64:(i)=>{ const q=globalThis.uxbByRefTail; const v=q?q[i]:0; return Number(v??0); },task_put_i64:(v)=>{ wasmTaskPendingI64=v; }, task_take_i64:()=>{ const v=wasmTaskLast; return typeof v==='bigint'?BigInt.asIntN(64,v):BigInt.asIntN(64,BigInt(Math.trunc(Number(v)||0))); },parse_i64:(t,k,f)=>{ const r=uxbParseNum(text(t),k|0,f|0); return r[0]?0n:BigInt.asIntN(64,BigInt(r[1])); },timer:()=>{ const d=new Date(); return (d.getHours()*3600+d.getMinutes()*60+d.getSeconds())|0; }, rnd:()=>Math.floor(Math.random()*2147483647)|0 } };
{ const U=globalThis.uxbWasmImports.ux; const i64r=new Set(['array_i64','byref_i64','task_take_i64','parse_i64']); for(const k of Object.keys(U)){ const f=U[k]; if(typeof f!=='function') continue; U[k]=(...a)=>{ try { return f(...a); } catch(e){ if(!wasmRtTrapOn||(k==='string_op'&&(a[0]|0)===99)||(e&&(e.uxbProgramEnd||e.uxbTaskCancel||e.uxbFatal))) throw e; let m=(e&&e.message!==undefined)?String(e.message):String(e); if(m.indexOf('DEADLOCK')>=0) throw e; if(m.startsWith('uXBasic runtime error: ')) m=m.slice(23); wasmRtTrapMsg=m; wasmRtTrapPending=true; return i64r.has(k)?0n:0; } }; } }
})();
