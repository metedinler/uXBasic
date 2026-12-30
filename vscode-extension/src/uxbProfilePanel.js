"use strict";

const vscode = require("vscode");
const { loadProfiles, saveProfiles, defaultProfile } = require("./uxbProfiles");

function esc(value) {
  return String(value == null ? "" : value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

const FIELDS = [
  ["uxb", "uXBasic compiler"],
  ["buildCompiler", "Compiler build BAT"],
  ["buildLibraries", "Libraries build BAT"],
  ["buildQuickJs", "QuickJS runtime build BAT"],
  ["buildWasmRuntime", "WASM runtime build BAT"],
  ["gcc", "GCC"], ["gxx", "G++"], ["nasm", "NASM"], ["fbc", "FreeBASIC"],
  ["python", "Python"], ["node", "Node.js"],
  ["wat2wasm", "WABT wat2wasm"], ["wasmValidate", "WABT wasm-validate"], ["wasmInterp", "WABT wasm-interp"],
  ["uxjsrtDll", "QuickJS uxjsrt.dll"], ["uxwasmrtDll", "Wasmtime uxwasmrt.dll"],
  ["quickJsCore", "QuickJS common runtime"], ["quickJsProvider", "QuickJS provider"],
  ["quickJsFunction", "QuickJS entry function"], ["wasmExport", "WASM default export"],
  ["msys2Bin", "MSYS2 UCRT64 bin"], ["msvcVsDevCmd", "Microsoft VS DevCmd"], ["msvcCl", "Microsoft cl.exe"],
  ["outputDir", "Output directory"], ["cFlags", "C DLL flags"], ["cppFlags", "C++ DLL flags"], ["fbcFlags", "FreeBASIC DLL flags"],
  ["checkCommand", "Lexer / parser / semantic check command"],
  ["astCommand", "AST interpreter command"], ["mirCommand", "MIR interpreter command"],
  ["exportCommand", "Layer export command"],
  ["emitJsCommand", "Emit JavaScript command"], ["runQuickJsCommand", "Run JavaScript with QuickJS command"],
  ["emitWatCommand", "Emit WAT command"], ["emitWasmCommand", "Emit WASM command"],
  ["validateWasmCommand", "Validate WASM command"], ["runWasmCommand", "Run WASM export command"],
  ["emitBrowserCommand", "Build browser bundle command"],
  ["buildExeCommand", "x64 EXE build command"],
  ["buildCompilerCommand", "Compiler build command"], ["buildLibrariesCommand", "Libraries build command"],
  ["buildQuickJsCommand", "QuickJS runtime build command"], ["buildWasmRuntimeCommand", "WASM runtime build command"],
  ["syncLanguageSurfaceCommand", "Synchronize lexer/parser language surface"],
  ["cDllCommand", "C DLL command (GCC or MSVC)"], ["cppDllCommand", "C++ DLL command"],
  ["freeBasicDllCommand", "FreeBASIC DLL command"]
];

function html(data) {
  const names = Object.keys(data.profiles || {});
  const active = data.activeProfile && data.profiles[data.activeProfile] ? data.activeProfile : names[0];
  const profile = Object.assign(defaultProfile(), data.profiles[active] || {});
  const options = names.map((n) => `<option value="${esc(n)}"${n === active ? " selected" : ""}>${esc(n)}</option>`).join("");
  const fields = FIELDS.map(([key, label]) => {
    const longField = key.endsWith("Command");
    return longField
      ? `\n    <label class="command">${esc(label)}<textarea data-key="${esc(key)}">${esc(profile[key])}</textarea></label>`
      : `\n    <label>${esc(label)}<input data-key="${esc(key)}" value="${esc(profile[key])}" /></label>`;
  }).join("");
  const profilesLiteral = JSON.stringify(JSON.stringify(data.profiles || {}));
  return `<!doctype html>
<html><head><meta charset="utf-8"><style>
body{font-family:var(--vscode-font-family);padding:14px;color:var(--vscode-foreground);background:var(--vscode-editor-background)}
.toolbar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:12px}
select,input,textarea,button{font:inherit;color:var(--vscode-input-foreground);background:var(--vscode-input-background);border:1px solid var(--vscode-input-border);padding:6px;border-radius:4px}
button{cursor:pointer;background:var(--vscode-button-background);color:var(--vscode-button-foreground)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:10px}
label{display:flex;flex-direction:column;gap:4px;font-size:12px} textarea{min-height:72px;resize:vertical}.command{grid-column:1/-1}
.note{opacity:.75;margin:8px 0 14px}.wide{width:min(620px,100%)}
</style></head><body>
<h2>uXBasic Toolchain Profiles</h2>
<div class="note">Paths and commands may use the variables listed in <code>README.md</code>, including <code>\${uxbRoot}</code>, <code>\${extensionRoot}</code>, <code>\${file}</code>, target outputs and tool paths.</div>
<div class="toolbar">
<select id="profile">${options}</select>
<input id="newName" class="wide" placeholder="New profile name" />
<button id="newBtn">Copy as new</button>
<button id="deleteBtn">Delete</button>
<button id="saveBtn">Save and activate</button>
</div>
<div class="grid">${fields}</div>
<script>
const vscode=acquireVsCodeApi();
let profiles=JSON.parse(${profilesLiteral});
const select=document.getElementById('profile');
function collect(){const p={};document.querySelectorAll('[data-key]').forEach(e=>p[e.dataset.key]=e.value);return p;}
function fill(name){const p=profiles[name]||{};document.querySelectorAll('[data-key]').forEach(e=>e.value=p[e.dataset.key]||'');}
select.addEventListener('change',()=>fill(select.value));
document.getElementById('newBtn').addEventListener('click',()=>{const name=document.getElementById('newName').value.trim();if(!name)return;profiles[select.value]=collect();profiles[name]=Object.assign({},profiles[select.value]);const o=document.createElement('option');o.value=name;o.textContent=name;select.appendChild(o);select.value=name;fill(name);});
document.getElementById('deleteBtn').addEventListener('click',()=>{if(select.options.length<=1)return;delete profiles[select.value];select.remove(select.selectedIndex);fill(select.value);});
document.getElementById('saveBtn').addEventListener('click',()=>{profiles[select.value]=collect();vscode.postMessage({type:'save',activeProfile:select.value,profiles});});
</script></body></html>`;
}

function openProfilePanel(context, uxbRoot, onSaved) {
  const panel = vscode.window.createWebviewPanel(
    "uxbasicProfiles",
    "uXBasic Toolchain Profiles",
    vscode.ViewColumn.One,
    { enableScripts: true, retainContextWhenHidden: true }
  );
  panel.webview.html = html(loadProfiles(uxbRoot));
  panel.webview.onDidReceiveMessage((message) => {
    if (!message || message.type !== "save") return;
    const data = {
      schemaVersion: 1,
      activeProfile: String(message.activeProfile || ""),
      profiles: message.profiles || {}
    };
    const file = saveProfiles(uxbRoot, data);
    vscode.window.showInformationMessage(`uXBasic profile saved: ${file}`);
    panel.webview.html = html(data);
    if (onSaved) onSaved(data);
  }, undefined, context.subscriptions);
}

module.exports = { openProfilePanel };
