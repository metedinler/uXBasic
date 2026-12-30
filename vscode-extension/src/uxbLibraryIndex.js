"use strict";

const fs = require("fs");
const path = require("path");

const CACHE_REL = path.join(".vscode", "uxbasic.library-index.json");
function walk(root, out, limit) {
  if (!root || !fs.existsSync(root) || out.length >= limit) return;
  let entries = []; try { entries = fs.readdirSync(root, { withFileTypes: true }); } catch (_e) { return; }
  for (const entry of entries) {
    if (out.length >= limit) break;
    if (entry.name.startsWith(".") || ["build", "dist", "vendor", "downloads", "node_modules", "Snapshoots"].includes(entry.name)) continue;
    const full = path.join(root, entry.name);
    if (entry.isDirectory()) walk(full, out, limit);
    else if (/\.(?:bas|bi|uxb|uxbh|uxh|fbs)$/i.test(entry.name)) out.push(full);
  }
}

class UxbLibraryIndex {
  constructor() { this.symbols = new Map(); this.files = 0; this.generatedAt = ""; this.root = ""; }
  clear() { this.symbols.clear(); this.files = 0; }
  add(symbol) { const key = String(symbol.name || "").toUpperCase(); if (!key) return; if (!this.symbols.has(key)) this.symbols.set(key, []); this.symbols.get(key).push(symbol); }
  cachePath(root) { return path.join(root, CACHE_REL); }
  loadCache(root) {
    try {
      const data = JSON.parse(fs.readFileSync(this.cachePath(root), "utf8"));
      if (![1, 2].includes(data.schemaVersion) || !Array.isArray(data.symbols)) return false;
      this.clear(); this.root = root; this.files = Number(data.files || 0); this.generatedAt = String(data.generatedAt || "");
      for (const item of data.symbols) this.add(item);
      return this.symbols.size > 0;
    } catch (_e) { return false; }
  }
  saveCache(root) {
    try {
      fs.mkdirSync(path.dirname(this.cachePath(root)), { recursive: true });
      fs.writeFileSync(this.cachePath(root), JSON.stringify({ schemaVersion: 2, root, files: this.files, generatedAt: this.generatedAt, symbols: this.all() }, null, 2) + "\n", "utf8");
    } catch (_e) { /* cache is optional */ }
  }
  rebuild(uxbRoot) {
    this.clear(); this.root = uxbRoot;
    const files = [];
    for (const rel of ["libsx", "include/modules", "runtime", "runtime_ext"]) walk(path.join(uxbRoot, rel), files, 12000);
    const routineDecl = /^\s*(?:(PUBLIC|PRIVATE|PROTECTED|STATIC|FRIEND)\s+)?(?:(DECLARE)\s+)?(FUNCTION|SUB|EVENT|PIPE|THREAD|PARALEL|METHOD|PROPERTY)\s+([A-Za-z_][A-Za-z0-9_.$]*)\s*(\([^)]*\))?\s*(?:AS\s+([A-Za-z_][A-Za-z0-9_.]*))?/i;
    const typeDecl = /^\s*(TYPE|STRUCT|UNION|CLASS|INTERFACE|ENUM|NAMESPACE|MODULE)\s+([A-Za-z_][A-Za-z0-9_.]*)/i;
    const constDecl = /^\s*(?:(PUBLIC|PRIVATE|STATIC)\s+)?CONST\s+([A-Za-z_][A-Za-z0-9_.$]*)\s*(?:AS\s+([A-Za-z_][A-Za-z0-9_.]*))?/i;
    for (const file of files) {
      let text = ""; try { text = fs.readFileSync(file, "utf8"); } catch (_e) { continue; }
      this.files += 1;
      const physical = text.split(/\r?\n/), logical = [];
      for (let i = 0; i < physical.length; i += 1) {
        const startLine = i; let line = physical[i];
        while (/\s_\s*$/.test(line) && i + 1 < physical.length) { line = line.replace(/\s_\s*$/, " ") + physical[++i].trim(); }
        logical.push({ text: line, line: startLine });
      }
      for (const row of logical) {
        let m = routineDecl.exec(row.text);
        if (m) {
          const kind = m[3].toUpperCase(), signature = `${kind} ${m[4]}${m[5] || ""}${m[6] ? ` AS ${m[6]}` : ""}`;
          this.add({ name: m[4], kind: kind.toLowerCase(), signature, file, line: row.line, detail: path.relative(uxbRoot, file) });
          continue;
        }
        m = typeDecl.exec(row.text);
        if (m) { this.add({ name: m[2], kind: m[1].toLowerCase(), signature: `${m[1].toUpperCase()} ${m[2]}`, file, line: row.line, detail: path.relative(uxbRoot, file) }); continue; }
        m = constDecl.exec(row.text);
        if (m) this.add({ name: m[2], kind: "constant", signature: `CONST ${m[2]}${m[3] ? ` AS ${m[3]}` : ""}`, file, line: row.line, detail: path.relative(uxbRoot, file) });
      }
    }
    this.generatedAt = new Date().toISOString(); this.saveCache(uxbRoot);
    return { files: this.files, symbols: this.all().length, generatedAt: this.generatedAt };
  }
  find(name) { return this.symbols.get(String(name || "").toUpperCase()) || []; }
  all() { return [...this.symbols.values()].flat(); }
}

module.exports = { UxbLibraryIndex, CACHE_REL };
