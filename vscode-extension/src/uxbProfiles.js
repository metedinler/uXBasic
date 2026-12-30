"use strict";

const fs = require("fs");
const path = require("path");
const { ensureDir } = require("./uxbWorkspace");

const PROFILE_FILE = path.join(".vscode", "uxbasic.profiles.json");

function defaultProfile() {
  return {
    uxb: "${uxbRoot}/bin/uxb.exe",
    buildCompiler: "${uxbRoot}/build_64.bat",
    buildLibraries: "${uxbRoot}/build_libraries.bat",
    buildQuickJs: "${uxbRoot}/runtime_ext/uxjsruntime/build_uxjsrt.bat",
    buildWasmRuntime: "${uxbRoot}/runtime_ext/uxwasmrt/build_uxwasmrt.bat",
    gcc: "C:/msys64/ucrt64/bin/gcc.exe",
    gxx: "C:/msys64/ucrt64/bin/g++.exe",
    nasm: "C:/msys64/ucrt64/bin/nasm.exe",
    fbc: "${uxbRoot}/tools/FreeBASIC-1.10.1-win64/fbc64.exe",
    python: "python.exe",
    node: "node.exe",
    wat2wasm: "${uxbRoot}/tools/wabt/bin/wat2wasm.exe",
    wasmValidate: "${uxbRoot}/tools/wabt/bin/wasm-validate.exe",
    wasmInterp: "${uxbRoot}/tools/wabt/bin/wasm-interp.exe",
    uxjsrtDll: "${uxbRoot}/bin/uxjsrt.dll",
    uxwasmrtDll: "${uxbRoot}/bin/uxwasmrt.dll",
    quickJsCore: "${uxbRoot}/runtime/js/common/ux_runtime_core.js",
    quickJsProvider: "${uxbRoot}/runtime/js/quickjs/ux_runtime_quickjs.js",
    quickJsFunction: "uxbMain",
    wasmExport: "MAIN",
    msys2Bin: "C:/msys64/ucrt64/bin",
    msvcVsDevCmd: "",
    msvcCl: "cl.exe",
    outputDir: "${uxbRoot}/build/vscode",
    cFlags: "-std=c11 -O2 -Wall -Wextra -shared -static-libgcc",
    cppFlags: "-std=gnu++17 -O2 -Wall -Wextra -shared -static-libgcc -static-libstdc++",
    fbcFlags: "-dll -O 2 -w all",
    checkCommand: "\"${uxb}\" sem \"${file}\" --lexer-diagnostics-json-out \"${lexerDiagnostics}\" --parser-diagnostics-json-out \"${parserDiagnostics}\" --semantic-diagnostics-json-out \"${semanticDiagnostics}\" --all-diagnostics-json-out \"${allDiagnostics}\" --vscode-diagnostics-json-out \"${vscodeDiagnostics}\" --out-root \"${diagnosticsRoot}\" --run-id vscode_check",
    astCommand: "\"${uxb}\" int \"${file}\" --execmem --interpreter-backend AST --console-mode direct --stdout-out \"${astStdout}\" --stderr-out \"${astStderr}\" --run-report-json-out \"${astReport}\"",
    mirCommand: "\"${uxb}\" int \"${file}\" --execmem --interpreter-backend MIR --console-mode direct --stdout-out \"${mirStdout}\" --stderr-out \"${mirStderr}\" --run-report-json-out \"${mirReport}\"",
    exportCommand: "\"${uxb}\" \"${file}\" --tokens-json-out \"${tokens}\" --ast-json-out \"${astJson}\" --semantic-json-out \"${semanticJson}\" --hir-json-out \"${hirJson}\" --mir-full-json-out \"${mirJson}\" --mir-verify-json-out \"${mirVerifyJson}\" --artifact-report-json-out \"${artifactJson}\"",
    emitJsCommand: "\"${uxb}\" jsw \"${file}\" --emit-js --js-out \"${js}\" --js-runtime-out \"${jsRuntime}\" --backend-report-json-out \"${jsReport}\" --out-root \"${targetRoot}\" --run-id vscode_js",
    runQuickJsCommand: "\"${python}\" \"${extensionRoot}/tools/run_quickjs.py\" --dll \"${uxjsrtDll}\" --core \"${quickJsCore}\" --provider \"${quickJsProvider}\" --js \"${js}\" --function \"${quickJsFunction}\" --args-json \"${quickJsArgsJson}\"",
    emitWatCommand: "\"${uxb}\" wat \"${file}\" --emit-wat --wat-out \"${wat}\" --backend-report-json-out \"${wasmReport}\" --out-root \"${targetRoot}\" --run-id vscode_wat",
    emitWasmCommand: "\"${uxb}\" \"${file}\" --emit-wat --emit-wasm --wat-out \"${wat}\" --wasm-out \"${wasm}\" --wat2wasm \"${wat2wasm}\" --manifest-out \"${wasmManifest}\" --backend-report-json-out \"${wasmReport}\" --out-root \"${targetRoot}\" --run-id vscode_wasm",
    validateWasmCommand: "\"${wasmValidate}\" \"${wasm}\"",
    runWasmCommand: "\"${python}\" \"${extensionRoot}/tools/run_wasm.py\" --dll \"${uxwasmrtDll}\" --wasm \"${wasm}\" --export \"${wasmExport}\" ${wasmArgs}",
    emitBrowserCommand: "\"${uxb}\" jsw \"${file}\" --emit-browser --emit-js --emit-wat --emit-wasm --html-out \"${browserHtml}\" --js-out \"${browserJs}\" --js-runtime-out \"${browserRuntime}\" --wat-out \"${browserWat}\" --wasm-out \"${browserWasm}\" --wat2wasm \"${wat2wasm}\" --manifest-out \"${browserManifest}\" --backend-report-json-out \"${browserReport}\" --out-root \"${browserRoot}\" --run-id vscode_browser",
    buildExeCommand: "\"${uxb}\" bld \"${file}\" --build-x64 --build-x64-out \"${exe}\"",
    buildCompilerCommand: "call \"${buildCompiler}\"",
    buildLibrariesCommand: "call \"${buildLibraries}\" -Set core -FetchDeps",
    buildQuickJsCommand: "call \"${buildQuickJs}\"",
    buildWasmRuntimeCommand: "call \"${buildWasmRuntime}\"",
    syncLanguageSurfaceCommand: "\"${python}\" \"${extensionRoot}/tools/sync_language_surface.py\" --root \"${uxbRoot}\" --extension-root \"${extensionRoot}\"",
    cDllCommand: "\"${gcc}\" ${cFlags} -Wl,--out-implib,\"${dllImport}\" -o \"${dll}\" \"${file}\"",
    cppDllCommand: "\"${gxx}\" ${cppFlags} -Wl,--out-implib,\"${dllImport}\" -o \"${dll}\" \"${file}\"",
    freeBasicDllCommand: "\"${fbc}\" ${fbcFlags} -x \"${dll}\" \"${file}\""
  };
}

function defaultData() {
  return {
    schemaVersion: 2,
    activeProfile: "Local UCRT64",
    profiles: { "Local UCRT64": defaultProfile() }
  };
}

function profilePath(uxbRoot) { return path.join(uxbRoot, PROFILE_FILE); }

function mergeData(data) {
  const base = defaultData();
  if (!data || typeof data !== "object" || !data.profiles) return base;
  const profiles = {};
  for (const [name, profile] of Object.entries(data.profiles)) profiles[name] = Object.assign(defaultProfile(), profile || {});
  if (!Object.keys(profiles).length) profiles[base.activeProfile] = defaultProfile();
  return {
    schemaVersion: 2,
    activeProfile: profiles[data.activeProfile] ? data.activeProfile : Object.keys(profiles)[0],
    profiles
  };
}

function loadProfiles(uxbRoot) {
  const file = profilePath(uxbRoot);
  if (!fs.existsSync(file)) return defaultData();
  try { return mergeData(JSON.parse(fs.readFileSync(file, "utf8"))); }
  catch (_e) { return defaultData(); }
}

function saveProfiles(uxbRoot, data) {
  const file = profilePath(uxbRoot);
  ensureDir(path.dirname(file));
  fs.writeFileSync(file, JSON.stringify(mergeData(data), null, 2) + "\n", "utf8");
  return file;
}

function ensureProfiles(uxbRoot) {
  const file = profilePath(uxbRoot);
  if (!fs.existsSync(file)) saveProfiles(uxbRoot, defaultData());
  return loadProfiles(uxbRoot);
}

function replaceVars(value, vars) {
  return String(value == null ? "" : value).replace(/\$\{([^}]+)\}/g, (_m, key) =>
    Object.prototype.hasOwnProperty.call(vars, key) ? String(vars[key]) : _m
  );
}

function splitArgs(text) {
  const result = [];
  const re = /"([^"\\]*(?:\\.[^"\\]*)*)"|'([^'\\]*(?:\\.[^'\\]*)*)'|([^\s]+)/g;
  let m;
  while ((m = re.exec(String(text || ""))) !== null) result.push((m[1] ?? m[2] ?? m[3]).replace(/\\(["'])/g, "$1"));
  return result;
}

function getActiveProfile(uxbRoot, sourceFile) {
  const data = ensureProfiles(uxbRoot);
  const name = data.activeProfile && data.profiles[data.activeProfile] ? data.activeProfile : Object.keys(data.profiles)[0];
  const raw = Object.assign(defaultProfile(), data.profiles[name] || {});
  const outputDirRaw = replaceVars(raw.outputDir, { uxbRoot });
  const vars = {
    uxbRoot,
    workspaceFolder: uxbRoot,
    file: sourceFile || "",
    fileDirname: sourceFile ? path.dirname(sourceFile) : uxbRoot,
    fileBasename: sourceFile ? path.basename(sourceFile) : "",
    fileBasenameNoExtension: sourceFile ? path.basename(sourceFile, path.extname(sourceFile)) : "",
    outputDir: outputDirRaw
  };
  const resolved = {};
  for (const [key, value] of Object.entries(raw)) resolved[key] = typeof value === "string" ? replaceVars(value, vars) : value;
  return { data, name, raw, resolved, vars };
}

function buildEnvironment(profile) {
  const env = Object.assign({}, process.env);
  const bins = [];
  if (profile.msys2Bin) bins.push(profile.msys2Bin);
  for (const key of ["gcc", "gxx", "nasm", "fbc", "uxb", "python", "node", "wat2wasm", "wasmValidate", "wasmInterp", "uxjsrtDll", "uxwasmrtDll"]) {
    if (profile[key] && /[\\/]/.test(profile[key])) bins.push(path.dirname(profile[key]));
  }
  const unique = [...new Set(bins.filter(Boolean))];
  if (unique.length) env.PATH = unique.join(path.delimiter) + path.delimiter + (env.PATH || "");
  return env;
}

module.exports = {
  PROFILE_FILE, defaultProfile, defaultData, profilePath, loadProfiles, saveProfiles,
  ensureProfiles, replaceVars, splitArgs, getActiveProfile, buildEnvironment
};
