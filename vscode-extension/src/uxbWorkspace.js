"use strict";

const fs = require("fs");
const path = require("path");

function isFile(p) {
  try { return fs.statSync(p).isFile(); } catch (_e) { return false; }
}

function isDir(p) {
  try { return fs.statSync(p).isDirectory(); } catch (_e) { return false; }
}

function looksLikeUxbRoot(p) {
  return isDir(path.join(p, "src")) &&
    (isFile(path.join(p, "src", "main.bas")) || isFile(path.join(p, "build_64.bat"))) &&
    isDir(path.join(p, "compiler"));
}

function findUxbRootFrom(start) {
  if (!start) return null;
  let cursor = path.resolve(start);
  while (true) {
    if (looksLikeUxbRoot(cursor)) return cursor;
    const nested = path.join(cursor, "uxb");
    if (looksLikeUxbRoot(nested)) return nested;
    const parent = path.dirname(cursor);
    if (!parent || parent === cursor) break;
    cursor = parent;
  }
  return null;
}

function resolveUxbRoot(vscode) {
  const cfg = vscode.workspace.getConfiguration("uxbasic");
  const folders = vscode.workspace.workspaceFolders || [];
  const base = folders.length ? folders[0].uri.fsPath : process.cwd();
  const configured = String(cfg.get("workspaceRoot", "") || "").trim();
  if (configured) {
    const candidate = path.isAbsolute(configured) ? configured : path.join(base, configured);
    const found = findUxbRootFrom(candidate);
    if (found) return found;
  }

  const editor = vscode.window.activeTextEditor;
  if (editor && editor.document && !editor.document.isUntitled) {
    const found = findUxbRootFrom(path.dirname(editor.document.uri.fsPath));
    if (found) return found;
  }

  for (const folder of folders) {
    const found = findUxbRootFrom(folder.uri.fsPath);
    if (found) return found;
  }
  return null;
}

function activeSource(vscode) {
  const editor = vscode.window.activeTextEditor;
  if (!editor || !editor.document || editor.document.isUntitled) return null;
  const ext = path.extname(editor.document.uri.fsPath).toLowerCase();
  if (![".uxb", ".uxbh", ".uxh", ".bas"].includes(ext)) return null;
  return editor.document.uri.fsPath;
}

function ensureDir(p) {
  fs.mkdirSync(p, { recursive: true });
  return p;
}

function safeBase(file) {
  return path.basename(file, path.extname(file)).replace(/[^a-zA-Z0-9_.-]/g, "_");
}

function normalizePath(p) {
  return path.normalize(p);
}

module.exports = {
  isFile,
  isDir,
  looksLikeUxbRoot,
  findUxbRootFrom,
  resolveUxbRoot,
  activeSource,
  ensureDir,
  safeBase,
  normalizePath
};
