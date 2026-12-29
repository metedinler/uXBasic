// S-310 sinamasi (Claude 2026-12-29). Kullanim:
//   uxb wat tests/wasm_yonlendirme/s310_yonlendirme.uxb --emit-wasm --wasm-out <kl>/p.wasm --wat-out <kl>/p.wat --wat2wasm=<wat2wasm>
//   copy tests/wasm_yonlendirme/s310_yon.js <kl>/ ; node <kl>/s310_yon.js
// Beklenen tek satir: YONLENDIRILDI:["a","5","\r\n","2.5","\r\n"]  (satir sonu Windows'ta CRLF, S-776)
// Standart ciktiya baska bir sey yazilirsa yonlendirme yok sayilmis demektir.
globalThis.__got = [];
globalThis.ux = { print: (t) => globalThis.__got.push(t) };
process.on('exit', () => { process.stdout.write('YONLENDIRILDI:' + JSON.stringify(globalThis.__got) + '\n'); });
require('./run_wasm.js');
