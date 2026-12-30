"use strict";

const fs = require("fs");
const path = require("path");
const vscode = require("vscode");
const { loadProfiles, getActiveProfile } = require("./uxbProfiles");

class Node {
  constructor(label, kind, fullPath, command, description) {
    this.label = label;
    this.kind = kind;
    this.fullPath = fullPath || "";
    this.command = command;
    this.description = description || "";
  }
}

class UxbProjectTreeProvider {
  constructor(rootGetter) {
    this.rootGetter = rootGetter;
    this._change = new vscode.EventEmitter();
    this.onDidChangeTreeData = this._change.event;
  }

  refresh() { this._change.fire(undefined); }

  getTreeItem(node) {
    const isFolder = node.kind === "folder" || node.kind === "section";
    const item = new vscode.TreeItem(node.label, isFolder ? vscode.TreeItemCollapsibleState.Collapsed : vscode.TreeItemCollapsibleState.None);
    item.description = node.description;
    item.contextValue = node.kind;
    if (node.kind === "file") {
      item.resourceUri = vscode.Uri.file(node.fullPath);
      item.command = { command: "vscode.open", title: "Open", arguments: [item.resourceUri] };
    } else if (node.command) {
      item.command = node.command;
    }
    if (node.kind === "action") item.iconPath = new vscode.ThemeIcon("play");
    if (node.kind === "profile") item.iconPath = new vscode.ThemeIcon("settings-gear");
    if (node.kind === "output") item.iconPath = new vscode.ThemeIcon("output");
    return item;
  }

  getChildren(node) {
    const root = this.rootGetter();
    if (!root) return [];
    if (!node) {
      return [
        new Node("Language and Checks", "section"),
        new Node("Native Run and Build", "section"),
        new Node("JavaScript and QuickJS", "section"),
        new Node("WebAssembly and Browser", "section"),
        new Node("Project", "section"),
        new Node("Generated Outputs", "section"),
        new Node("Toolchain Profiles", "section")
      ];
    }
    if (node.kind === "section" && node.label === "Language and Checks") {
      return [
        new Node("Check Lexer / Parser / Semantic", "action", "", { command: "uxbasic.checkCurrent", title: "Check" }),
        new Node("Synchronize Language Surface", "action", "", { command: "uxbasic.syncLanguageSurface", title: "Sync" }),
        new Node("Open Generated Language Surface", "action", "", { command: "uxbasic.openLanguageSurface", title: "Open Surface" }),
        new Node("Re-index Libraries", "action", "", { command: "uxbasic.reindexLibraries", title: "Re-index" }),
        new Node("Export AST / Semantic / MIR JSON", "action", "", { command: "uxbasic.exportAllLayers", title: "Export" })
      ];
    }
    if (node.kind === "section" && node.label === "Native Run and Build") {
      return [
        new Node("Run AST Interpreter", "action", "", { command: "uxbasic.runAst", title: "Run AST" }),
        new Node("Run MIR Interpreter", "action", "", { command: "uxbasic.runMir", title: "Run MIR" }),
        new Node("Compare AST and MIR", "action", "", { command: "uxbasic.compareInterpreters", title: "Compare" }),
        new Node("Build x64 EXE", "action", "", { command: "uxbasic.buildExe", title: "Build EXE" }),
        new Node("Build Current DLL", "action", "", { command: "uxbasic.buildCurrentDll", title: "Build DLL" }),
        new Node("Build uXBasic Compiler", "action", "", { command: "uxbasic.buildCompiler", title: "Build Compiler" }),
        new Node("Build Core Libraries", "action", "", { command: "uxbasic.buildLibraries", title: "Build Libraries" }),
        new Node("Toolchain Doctor", "action", "", { command: "uxbasic.toolchainDoctor", title: "Doctor" })
      ];
    }
    if (node.kind === "section" && node.label === "JavaScript and QuickJS") {
      return [
        new Node("Emit JavaScript", "action", "", { command: "uxbasic.emitJavaScript", title: "Emit JS" }),
        new Node("Run with QuickJS", "action", "", { command: "uxbasic.runQuickJs", title: "Run QuickJS" }),
        new Node("Build uxjsrt.dll", "action", "", { command: "uxbasic.buildQuickJsRuntime", title: "Build QuickJS Runtime" })
      ];
    }
    if (node.kind === "section" && node.label === "WebAssembly and Browser") {
      return [
        new Node("Emit WAT", "action", "", { command: "uxbasic.emitWat", title: "Emit WAT" }),
        new Node("Emit WASM", "action", "", { command: "uxbasic.emitWasm", title: "Emit WASM" }),
        new Node("Validate WASM", "action", "", { command: "uxbasic.validateWasm", title: "Validate WASM" }),
        new Node("Run WASM Export", "action", "", { command: "uxbasic.runWasmExport", title: "Run WASM" }),
        new Node("Build uxwasmrt.dll", "action", "", { command: "uxbasic.buildWasmRuntime", title: "Build WASM Runtime" }),
        new Node("Build Browser Bundle", "action", "", { command: "uxbasic.buildBrowserBundle", title: "Build Browser" }),
        new Node("Open Browser Bundle", "action", "", { command: "uxbasic.openBrowserBundle", title: "Open Browser" })
      ];
    }
    if (node.kind === "section" && node.label === "Project") {
      const dirs = ["src", "compiler", "tests", "xtestx", "libsx", "include", "runtime", "runtime_ext", "examples", "docs", "vscode-extension"];
      return dirs.filter((d) => fs.existsSync(path.join(root, d))).map((d) => new Node(d, "folder", path.join(root, d)));
    }
    if (node.kind === "section" && node.label === "Generated Outputs") {
      const out = getActiveProfile(root, "").resolved.outputDir;
      if (!fs.existsSync(out)) return [new Node("No outputs yet", "output", out)];
      return this.readDirectory(out, "file");
    }
    if (node.kind === "section" && node.label === "Toolchain Profiles") {
      const data = loadProfiles(root);
      return Object.keys(data.profiles || {}).map((name) => new Node(name, "profile", "", { command: "uxbasic.manageProfiles", title: "Profiles" }, name === data.activeProfile ? "active" : ""));
    }
    if (node.kind === "folder") return this.readDirectory(node.fullPath, "file");
    return [];
  }

  readDirectory(dir, fileKind) {
    try {
      return fs.readdirSync(dir, { withFileTypes: true })
        .filter((e) => !e.name.startsWith(".") && e.name !== "node_modules")
        .sort((a, b) => Number(b.isDirectory()) - Number(a.isDirectory()) || a.name.localeCompare(b.name))
        .slice(0, 400)
        .map((e) => new Node(e.name, e.isDirectory() ? "folder" : fileKind, path.join(dir, e.name)));
    } catch (_e) {
      return [];
    }
  }
}

module.exports = { UxbProjectTreeProvider };
