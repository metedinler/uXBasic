"use strict";

const fs = require("fs");
const path = require("path");
const vscode = require("vscode");
const { resolveUxbRoot, activeSource, ensureDir, safeBase, isFile } = require("./uxbWorkspace");
const { getActiveProfile, buildEnvironment, splitArgs, replaceVars } = require("./uxbProfiles");
const { runCaptured, shellInvocation, sendToTerminal, sendToPowerShellTerminal } = require("./uxbProcess");
const { openProfilePanel } = require("./uxbProfilePanel");

function stamp() { return new Date().toISOString().replace(/[-:.TZ]/g, ""); }
function htmlEscape(value) { return String(value == null ? "" : value).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function readText(file) { try { return fs.readFileSync(file, "utf8"); } catch (_e) { return ""; } }
function readJson(file) { try { return JSON.parse(fs.readFileSync(file, "utf8")); } catch (_e) { return null; } }
function writeText(file, text) { ensureDir(path.dirname(file)); fs.writeFileSync(file, String(text || ""), "utf8"); }
function writeJson(file, data) { ensureDir(path.dirname(file)); fs.writeFileSync(file, JSON.stringify(data, null, 2) + "\n", "utf8"); }

function sessionPaths(profile, source) {
  const base = safeBase(source);
  const dir = ensureDir(path.join(profile.outputDir, base));
  const diagnosticsRoot = ensureDir(path.join(dir, "diagnostics"));
  const targetRoot = ensureDir(path.join(dir, "targets"));
  const browserRoot = ensureDir(path.join(targetRoot, "browser"));
  return {
    dir, diagnosticsRoot, targetRoot, browserRoot,
    astStdout: path.join(dir, "ast.stdout.txt"), astStderr: path.join(dir, "ast.stderr.txt"), astReport: path.join(dir, "ast.run.json"),
    astTerminalOutput: path.join(dir, "ast.terminal.txt"), astResult: path.join(dir, "ast.result.json"),
    mirStdout: path.join(dir, "mir.stdout.txt"), mirStderr: path.join(dir, "mir.stderr.txt"), mirReport: path.join(dir, "mir.run.json"),
    tokens: path.join(dir, "tokens.json"), ast: path.join(dir, "ast.json"), semantic: path.join(dir, "semantic.json"),
    hir: path.join(dir, "hir.json"), mir: path.join(dir, "mir.full.json"), mirVerify: path.join(dir, "mir.verify.json"), artifact: path.join(dir, "artifact.json"),
    lexerDiagnostics: path.join(diagnosticsRoot, "lexer.json"), parserDiagnostics: path.join(diagnosticsRoot, "parser.json"),
    semanticDiagnostics: path.join(diagnosticsRoot, "semantic.json"), allDiagnostics: path.join(diagnosticsRoot, "all.json"),
    vscodeDiagnostics: path.join(diagnosticsRoot, "vscode.json"), checkStdout: path.join(diagnosticsRoot, "check.stdout.txt"), checkStderr: path.join(diagnosticsRoot, "check.stderr.txt"),
    exportStdout: path.join(dir, "export.stdout.txt"), exportStderr: path.join(dir, "export.stderr.txt"),
    buildStdout: path.join(dir, "build.stdout.txt"), buildStderr: path.join(dir, "build.stderr.txt"),
    dllStdout: path.join(dir, "dll.stdout.txt"), dllStderr: path.join(dir, "dll.stderr.txt"),
    js: path.join(targetRoot, `${base}.js`), jsRuntime: path.join(targetRoot, "uxb_runtime.js"), jsReport: path.join(targetRoot, "js.backend.json"),
    jsStdout: path.join(targetRoot, "js.emit.stdout.txt"), jsStderr: path.join(targetRoot, "js.emit.stderr.txt"),
    quickJsStdout: path.join(targetRoot, "quickjs.stdout.txt"), quickJsStderr: path.join(targetRoot, "quickjs.stderr.txt"),
    wat: path.join(targetRoot, `${base}.wat`), wasm: path.join(targetRoot, `${base}.wasm`), wasmManifest: path.join(targetRoot, "wasm.manifest.json"),
    wasmReport: path.join(targetRoot, "wasm.backend.json"), wasmStdout: path.join(targetRoot, "wasm.emit.stdout.txt"), wasmStderr: path.join(targetRoot, "wasm.emit.stderr.txt"),
    wasmValidateStdout: path.join(targetRoot, "wasm.validate.stdout.txt"), wasmValidateStderr: path.join(targetRoot, "wasm.validate.stderr.txt"),
    wasmRunStdout: path.join(targetRoot, "wasm.run.stdout.txt"), wasmRunStderr: path.join(targetRoot, "wasm.run.stderr.txt"),
    browserHtml: path.join(browserRoot, "index.html"), browserJs: path.join(browserRoot, "program.js"), browserRuntime: path.join(browserRoot, "uxb_runtime.js"),
    browserWat: path.join(browserRoot, "program.wat"), browserWasm: path.join(browserRoot, "program.wasm"),
    browserManifest: path.join(browserRoot, "manifest.json"), browserReport: path.join(browserRoot, "backend_report.json"),
    browserStdout: path.join(browserRoot, "browser.emit.stdout.txt"), browserStderr: path.join(browserRoot, "browser.emit.stderr.txt"),
    session: path.join(dir, "session.json")
  };
}

class UxbWorkbench {
  constructor(context, treeProvider) {
    this.context = context;
    this.treeProvider = treeProvider;
    this.channels = new Map();
    this.currentProcess = null;
    this.status = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 90);
    this.status.text = "$(tools) uXBasic";
    this.status.tooltip = "Open uXBasic Workbench";
    this.status.command = "uxbasic.openWorkbench";
    this.status.show();
    context.subscriptions.push(this.status);
  }

  root() { return resolveUxbRoot(vscode); }
  channel(name) {
    if (!this.channels.has(name)) {
      const ch = vscode.window.createOutputChannel(`uXBasic ${name}`);
      this.channels.set(name, ch); this.context.subscriptions.push(ch);
    }
    return this.channels.get(name);
  }

  async source() {
    const current = activeSource(vscode);
    if (current) { await vscode.window.activeTextEditor.document.save(); return current; }
    const files = await vscode.workspace.findFiles("**/*.{uxb,uxbh,bas}", "**/{node_modules,.git,build,dist}/**", 300);
    if (!files.length) { vscode.window.showWarningMessage("No uXBasic source file found."); return null; }
    const pick = await vscode.window.showQuickPick(files.map((uri) => ({ label: path.basename(uri.fsPath), description: uri.fsPath, uri })), { title: "Select uXBasic source" });
    return pick ? pick.uri.fsPath : null;
  }

  profile(source) {
    const root = this.root();
    if (!root) throw new Error("uXBasic root not found. Open the uxb folder or configure uxbasic.workspaceRoot.");
    return { root, ...getActiveProfile(root, source) };
  }

  async runTool(label, command, args, cwd, env, channelName, windowsVerbatimArguments) {
    const ch = this.channel(channelName || label);
    ch.clear(); ch.appendLine(`[${new Date().toLocaleString()}] ${command} ${(args || []).join(" ")}`); ch.appendLine(`cwd=${cwd}`); ch.show(true);
    this.status.text = `$(sync~spin) uXBasic: ${label}`;
    const result = await runCaptured(command, args, { cwd, env, channel: ch, windowsVerbatimArguments, onStart: (proc) => { this.currentProcess = proc; } });
    this.currentProcess = null;
    this.status.text = result.code === 0 ? `$(check) uXBasic: ${label}` : `$(error) uXBasic: ${label}`;
    return result;
  }

  async runShellTool(label, commandText, cwd, env, channelName) {
    const invocation = shellInvocation(commandText, env);
    return this.runTool(label, invocation.command, invocation.args, cwd, env, channelName, invocation.windowsVerbatimArguments);
  }

  commandVars(ctx, source, paths, extra) {
    return Object.assign({}, ctx.vars || {}, ctx.resolved || {}, {
      extensionRoot: this.context.extensionPath,
      file: source || "",
      diagnosticsRoot: paths ? paths.diagnosticsRoot : "",
      lexerDiagnostics: paths ? paths.lexerDiagnostics : "", parserDiagnostics: paths ? paths.parserDiagnostics : "",
      semanticDiagnostics: paths ? paths.semanticDiagnostics : "", allDiagnostics: paths ? paths.allDiagnostics : "", vscodeDiagnostics: paths ? paths.vscodeDiagnostics : "",
      astStdout: paths ? paths.astStdout : "", astStderr: paths ? paths.astStderr : "", astReport: paths ? paths.astReport : "",
      mirStdout: paths ? paths.mirStdout : "", mirStderr: paths ? paths.mirStderr : "", mirReport: paths ? paths.mirReport : "",
      tokens: paths ? paths.tokens : "", astJson: paths ? paths.ast : "", semanticJson: paths ? paths.semantic : "", hirJson: paths ? paths.hir : "",
      mirJson: paths ? paths.mir : "", mirVerifyJson: paths ? paths.mirVerify : "", artifactJson: paths ? paths.artifact : "",
      targetRoot: paths ? paths.targetRoot : "", js: paths ? paths.js : "", jsRuntime: paths ? paths.jsRuntime : "", jsReport: paths ? paths.jsReport : "",
      wat: paths ? paths.wat : "", wasm: paths ? paths.wasm : "", wasmManifest: paths ? paths.wasmManifest : "", wasmReport: paths ? paths.wasmReport : "",
      browserRoot: paths ? paths.browserRoot : "", browserHtml: paths ? paths.browserHtml : "", browserJs: paths ? paths.browserJs : "",
      browserRuntime: paths ? paths.browserRuntime : "", browserWat: paths ? paths.browserWat : "", browserWasm: paths ? paths.browserWasm : "",
      browserManifest: paths ? paths.browserManifest : "", browserReport: paths ? paths.browserReport : "",
      quickJsArgsJson: "[]", wasmArgs: ""
    }, extra || {});
  }

  async runConfigured(label, templateKey, ctx, vars, cwd, channelName, fallbackCommand, fallbackArgs) {
    const template = String((ctx.raw && ctx.raw[templateKey]) || (ctx.resolved && ctx.resolved[templateKey]) || "").trim();
    if (template) {
      const commandText = replaceVars(template, vars);
      return this.runShellTool(label, commandText, cwd, buildEnvironment(ctx.resolved), channelName);
    }
    return this.runTool(label, fallbackCommand, fallbackArgs || [], cwd, buildEnvironment(ctx.resolved), channelName);
  }

  async openText(file, column) {
    if (!fs.existsSync(file)) return;
    const doc = await vscode.workspace.openTextDocument(file);
    await vscode.window.showTextDocument(doc, { viewColumn: column, preview: false, preserveFocus: false });
  }

  updateSession(paths, patch) {
    const current = readJson(paths.session) || { schemaVersion: 2 };
    Object.assign(current, patch, { updatedAt: new Date().toISOString() });
    writeJson(paths.session, current);
    if (this.treeProvider) this.treeProvider.refresh();
  }

  async runInterpreter(backend) {
    const source = await this.source(); if (!source) return;
    const ctx = this.profile(source), p = ctx.resolved, paths = sessionPaths(p, source);
    if (!isFile(p.uxb)) { vscode.window.showErrorMessage(`uXBasic compiler not found: ${p.uxb}`); return; }
    const upper = backend.toUpperCase();
    const stdoutFile = upper === "AST" ? paths.astStdout : paths.mirStdout;
    const stderrFile = upper === "AST" ? paths.astStderr : paths.mirStderr;
    const reportFile = upper === "AST" ? paths.astReport : paths.mirReport;
    const vars = this.commandVars(ctx, source, paths);
    const args = ["int", source, "--execmem", "--interpreter-backend", upper, "--console-mode", "direct", "--stdout-out", stdoutFile, "--stderr-out", stderrFile, "--run-report-json-out", reportFile];
    const result = await this.runConfigured(`${upper} Interpreter`, upper === "AST" ? "astCommand" : "mirCommand", ctx, vars, ctx.root, upper, p.uxb, args);
    if (!fs.existsSync(stdoutFile)) writeText(stdoutFile, result.stdout); if (!fs.existsSync(stderrFile)) writeText(stderrFile, result.stderr);
    this.updateSession(paths, { source, profile: ctx.name, [`${upper.toLowerCase()}ExitCode`]: result.code, [`${upper.toLowerCase()}RunAt`]: new Date().toISOString() });
    await this.openText(stdoutFile, upper === "AST" ? vscode.ViewColumn.Two : vscode.ViewColumn.Three);
    if (result.code !== 0) vscode.window.showErrorMessage(`${upper} interpreter failed (exit=${result.code}).`);
  }

  async runFileInTerminal(resource) {
    const source = resource && typeof resource.fsPath === "string" ? resource.fsPath : activeSource(vscode);
    if (!source || path.extname(source).toLowerCase() !== ".uxb") {
      vscode.window.showWarningMessage("Çalıştırmak için bir .uxb dosyası açın veya Dosya Gezgini'nden seçin.");
      return;
    }
    if (!isFile(source)) {
      vscode.window.showErrorMessage(`uXBasic kaynak dosyası bulunamadı: ${source}`);
      return;
    }

    const document = vscode.workspace.textDocuments.find((item) => item.uri.fsPath.toLowerCase() === source.toLowerCase());
    if (document && !document.isUntitled) await document.save();

    const root = this.root();
    if (!root) {
      vscode.window.showErrorMessage("uXBasic kök klasörü bulunamadı. uxb klasörünü açın veya uxbasic.workspaceRoot ayarını yapın.");
      return;
    }
    const ctx = { root, ...getActiveProfile(root, source) }, p = ctx.resolved;
    if (/[\\/]/.test(p.uxb) && !isFile(p.uxb)) {
      vscode.window.showErrorMessage(`uXBasic derleyicisi bulunamadı: ${p.uxb}`);
      return;
    }

    const paths = sessionPaths(p, source);
    const script = path.join(this.context.extensionPath, "tools", "run_uxb_terminal.ps1");
    if (!isFile(script)) {
      vscode.window.showErrorMessage(`uXBasic çalıştırma betiği bulunamadı: ${script}`);
      return;
    }
    this.updateSession(paths, {
      source,
      profile: ctx.name,
      compiler: p.uxb,
      astTerminalStatus: "started",
      astTerminalStartedAt: new Date().toISOString(),
      astTerminalOutput: paths.astTerminalOutput,
      astRunReport: paths.astReport,
      astResultJson: paths.astResult
    });
    sendToPowerShellTerminal(vscode, `uXBasic AST ${path.basename(source)}`, root, "powershell.exe", [
      "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script,
      "-Compiler", p.uxb,
      "-Source", source,
      "-Backend", "AST",
      "-OutputFile", paths.astTerminalOutput,
      "-ReportFile", paths.astReport,
      "-ResultFile", paths.astResult
    ], buildEnvironment(p));
  }

  async runInterpreterForSource(source, backend) {
    const ctx = this.profile(source), p = ctx.resolved, paths = sessionPaths(p, source), upper = backend.toUpperCase();
    const stdoutFile = upper === "AST" ? paths.astStdout : paths.mirStdout, stderrFile = upper === "AST" ? paths.astStderr : paths.mirStderr, reportFile = upper === "AST" ? paths.astReport : paths.mirReport;
    const vars = this.commandVars(ctx, source, paths);
    const result = await this.runConfigured(`${upper} Interpreter`, upper === "AST" ? "astCommand" : "mirCommand", ctx, vars, ctx.root, upper, p.uxb,
      ["int", source, "--execmem", "--interpreter-backend", upper, "--console-mode", "direct", "--stdout-out", stdoutFile, "--stderr-out", stderrFile, "--run-report-json-out", reportFile]);
    if (!fs.existsSync(stdoutFile)) writeText(stdoutFile, result.stdout); if (!fs.existsSync(stderrFile)) writeText(stderrFile, result.stderr);
    this.updateSession(paths, { source, profile: ctx.name, [`${upper.toLowerCase()}ExitCode`]: result.code });
    return result;
  }

  async compareInterpreters() {
    const source = await this.source(); if (!source) return;
    await this.runInterpreterForSource(source, "AST"); await this.runInterpreterForSource(source, "MIR");
    const paths = sessionPaths(this.profile(source).resolved, source);
    const equal = readText(paths.astStdout).replace(/\r\n/g, "\n").trimEnd() === readText(paths.mirStdout).replace(/\r\n/g, "\n").trimEnd();
    this.updateSession(paths, { interpreterOutputsEqual: equal });
    if (equal) vscode.window.showInformationMessage("AST and MIR outputs are identical.");
    else { vscode.window.showWarningMessage("AST and MIR outputs differ. Opening diff."); await vscode.commands.executeCommand("vscode.diff", vscode.Uri.file(paths.astStdout), vscode.Uri.file(paths.mirStdout), `uXBasic AST ↔ MIR: ${path.basename(source)}`); }
  }

  async exportAllLayers() {
    const source = await this.source(); if (!source) return;
    const ctx = this.profile(source), p = ctx.resolved, paths = sessionPaths(p, source), vars = this.commandVars(ctx, source, paths);
    const args = [source, "--tokens-json-out", paths.tokens, "--ast-json-out", paths.ast, "--semantic-json-out", paths.semantic, "--hir-json-out", paths.hir,
      "--mir-full-json-out", paths.mir, "--mir-verify-json-out", paths.mirVerify, "--artifact-report-json-out", paths.artifact];
    const result = await this.runConfigured("Export Layers", "exportCommand", ctx, vars, ctx.root, "Layers", p.uxb, args);
    writeText(paths.exportStdout, result.stdout); writeText(paths.exportStderr, result.stderr);
    this.updateSession(paths, { source, profile: ctx.name, exportExitCode: result.code, exportAt: new Date().toISOString() });
    if (result.code === 0) { await this.openDashboardFor(source); vscode.window.showInformationMessage(`uXBasic layers exported: ${paths.dir}`); }
    else vscode.window.showErrorMessage(`Layer export failed (exit=${result.code}).`);
  }

  async emitJavaScript() {
    const source = await this.source(); if (!source) return false;
    const ctx = this.profile(source), p = ctx.resolved, paths = sessionPaths(p, source), vars = this.commandVars(ctx, source, paths);
    const result = await this.runConfigured("Emit JavaScript", "emitJsCommand", ctx, vars, ctx.root, "JavaScript", p.uxb,
      ["jsw", source, "--emit-js", "--js-out", paths.js, "--js-runtime-out", paths.jsRuntime, "--backend-report-json-out", paths.jsReport, "--out-root", paths.targetRoot, "--run-id", "vscode_js"]);
    writeText(paths.jsStdout, result.stdout); writeText(paths.jsStderr, result.stderr);
    this.updateSession(paths, { source, profile: ctx.name, jsExitCode: result.code, js: paths.js, jsEmitAt: new Date().toISOString() });
    if (result.code === 0 && fs.existsSync(paths.js)) { await this.openText(paths.js, vscode.ViewColumn.Beside); return true; }
    vscode.window.showErrorMessage(`JavaScript emit failed (exit=${result.code}).`); return false;
  }

  async buildQuickJsRuntime() { return this.runRootBuild("QuickJS Runtime", "buildQuickJs", "buildQuickJsCommand", "QuickJS Build"); }
  async buildWasmRuntime() { return this.runRootBuild("WASM Runtime", "buildWasmRuntime", "buildWasmRuntimeCommand", "WASM Runtime Build"); }

  async runRootBuild(label, pathKey, commandKey, channel) {
    const root = this.root(); if (!root) { vscode.window.showErrorMessage("uXBasic root not found."); return false; }
    const base = getActiveProfile(root, ""), ctx = { root, ...base }, p = ctx.resolved;
    if (!isFile(p[pathKey])) { vscode.window.showErrorMessage(`${label} build script not found: ${p[pathKey]}`); return false; }
    const env = buildEnvironment(p);
    const template = String((ctx.raw && ctx.raw[commandKey]) || (ctx.resolved && ctx.resolved[commandKey]) || "").trim();
    const result = template
      ? await this.runConfigured(`Build ${label}`, commandKey, ctx, this.commandVars(ctx, "", null), root, channel, "", [])
      : await this.runShellTool(`Build ${label}`, `call "${p[pathKey]}"`, root, env, channel);
    if (result.code === 0) { vscode.window.showInformationMessage(`${label} build completed.`); return true; }
    vscode.window.showErrorMessage(`${label} build failed (exit=${result.code}).`); return false;
  }

  async runQuickJs() {
    const source = await this.source(); if (!source) return;
    const ctx = this.profile(source), p = ctx.resolved, paths = sessionPaths(p, source);
    if (!fs.existsSync(paths.js) && !(await this.emitJavaScript())) return;
    if (!isFile(p.uxjsrtDll)) {
      const answer = await vscode.window.showWarningMessage(`uxjsrt.dll not found: ${p.uxjsrtDll}`, "Build QuickJS Runtime");
      if (answer !== "Build QuickJS Runtime" || !(await this.buildQuickJsRuntime())) return;
    }
    const argText = await vscode.window.showInputBox({ title: "QuickJS arguments", prompt: "JSON array passed to uxbMain", value: "[]", validateInput: (v) => { try { if (!Array.isArray(JSON.parse(v))) return "Enter a JSON array."; return null; } catch (e) { return e.message; } } });
    if (argText == null) return;
    const vars = this.commandVars(ctx, source, paths, { quickJsArgsJson: argText.replace(/"/g, '\\"') });
    const result = await this.runConfigured("Run QuickJS", "runQuickJsCommand", ctx, vars, ctx.root, "QuickJS", p.python,
      [path.join(this.context.extensionPath, "tools", "run_quickjs.py"), "--dll", p.uxjsrtDll, "--core", p.quickJsCore, "--provider", p.quickJsProvider, "--js", paths.js, "--function", p.quickJsFunction, "--args-json", argText]);
    writeText(paths.quickJsStdout, result.stdout); writeText(paths.quickJsStderr, result.stderr);
    this.updateSession(paths, { quickJsExitCode: result.code, quickJsAt: new Date().toISOString(), quickJsFunction: p.quickJsFunction });
    await this.openText(paths.quickJsStdout, vscode.ViewColumn.Beside);
    if (result.code !== 0) vscode.window.showErrorMessage(`QuickJS run failed (exit=${result.code}).`);
  }

  async emitWat() { return this.emitWasmTarget(false); }
  async emitWasm() { return this.emitWasmTarget(true); }
  async emitWasmTarget(binary) {
    const source = await this.source(); if (!source) return false;
    const ctx = this.profile(source), p = ctx.resolved, paths = sessionPaths(p, source), vars = this.commandVars(ctx, source, paths);
    const key = binary ? "emitWasmCommand" : "emitWatCommand";
    const args = binary
      ? [source, "--emit-wat", "--emit-wasm", "--wat-out", paths.wat, "--wasm-out", paths.wasm, "--wat2wasm", p.wat2wasm, "--manifest-out", paths.wasmManifest, "--backend-report-json-out", paths.wasmReport, "--out-root", paths.targetRoot, "--run-id", "vscode_wasm"]
      : ["wat", source, "--emit-wat", "--wat-out", paths.wat, "--backend-report-json-out", paths.wasmReport, "--out-root", paths.targetRoot, "--run-id", "vscode_wat"];
    const result = await this.runConfigured(binary ? "Emit WASM" : "Emit WAT", key, ctx, vars, ctx.root, "WebAssembly", p.uxb, args);
    writeText(paths.wasmStdout, result.stdout); writeText(paths.wasmStderr, result.stderr);
    this.updateSession(paths, { source, profile: ctx.name, wasmEmitExitCode: result.code, wat: paths.wat, wasm: binary ? paths.wasm : "", wasmEmitAt: new Date().toISOString() });
    const expected = binary ? paths.wasm : paths.wat;
    if (result.code === 0 && fs.existsSync(expected)) { await this.openText(paths.wat, vscode.ViewColumn.Beside); return true; }
    vscode.window.showErrorMessage(`${binary ? "WASM" : "WAT"} emit failed (exit=${result.code}).`); return false;
  }

  async validateWasm() {
    const source = await this.source(); if (!source) return;
    const ctx = this.profile(source), p = ctx.resolved, paths = sessionPaths(p, source);
    if (!fs.existsSync(paths.wasm) && !(await this.emitWasm())) return;
    const result = await this.runConfigured("Validate WASM", "validateWasmCommand", ctx, this.commandVars(ctx, source, paths), ctx.root, "WebAssembly", p.wasmValidate, [paths.wasm]);
    writeText(paths.wasmValidateStdout, result.stdout); writeText(paths.wasmValidateStderr, result.stderr);
    this.updateSession(paths, { wasmValidateExitCode: result.code, wasmValidatedAt: new Date().toISOString() });
    if (result.code === 0) vscode.window.showInformationMessage("WASM validation passed."); else vscode.window.showErrorMessage(`WASM validation failed (exit=${result.code}).`);
  }

  async runWasmExport() {
    const source = await this.source(); if (!source) return;
    const ctx = this.profile(source), p = ctx.resolved, paths = sessionPaths(p, source);
    if (!fs.existsSync(paths.wasm) && !(await this.emitWasm())) return;
    if (!isFile(p.uxwasmrtDll)) {
      const answer = await vscode.window.showWarningMessage(`uxwasmrt.dll not found: ${p.uxwasmrtDll}`, "Build WASM Runtime");
      if (answer !== "Build WASM Runtime" || !(await this.buildWasmRuntime())) return;
    }
    const exportName = await vscode.window.showInputBox({ title: "WASM export", value: p.wasmExport || "MAIN" }); if (exportName == null) return;
    const argText = await vscode.window.showInputBox({ title: "WASM i32 arguments", prompt: "Zero to four integer values separated by spaces", value: "", validateInput: (v) => { const a = v.trim() ? v.trim().split(/\s+/) : []; return a.length > 4 || a.some((x) => !/^-?\d+$/.test(x)) ? "Enter at most four i32 integers." : null; } });
    if (argText == null) return;
    const vars = this.commandVars(ctx, source, paths, { wasmExport: exportName, wasmArgs: argText });
    const result = await this.runConfigured("Run WASM Export", "runWasmCommand", ctx, vars, ctx.root, "WASM Runtime", p.python,
      [path.join(this.context.extensionPath, "tools", "run_wasm.py"), "--dll", p.uxwasmrtDll, "--wasm", paths.wasm, "--export", exportName, ...(argText.trim() ? argText.trim().split(/\s+/) : [])]);
    writeText(paths.wasmRunStdout, result.stdout); writeText(paths.wasmRunStderr, result.stderr);
    this.updateSession(paths, { wasmRunExitCode: result.code, wasmRunAt: new Date().toISOString(), wasmExport: exportName, wasmArgs: argText });
    await this.openText(paths.wasmRunStdout, vscode.ViewColumn.Beside);
    if (result.code !== 0) vscode.window.showErrorMessage(`WASM runtime failed (exit=${result.code}).`);
  }

  async buildBrowserBundle() {
    const source = await this.source(); if (!source) return false;
    const ctx = this.profile(source), p = ctx.resolved, paths = sessionPaths(p, source), vars = this.commandVars(ctx, source, paths);
    const args = ["jsw", source, "--emit-browser", "--emit-js", "--emit-wat", "--emit-wasm", "--html-out", paths.browserHtml,
      "--js-out", paths.browserJs, "--js-runtime-out", paths.browserRuntime, "--wat-out", paths.browserWat, "--wasm-out", paths.browserWasm,
      `--wat2wasm=${p.wat2wasm}`, "--manifest-out", paths.browserManifest, "--backend-report-json-out", paths.browserReport, "--out-root", paths.browserRoot, "--run-id", "vscode_browser"];
    const result = await this.runConfigured("Build Browser Bundle", "emitBrowserCommand", ctx, vars, ctx.root, "Browser", p.uxb, args);
    writeText(paths.browserStdout, result.stdout); writeText(paths.browserStderr, result.stderr);
    this.updateSession(paths, { source, profile: ctx.name, browserExitCode: result.code, browserHtml: paths.browserHtml, browserBuildAt: new Date().toISOString() });
    if (result.code === 0 && fs.existsSync(paths.browserHtml)) { vscode.window.showInformationMessage(`Browser bundle created: ${paths.browserHtml}`); return true; }
    vscode.window.showErrorMessage(`Browser bundle failed (exit=${result.code}).`); return false;
  }

  async openBrowserBundle() {
    const source = await this.source(); if (!source) return;
    const paths = sessionPaths(this.profile(source).resolved, source);
    if (!fs.existsSync(paths.browserHtml) && !(await this.buildBrowserBundle())) return;
    const answer = await vscode.window.showInformationMessage("Open browser bundle", "Open file", "Start local server");
    if (answer === "Open file") vscode.env.openExternal(vscode.Uri.file(paths.browserHtml));
    if (answer === "Start local server") {
      const ctx = this.profile(source), p = ctx.resolved;
      const port = await vscode.window.showInputBox({ title: "HTTP server port", value: "8765", validateInput: (v) => /^\d+$/.test(v) ? null : "Enter a port number." });
      if (!port) return;
      const terminal = sendToTerminal(vscode, `uXBasic Browser ${port}`, paths.browserRoot, p.python, ["-m", "http.server", port], buildEnvironment(p));
      setTimeout(() => vscode.env.openExternal(vscode.Uri.parse(`http://localhost:${port}/index.html`)), 700);
      return terminal;
    }
  }

  async syncLanguageSurface() {
    const root = this.root(); if (!root) { vscode.window.showErrorMessage("uXBasic root not found."); return; }
    const base = getActiveProfile(root, ""), ctx = { root, ...base }, vars = this.commandVars(ctx, "", null);
    const result = await this.runConfigured("Sync Language Surface", "syncLanguageSurfaceCommand", ctx, vars, root, "Language Surface", ctx.resolved.python,
      [path.join(this.context.extensionPath, "tools", "sync_language_surface.py"), "--root", root, "--extension-root", this.context.extensionPath]);
    if (result.code === 0) {
      const action = await vscode.window.showInformationMessage("Lexer/parser surface synchronized. Reload the window to activate the new grammar.", "Reload Window");
      if (action === "Reload Window") vscode.commands.executeCommand("workbench.action.reloadWindow");
    } else vscode.window.showErrorMessage(`Language surface sync failed (exit=${result.code}).`);
  }

  async buildExe() {
    const source = await this.source(); if (!source) return;
    const ctx = this.profile(source), p = ctx.resolved, paths = sessionPaths(p, source), exe = path.join(paths.dir, `${safeBase(source)}.exe`);
    const result = await this.runConfigured("Build EXE", "buildExeCommand", ctx, this.commandVars(ctx, source, paths, { exe }), ctx.root, "Build", p.uxb,
      ["bld", source, "--build-x64", "--build-x64-out", exe]);
    writeText(paths.buildStdout, result.stdout); writeText(paths.buildStderr, result.stderr);
    this.updateSession(paths, { source, profile: ctx.name, buildExitCode: result.code, exe, buildAt: new Date().toISOString() });
    if (result.code !== 0 || !fs.existsSync(exe)) { vscode.window.showErrorMessage(`EXE build failed (exit=${result.code}).`); return; }
    const action = await vscode.window.showInformationMessage(`EXE created: ${exe}`, "Run", "Show in Explorer");
    if (action === "Run") sendToTerminal(vscode, `uXBasic ${path.basename(exe)}`, paths.dir, exe, [], buildEnvironment(p));
    if (action === "Show in Explorer") vscode.commands.executeCommand("revealFileInOS", vscode.Uri.file(exe));
  }

  async buildCompiler() { return this.runRootBuild("uXBasic Compiler", "buildCompiler", "buildCompilerCommand", "Compiler Build"); }
  async buildLibraries() { return this.runRootBuild("Core Libraries", "buildLibraries", "buildLibrariesCommand", "Libraries Build"); }

  async buildCurrentDll() {
    const editor = vscode.window.activeTextEditor;
    if (!editor || editor.document.isUntitled) { vscode.window.showWarningMessage("Open a C, C++ or FreeBASIC source file first."); return; }
    await editor.document.save();
    const source = editor.document.uri.fsPath, ext = path.extname(source).toLowerCase(), root = this.root();
    if (!root) { vscode.window.showErrorMessage("uXBasic root not found."); return; }
    const ctx = { root, ...getActiveProfile(root, source) }, p = ctx.resolved, paths = sessionPaths(p, source);
    const dll = path.join(paths.dir, `${safeBase(source)}.dll`), dllImport = path.join(paths.dir, `lib${safeBase(source)}.dll.a`);
    let command = "", args = [], templateKey = "";
    if (ext === ".c") { command = p.gcc; templateKey = "cDllCommand"; args = [...splitArgs(p.cFlags), `-Wl,--out-implib,${dllImport}`, "-o", dll, source]; }
    else if ([".cc", ".cpp", ".cxx"].includes(ext)) { command = p.gxx; templateKey = "cppDllCommand"; args = [...splitArgs(p.cppFlags), `-Wl,--out-implib,${dllImport}`, "-o", dll, source]; }
    else if (ext === ".bas") { command = p.fbc; templateKey = "freeBasicDllCommand"; args = [...splitArgs(p.fbcFlags), "-x", dll, source]; }
    else { vscode.window.showWarningMessage("DLL build supports .c, .cpp/.cc/.cxx and .bas files."); return; }
    const result = await this.runConfigured("Build DLL", templateKey, ctx, this.commandVars(ctx, source, paths, { dll, dllImport }), path.dirname(source), "DLL", command, args);
    writeText(paths.dllStdout, result.stdout); writeText(paths.dllStderr, result.stderr);
    this.updateSession(paths, { source, profile: ctx.name, dllExitCode: result.code, dll, dllBuildAt: new Date().toISOString() });
    if (result.code === 0 && fs.existsSync(dll)) vscode.window.showInformationMessage(`DLL created: ${dll}`); else vscode.window.showErrorMessage(`DLL build failed (exit=${result.code}).`);
  }

  async toolchainDoctor() {
    const root = this.root(); if (!root) { vscode.window.showErrorMessage("uXBasic root not found."); return; }
    const ctx = getActiveProfile(root, activeSource(vscode) || ""), p = ctx.resolved, rows = [];
    for (const [key, label, versionArgs] of [["uxb", "uXBasic", ["ver"]], ["gcc", "GCC", ["--version"]], ["gxx", "G++", ["--version"]], ["nasm", "NASM", ["-v"]], ["fbc", "FreeBASIC", ["-version"]], ["python", "Python", ["--version"]], ["node", "Node.js", ["--version"]], ["wat2wasm", "WABT wat2wasm", ["--version"]], ["wasmValidate", "WABT wasm-validate", ["--version"]]]) {
      const file = p[key], explicitPath = /[\/]/.test(file), pathExists = explicitPath ? isFile(file) : Boolean(file);
      let version = "", code = -1, exists = pathExists, usable = false;
      if (pathExists) {
        const result = await runCaptured(file, versionArgs, { cwd: root, env: buildEnvironment(p) });
        code = result.code; version = (result.stdout || result.stderr).split(/\r?\n/).slice(0, 2).join(" ").trim();
        if (!explicitPath) exists = result.code !== -1;
        usable = exists && result.code === 0;
      }
      rows.push({ tool: label, path: file, exists, usable, exitCode: code, version });
    }
    for (const [label, file] of [["Compiler build BAT", p.buildCompiler], ["Libraries build BAT", p.buildLibraries], ["QuickJS runtime build BAT", p.buildQuickJs], ["WASM runtime build BAT", p.buildWasmRuntime], ["uxjsrt.dll", p.uxjsrtDll], ["uxwasmrt.dll", p.uxwasmrtDll], ["QuickJS core", p.quickJsCore], ["QuickJS provider", p.quickJsProvider]]) {
      const exists = isFile(file); rows.push({ tool: label, path: file, exists, usable: exists, exitCode: null, version: "" });
    }
    if (p.msvcVsDevCmd) { const exists = isFile(p.msvcVsDevCmd); rows.push({ tool: "Microsoft VS DevCmd", path: p.msvcVsDevCmd, exists, usable: exists, exitCode: null, version: p.msvcCl || "cl.exe" }); }
    const out = ensureDir(path.join(p.outputDir, "doctor"));
    const ecosystemScript = path.join(root, "tools", "library_tools", "uxb_ecosystem_doctor.py");
    if (isFile(ecosystemScript)) {
      const ecosystemOut = path.join(out, "ecosystem");
      const result = await runCaptured(p.python || "python", [ecosystemScript, "--root", root, "--report-dir", ecosystemOut], { cwd: root, env: buildEnvironment(p) });
      rows.push({ tool: "uXBasic Ecosystem Doctor", path: ecosystemScript, exists: true, usable: result.code === 0, exitCode: result.code, version: (result.stdout || result.stderr).trim().split(/\r?\n/).slice(-2).join(" ") });
    }
    const report = path.join(out, `toolchain.${stamp()}.json`);
    writeJson(report, { schemaVersion: 3, profile: ctx.name, root, rows });
    const ch = this.channel("Toolchain"); ch.clear();
    for (const r of rows) ch.appendLine(`${r.usable ? "PASS" : "FAIL"} ${r.tool}: ${r.path}${r.version ? ` | ${r.version}` : ""}${r.exitCode != null ? ` | exit=${r.exitCode}` : ""}`);
    ch.appendLine(`REPORT=${report}`); ch.show(true);
    const failures = rows.filter((r) => !r.usable);
    if (failures.length) vscode.window.showWarningMessage(`Toolchain doctor: ${failures.length} missing or unusable tool(s).`); else vscode.window.showInformationMessage("Toolchain doctor: all configured tools are usable.");
  }

  openTerminal() {
    const root = this.root(); if (!root) { vscode.window.showErrorMessage("uXBasic root not found."); return; }
    const ctx = getActiveProfile(root, activeSource(vscode) || ""), terminal = vscode.window.createTerminal({ name: `uXBasic ${ctx.name}`, cwd: root, env: buildEnvironment(ctx.resolved) }); terminal.show(true);
  }
  manageProfiles() { const root = this.root(); if (!root) { vscode.window.showErrorMessage("uXBasic root not found."); return; } openProfilePanel(this.context, root, () => { if (this.treeProvider) this.treeProvider.refresh(); }); }
  stopRunning() { if (!this.currentProcess) { vscode.window.showInformationMessage("No captured uXBasic process is running."); return; } try { this.currentProcess.kill(); } catch (_e) {} this.currentProcess = null; this.status.text = "$(debug-stop) uXBasic: stopped"; }

  async cleanOutputs() {
    const root = this.root(); if (!root) return; const out = getActiveProfile(root, "").resolved.outputDir;
    const answer = await vscode.window.showWarningMessage(`Delete generated IDE outputs? ${out}`, { modal: true }, "Delete"); if (answer !== "Delete") return;
    fs.rmSync(out, { recursive: true, force: true }); if (this.treeProvider) this.treeProvider.refresh(); vscode.window.showInformationMessage("uXBasic IDE outputs deleted.");
  }

  async openDashboard() { const source = await this.source(); if (source) await this.openDashboardFor(source); }
  async openDashboardFor(source) {
    const ctx = this.profile(source), paths = sessionPaths(ctx.resolved, source);
    const json = (file) => JSON.stringify(readJson(file), null, 2);
    const tabs = [
      ["summary", "Summary", JSON.stringify(readJson(paths.session) || { source, profile: ctx.name }, null, 2)],
      ["astout", "AST Output", readText(paths.astStdout)], ["astterminal", "AST Terminal Output", readText(paths.astTerminalOutput)],
      ["astrun", "AST Run Report", json(paths.astReport)], ["astresult", "AST Result JSON", json(paths.astResult)],
      ["mirout", "MIR Output", readText(paths.mirStdout)],
      ["tokens", "Tokens", json(paths.tokens)], ["ast", "AST JSON", json(paths.ast)], ["semantic", "Semantic", json(paths.semantic)], ["hir", "HIR", json(paths.hir)],
      ["mir", "MIR Full JSON", json(paths.mir)], ["verify", "MIR Verify", json(paths.mirVerify)], ["artifact", "Artifact", json(paths.artifact)],
      ["diagnostics", "Diagnostics", [json(paths.vscodeDiagnostics), json(paths.allDiagnostics), readText(paths.checkStderr)].join("\n")],
      ["js", "JavaScript", readText(paths.js)], ["quickjs", "QuickJS Output", readText(paths.quickJsStdout) + "\n" + readText(paths.quickJsStderr)],
      ["wat", "WAT", readText(paths.wat)], ["wasm", "WASM Report", json(paths.wasmReport) + "\n" + readText(paths.wasmRunStdout) + "\n" + readText(paths.wasmRunStderr)],
      ["browser", "Browser Bundle", json(paths.browserReport) + "\n" + json(paths.browserManifest) + "\n" + readText(paths.browserStdout) + "\n" + readText(paths.browserStderr)],
      ["build", "EXE Build", readText(paths.buildStdout) + "\n" + readText(paths.buildStderr)], ["dll", "DLL Build", readText(paths.dllStdout) + "\n" + readText(paths.dllStderr)],
      ["export", "Export Log", readText(paths.exportStdout) + "\n" + readText(paths.exportStderr)]
    ];
    const buttons = tabs.map(([id, title]) => `<button data-tab="${id}">${htmlEscape(title)}</button>`).join("");
    const bodies = tabs.map(([id, _title, content]) => `<section id="${id}"><pre>${htmlEscape(content === "undefined" ? "" : content)}</pre></section>`).join("");
    const panel = vscode.window.createWebviewPanel("uxbasicWorkbench", `uXBasic: ${path.basename(source)}`, vscode.ViewColumn.Beside, { enableScripts: true, retainContextWhenHidden: true, enableFindWidget: true });
    panel.webview.html = `<!doctype html><html><head><meta charset="utf-8"><style>body{font-family:var(--vscode-font-family);padding:12px}.tabs{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}button{padding:6px 9px;border:1px solid var(--vscode-button-border);background:var(--vscode-button-secondaryBackground);color:var(--vscode-button-secondaryForeground);cursor:pointer;border-radius:4px}button.active{background:var(--vscode-button-background);color:var(--vscode-button-foreground)}section{display:none}section.active{display:block}pre{white-space:pre-wrap;overflow:auto;background:var(--vscode-textCodeBlock-background);padding:10px;border-radius:5px;max-height:75vh}</style></head><body><h2>uXBasic Workbench — ${htmlEscape(path.basename(source))}</h2><div class="tabs">${buttons}</div>${bodies}<script>const b=[...document.querySelectorAll('button')],s=[...document.querySelectorAll('section')];function show(id){b.forEach(x=>x.classList.toggle('active',x.dataset.tab===id));s.forEach(x=>x.classList.toggle('active',x.id===id));}b.forEach(x=>x.onclick=()=>show(x.dataset.tab));if(b.length)show(b[0].dataset.tab);</script></body></html>`;
  }
}

module.exports = { UxbWorkbench, sessionPaths };
