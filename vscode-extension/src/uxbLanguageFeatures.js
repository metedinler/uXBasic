"use strict";

const fs = require("fs");
const path = require("path");
const vscode = require("vscode");
const { resolveUxbRoot, ensureDir, safeBase } = require("./uxbWorkspace");
const { getActiveProfile, buildEnvironment, replaceVars } = require("./uxbProfiles");
const { runCaptured, shellInvocation } = require("./uxbProcess");
const { UxbLibraryIndex } = require("./uxbLibraryIndex");

function loadSurface(context) {
  const file = path.join(context.extensionPath, "generated", "language-surface.json");
  try { return JSON.parse(fs.readFileSync(file, "utf8")); } catch (_e) { return { categories: {}, docs: {}, counts: {}, statements: [], cli: [] }; }
}
function wordRange(document, position) { return document.getWordRangeAtPosition(position, /(?:%%|--)?[A-Za-z_][A-Za-z0-9_.$-]*/); }
function symbolKind(kind) {
  const k = String(kind || "").toLowerCase();
  if (k === "function") return vscode.SymbolKind.Function;
  if (["sub", "event", "pipe", "thread", "paralel"].includes(k)) return vscode.SymbolKind.Method;
  if (k === "class") return vscode.SymbolKind.Class;
  if (["type", "struct", "union", "interface"].includes(k)) return vscode.SymbolKind.Struct;
  if (k === "enum") return vscode.SymbolKind.Enum;
  if (["namespace", "module"].includes(k)) return vscode.SymbolKind.Namespace;
  return vscode.SymbolKind.Variable;
}
function completionKind(category) {
  if (category === "types") return vscode.CompletionItemKind.TypeParameter;
  if (category === "functions") return vscode.CompletionItemKind.Function;
  if (category === "dataStructures") return vscode.CompletionItemKind.Struct;
  if (category === "preprocessor") return vscode.CompletionItemKind.Snippet;
  if (category === "operators") return vscode.CompletionItemKind.Operator;
  if (category === "constants") return vscode.CompletionItemKind.Constant;
  return vscode.CompletionItemKind.Keyword;
}
function severity(value) {
  const v = String(value || "error").toLowerCase();
  if (["info", "information", "1"].includes(v)) return vscode.DiagnosticSeverity.Information;
  if (["warning", "warn", "2"].includes(v)) return vscode.DiagnosticSeverity.Warning;
  if (["hint", "0"].includes(v)) return vscode.DiagnosticSeverity.Hint;
  return vscode.DiagnosticSeverity.Error;
}
function clampRange(document, line, col, length) {
  const l = Math.max(0, Math.min(document.lineCount - 1, Number(line) || 0));
  const text = document.lineAt(l).text;
  const c = Math.max(0, Math.min(text.length, Number(col) || 0));
  return new vscode.Range(l, c, l, Math.min(text.length, c + Math.max(1, Number(length) || 1)));
}

class UxbDiagnostics {
  constructor(context, output) {
    this.context = context; this.output = output;
    this.collection = vscode.languages.createDiagnosticCollection("uXBasic");
    this.timers = new Map();
    this.diagnosticUris = new Map();
    context.subscriptions.push(this.collection);
  }

  parseText(text, document) {
    const result = [];
    const patterns = [
      /(?:^|\s)([^\r\n:]+\.(?:uxb|bas|uxbh)):(\d+):(\d+):\s*(?:(error|fatal|warning|warn)\s*)?([^\r\n]+)/gim,
      /line\s*[=:]\s*(\d+)\s*(?:[,; ]+col(?:umn)?\s*[=:]\s*(\d+))?[^\r\n]*?[:\-]\s*([^\r\n]+)/gim,
      /\[(ERROR|FATAL|WARN|WARNING|INFO)[^\]]*\]\s*([^\r\n]+)/gim
    ];
    patterns.forEach((re, index) => { let m; while ((m = re.exec(text)) !== null) {
      let line = 0, col = 0, message = "", sev = "error";
      if (index === 0) { line = Number(m[2]) - 1; col = Number(m[3]) - 1; sev = m[4] || "error"; message = m[5]; }
      else if (index === 1) { line = Number(m[1]) - 1; col = Number(m[2] || 1) - 1; message = m[3]; }
      else { sev = m[1]; message = m[2]; }
      const d = new vscode.Diagnostic(clampRange(document, line, col, 1), message.trim(), severity(sev)); d.source = "uXBasic"; result.push(d);
    }});
    return result;
  }

  diagnosticRecordFromObject(item, document, sourceName) {
    if (!item || typeof item !== "object") return null;
    const src = item.source && typeof item.source === "object" ? item.source : {};
    const range = item.range || {}, start = range.start || {}, end = range.end || {};
    const hasVsRange = Number.isFinite(Number(start.line));
    const line = hasVsRange ? Math.max(0, Number(start.line)) : Math.max(0, Number(src.line ?? item.lineNo ?? item.line ?? 1) - 1);
    const col = hasVsRange ? Math.max(0, Number(start.character || 0)) : Math.max(0, Number(src.col ?? item.colNo ?? item.column ?? 1) - 1);
    let length = Number(src.length ?? item.length ?? 1) || 1;
    if (hasVsRange && Number(end.line) === line) length = Math.max(1, Number(end.character || col + 1) - col);
    const sourceFile = String(item.file ?? src.file ?? item.sourceFile ?? "").trim();
    let uri = document.uri;
    if (sourceFile) {
      const candidate = path.isAbsolute(sourceFile) ? sourceFile : path.resolve(path.dirname(document.uri.fsPath), sourceFile);
      uri = vscode.Uri.file(candidate);
    }
    const current = path.resolve(uri.fsPath).toLowerCase() === path.resolve(document.uri.fsPath).toLowerCase();
    const diagnosticRange = current ? clampRange(document, line, col, length) : new vscode.Range(line, col, line, col + Math.max(1, length));
    const message = String(item.message ?? item.message_tr ?? item.message_en ?? item.hint_tr ?? item.code ?? "uXBasic diagnostic");
    const d = new vscode.Diagnostic(diagnosticRange, message, severity(item.severity));
    d.source = String(item.source && typeof item.source === "string" ? item.source : sourceName || item.layer || "uXBasic");
    if (item.code) d.code = String(item.code);
    return { uri, diagnostic: d };
  }

  readJsonDiagnosticRecords(file, document, sourceName) {
    try {
      const data = JSON.parse(fs.readFileSync(file, "utf8"));
      const list = Array.isArray(data) ? data : Array.isArray(data.diagnostics) ? data.diagnostics : Array.isArray(data.items) ? data.items : [];
      return list.map((item) => this.diagnosticRecordFromObject(item, document, sourceName)).filter(Boolean);
    } catch (_e) { return []; }
  }

  clearPrevious(document) {
    const key = document.uri.toString(), prior = this.diagnosticUris.get(key) || new Set([key]);
    for (const value of prior) this.collection.delete(vscode.Uri.parse(value));
    this.diagnosticUris.delete(key);
  }

  async check(document, reveal) {
    if (!document || document.languageId !== "uxbasic" || document.isUntitled) return [];
    const root = resolveUxbRoot(vscode); if (!root) return [];
    const cfg = vscode.workspace.getConfiguration("uxbasic");
    if (cfg.get("diagnosticsIgnoreCompilerSources", true)) {
      const rel = path.relative(root, document.uri.fsPath).replace(/\\/g, "/");
      if (/^(?:src|compiler|runtime_ext|native|vscode-extension|tool_py|tools)\//i.test(rel)) {
        this.clearPrevious(document); return [];
      }
    }
    await document.save();
    const ctx = getActiveProfile(root, document.uri.fsPath), profile = ctx.resolved;
    if (!fs.existsSync(profile.uxb)) return [];
    const dir = ensureDir(path.join(profile.outputDir, safeBase(document.uri.fsPath), "diagnostics"));
    const files = {
      lexer: path.join(dir, "lexer.json"), parser: path.join(dir, "parser.json"), semantic: path.join(dir, "semantic.json"),
      all: path.join(dir, "all.json"), vscode: path.join(dir, "vscode.json"), root: path.join(dir, "artifacts")
    };
    const vars = Object.assign({}, ctx.vars, profile, {
      file: document.uri.fsPath, diagnosticsRoot: files.root, lexerDiagnostics: files.lexer, parserDiagnostics: files.parser,
      semanticDiagnostics: files.semantic, allDiagnostics: files.all, vscodeDiagnostics: files.vscode
    });
    for (const file of [files.lexer, files.parser, files.semantic, files.all, files.vscode]) {
      try { fs.unlinkSync(file); } catch (_e) { /* stale file absent */ }
    }
    const template = String(ctx.raw.checkCommand || "").trim();
    const fallback = ["sem", document.uri.fsPath, "--lexer-diagnostics-json-out", files.lexer, "--parser-diagnostics-json-out", files.parser,
      "--semantic-diagnostics-json-out", files.semantic, "--all-diagnostics-json-out", files.all, "--vscode-diagnostics-json-out", files.vscode,
      "--out-root", files.root, "--run-id", "vscode_check"];
    this.output.clear(); this.output.appendLine(`[CHECK] ${profile.uxb} ${fallback.join(" ")}`);
    const env = buildEnvironment(profile);
    let run;
    if (template) {
      const invocation = shellInvocation(replaceVars(template, vars), env);
      run = await runCaptured(invocation.command, invocation.args, { cwd: root, env, channel: this.output, windowsVerbatimArguments: invocation.windowsVerbatimArguments });
    } else {
      run = await runCaptured(profile.uxb, fallback, { cwd: root, env, channel: this.output });
    }
    const records = [];
    records.push(...this.readJsonDiagnosticRecords(files.vscode, document, "uXBasic"));
    records.push(...this.readJsonDiagnosticRecords(files.all, document, "uXBasic"));
    records.push(...this.readJsonDiagnosticRecords(files.lexer, document, "uXBasic lexer"));
    records.push(...this.readJsonDiagnosticRecords(files.parser, document, "uXBasic parser"));
    records.push(...this.readJsonDiagnosticRecords(files.semantic, document, "uXBasic semantic"));
    records.push(...this.parseText(`${run.stdout}\n${run.stderr}`, document).map((diagnostic) => ({ uri: document.uri, diagnostic })));
    this.clearPrevious(document);
    const grouped = new Map(), seen = new Set(), touched = new Set();
    for (const record of records) {
      const uriKey = record.uri.toString(), d = record.diagnostic;
      const key = `${uriKey}:${d.range.start.line}:${d.range.start.character}:${d.severity}:${d.message}`;
      if (seen.has(key)) continue;
      seen.add(key); touched.add(uriKey);
      if (!grouped.has(uriKey)) grouped.set(uriKey, { uri: record.uri, diagnostics: [] });
      grouped.get(uriKey).diagnostics.push(d);
    }
    const currentKey = document.uri.toString();
    if (!grouped.has(currentKey)) grouped.set(currentKey, { uri: document.uri, diagnostics: [] });
    for (const value of grouped.values()) this.collection.set(value.uri, value.diagnostics);
    touched.add(currentKey); this.diagnosticUris.set(currentKey, touched);
    if (reveal || run.code !== 0) this.output.show(true);
    return grouped.get(currentKey).diagnostics;
  }

  schedule(document) {
    const cfg = vscode.workspace.getConfiguration("uxbasic"); if (!cfg.get("diagnosticsOnSave", true)) return;
    const key = document.uri.toString(); clearTimeout(this.timers.get(key));
    this.timers.set(key, setTimeout(() => this.check(document, false), Number(cfg.get("diagnosticsDebounceMs", 600)) || 600));
  }
}

function declarationSymbols(document) {
  const out = [];
  const re = /^\s*(FUNCTION|SUB|EVENT|PIPE|THREAD|PARALEL|TYPE|STRUCT|UNION|CLASS|INTERFACE|ENUM|NAMESPACE|MODULE|MAIN)\s*([A-Za-z_][A-Za-z0-9_.]*)?/i;
  for (let line = 0; line < document.lineCount; line += 1) {
    const text = document.lineAt(line).text, m = re.exec(text); if (!m) continue;
    const name = m[2] || m[1].toUpperCase(), range = new vscode.Range(line, 0, line, text.length);
    out.push(new vscode.DocumentSymbol(name, m[1].toUpperCase(), symbolKind(m[1]), range, range));
  }
  return out;
}

function registerLanguageFeatures(context, workbench) {
  const surface = loadSurface(context), index = new UxbLibraryIndex(), root = resolveUxbRoot(vscode);
  if (root) index.loadCache(root);
  const selector = [{ language: "uxbasic", scheme: "file" }], diagnostics = new UxbDiagnostics(context, workbench.channel("Diagnostics"));
  const completionItems = [];
  for (const [category, values] of Object.entries(surface.categories || {})) {
    if (!Array.isArray(values) || ["allKeywords", "otherKeywords"].includes(category)) continue;
    for (const raw of values) {
      const label = category === "preprocessor" ? `%%${raw}` : raw, item = new vscode.CompletionItem(label, completionKind(category));
      item.detail = `uXBasic ${category}`;
      const doc = surface.docs && surface.docs[raw]; if (doc && doc.usage) item.documentation = new vscode.MarkdownString(`\`${doc.usage}\``);
      if (category === "preprocessor") item.insertText = `%%${raw}`;
      completionItems.push(item);
    }
  }
  for (const cli of surface.cliOptions || []) {
    const name = typeof cli === "string" ? cli : cli.name; if (!name) continue;
    const item = new vscode.CompletionItem(name, vscode.CompletionItemKind.Value); item.detail = "uXBasic CLI option"; completionItems.push(item);
  }

  context.subscriptions.push(vscode.languages.registerCompletionItemProvider(selector, {
    provideCompletionItems() {
      const max = Number(vscode.workspace.getConfiguration("uxbasic").get("maximumLibrarySymbols", 5000)) || 5000;
      const libs = index.all().slice(0, max).map((s) => { const item = new vscode.CompletionItem(s.name, s.kind === "function" ? vscode.CompletionItemKind.Function : vscode.CompletionItemKind.Struct); item.detail = s.signature; item.documentation = new vscode.MarkdownString(`Defined in \`${s.detail}\``); return item; });
      return completionItems.concat(libs);
    }
  }, ".", "%", "-"));

  context.subscriptions.push(vscode.languages.registerHoverProvider(selector, {
    provideHover(document, position) {
      const range = wordRange(document, position); if (!range) return null;
      const r = resolveUxbRoot(vscode); if (r && !index.all().length) index.loadCache(r);
      const raw = document.getText(range), key = raw.replace(/^%%/, "").toUpperCase(), doc = surface.docs && surface.docs[key], defs = index.find(raw);
      if (!doc && !defs.length) return null;
      const md = new vscode.MarkdownString(); md.isTrusted = false;
      if (doc) { md.appendMarkdown(`**${key}** — uXBasic ${doc.category || "surface"}\n\n`); if (doc.usage) md.appendCodeblock(doc.usage, "uxbasic"); if (doc.parser) md.appendMarkdown(`Parser: \`${doc.parser}\`\n\n`); if (doc.source) md.appendMarkdown(`Source: \`${doc.source}\`\n\n`); }
      for (const d of defs.slice(0, 5)) md.appendCodeblock(`${d.signature}\n${d.detail}:${d.line + 1}`, "uxbasic");
      return new vscode.Hover(md, range);
    }
  }));

  context.subscriptions.push(vscode.languages.registerDefinitionProvider(selector, { provideDefinition(document, position) { const r = resolveUxbRoot(vscode); if (r && !index.all().length) index.loadCache(r); const range = wordRange(document, position); return range ? index.find(document.getText(range)).map((d) => new vscode.Location(vscode.Uri.file(d.file), new vscode.Position(d.line, 0))) : null; } }));
  context.subscriptions.push(vscode.languages.registerDocumentSymbolProvider(selector, { provideDocumentSymbols: declarationSymbols }));
  context.subscriptions.push(vscode.languages.registerWorkspaceSymbolProvider({ provideWorkspaceSymbols(query) { const q = String(query || "").toUpperCase(); return index.all().filter((s) => !q || s.name.toUpperCase().includes(q)).slice(0, 500).map((s) => new vscode.SymbolInformation(s.name, symbolKind(s.kind), s.detail, new vscode.Location(vscode.Uri.file(s.file), new vscode.Position(s.line, 0)))); } }));

  context.subscriptions.push(vscode.languages.registerFoldingRangeProvider(selector, {
    provideFoldingRanges(document) {
      const starts = /^\s*(IF\b.*THEN\s*$|SELECT\b|FOR\b|WHILE\b|DO\b|TRY\b|FUNCTION\b|SUB\b|EVENT\b|PIPE\b|THREAD\b|PARALEL\b|TYPE\b|STRUCT\b|UNION\b|CLASS\b|INTERFACE\b|ENUM\b|NAMESPACE\b|MODULE\b|%%(?:IF|FOR|FOREACH|JS_BEGIN|WAT_BEGIN|HTML_BEGIN|CSS_BEGIN|JSON_BEGIN|MD_BEGIN)\b)/i;
      const ends = /^\s*(END\s+(?:IF|SELECT|FUNCTION|SUB|EVENT|PIPE|THREAD|PARALEL|TYPE|STRUCT|UNION|CLASS|INTERFACE|ENUM|NAMESPACE|MODULE)|NEXT\b|WEND\b|LOOP\b|END\s+TRY\b|%%(?:ENDIF|NEXT|JS_END|WAT_END|HTML_END|CSS_END|JSON_END|MD_END)\b)/i;
      const stack = [], out = [];
      for (let line = 0; line < document.lineCount; line += 1) { const text = document.lineAt(line).text; if (starts.test(text)) stack.push(line); if (ends.test(text) && stack.length) { const start = stack.pop(); if (line > start) out.push(new vscode.FoldingRange(start, line)); } }
      return out;
    }
  }));

  context.subscriptions.push(vscode.languages.registerSignatureHelpProvider(selector, {
    provideSignatureHelp(document, position) {
      const prefix = document.lineAt(position.line).text.slice(0, position.character);
      const match = /([A-Za-z_][A-Za-z0-9_.$]*)\s*\(([^()]*)$/.exec(prefix);
      if (!match) return null;
      const name = match[1], activeParameter = match[2].trim() ? match[2].split(",").length - 1 : 0;
      const r = resolveUxbRoot(vscode); if (r && !index.all().length) index.loadCache(r);
      const definitions = index.find(name), builtin = surface.docs && surface.docs[name.replace(/\$$/, "").toUpperCase()];
      const signatures = definitions.map((d) => d.signature);
      if (builtin && builtin.usage) signatures.push(builtin.usage);
      if (!signatures.length) return null;
      const help = new vscode.SignatureHelp(); help.activeSignature = 0; help.activeParameter = Math.max(0, activeParameter);
      help.signatures = [...new Set(signatures)].slice(0, 12).map((text) => {
        const info = new vscode.SignatureInformation(text), body = /\(([^)]*)\)/.exec(text);
        info.parameters = body && body[1].trim() ? body[1].split(",").map((part) => new vscode.ParameterInformation(part.trim())) : [];
        return info;
      });
      return help;
    }
  }, "(", ","));

  context.subscriptions.push(vscode.languages.registerDocumentLinkProvider(selector, {
    provideDocumentLinks(document) {
      const r = resolveUxbRoot(vscode), links = [], includeRe = /^\s*(?:INCLUDE|IMPORT(?:\s*\([^)]*\)\s*,)?)\s*"([^"]+)"/i;
      for (let line = 0; line < document.lineCount; line += 1) {
        const text = document.lineAt(line).text, match = includeRe.exec(text); if (!match) continue;
        const requested = match[1], start = text.indexOf(requested), candidates = [path.resolve(path.dirname(document.uri.fsPath), requested)];
        if (r) candidates.push(path.resolve(r, requested), path.resolve(r, "include", requested), path.resolve(r, "include", "modules", requested), path.resolve(r, "libsx", requested));
        const target = candidates.find((candidate) => fs.existsSync(candidate)); if (!target) continue;
        const link = new vscode.DocumentLink(new vscode.Range(line, start, line, start + requested.length), vscode.Uri.file(target));
        link.tooltip = `Open ${target}`; links.push(link);
      }
      return links;
    }
  }));

  const legend = new vscode.SemanticTokensLegend(["keyword", "type", "function", "operator", "macro", "variable"], ["declaration", "readonly"]);
  context.subscriptions.push(vscode.languages.registerDocumentSemanticTokensProvider(selector, {
    provideDocumentSemanticTokens(document) {
      const builder = new vscode.SemanticTokensBuilder(legend);
      const maps = new Map();
      for (const [category, values] of Object.entries(surface.categories || {})) for (const v of Array.isArray(values) ? values : []) maps.set(String(v).toUpperCase(), category);
      const re = /(?:%%)?[A-Za-z_][A-Za-z0-9_.$]*/g;
      for (let line = 0; line < document.lineCount; line += 1) { const text = document.lineAt(line).text; let m; while ((m = re.exec(text)) !== null) {
        const raw = m[0], category = maps.get(raw.replace(/^%%/, "").toUpperCase()); if (!category) continue;
        const token = category === "types" || category === "dataStructures" ? "type" : category === "functions" ? "function" : category === "operators" ? "operator" : category === "preprocessor" ? "macro" : "keyword";
        builder.push(line, m.index, raw.length, token, []);
      }}
      return builder.build();
    }
  }, legend));

  context.subscriptions.push(vscode.workspace.onDidSaveTextDocument((d) => diagnostics.schedule(d)));
  context.subscriptions.push(vscode.workspace.onDidCloseTextDocument((d) => diagnostics.clearPrevious(d)));
  context.subscriptions.push(vscode.commands.registerCommand("uxbasic.checkCurrent", async () => { const doc = vscode.window.activeTextEditor && vscode.window.activeTextEditor.document; if (doc) await diagnostics.check(doc, true); }));
  context.subscriptions.push(vscode.commands.registerCommand("uxbasic.reindexLibraries", () => { const r = resolveUxbRoot(vscode); if (!r) return; const stats = index.rebuild(r); vscode.window.showInformationMessage(`uXBasic library index: ${stats.symbols} symbols from ${stats.files} files.`); }));
  context.subscriptions.push(vscode.commands.registerCommand("uxbasic.openLanguageSurface", async () => { const file = path.join(context.extensionPath, "generated", "language-surface.json"); await vscode.window.showTextDocument(vscode.Uri.file(file), { preview: false }); }));
  return { surface, index, diagnostics };
}

module.exports = { registerLanguageFeatures, loadSurface };
