const fs = require('fs');
const path = require('path');
require(path.join(__dirname, 'ux_wasm_runtime.js'));
const bytes = fs.readFileSync(path.join(__dirname, "p.wasm"));
WebAssembly.instantiate(bytes, globalThis.uxbWasmImports).then(({instance}) => {
  globalThis.uxbWasmInstance = instance;
  const entry = instance.exports["MAIN"];
  if (typeof entry !== 'function') throw new Error('WASM entry export missing: MAIN');
  let failure;
  try { entry(); } catch(error) { if(!error || !error.uxbProgramEnd) failure=error; }
  finally { try { if(globalThis.uxbWasmCloseFiles) globalThis.uxbWasmCloseFiles(); } catch(error) { failure ??= error; } }
  if(!failure && globalThis.uxbWasmTasksFinish) { try { globalThis.uxbWasmTasksFinish(); } catch(error) { failure=error; } }
  if(failure) throw failure;
}).catch((error) => { if (error && error.uxbProgramEnd) return; const m=(error && error.message !== undefined) ? String(error.message) : String(error); console.error(m.startsWith('uXBasic runtime error: ') ? m : 'uXBasic runtime error: ' + m); process.exitCode = 1; });
