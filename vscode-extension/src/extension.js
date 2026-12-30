"use strict";

const vscode = require("vscode");
const { resolveUxbRoot } = require("./uxbWorkspace");
const { UxbProjectTreeProvider } = require("./uxbProjectTree");
const { UxbWorkbench } = require("./uxbWorkbench");
const { registerLanguageFeatures } = require("./uxbLanguageFeatures");

function activate(context) {
  const rootGetter = () => resolveUxbRoot(vscode);
  const tree = new UxbProjectTreeProvider(rootGetter);
  const treeView = vscode.window.createTreeView("uxbasic.projectView", { treeDataProvider: tree, showCollapseAll: true, canSelectMany: false });
  context.subscriptions.push(treeView);

  const workbench = new UxbWorkbench(context, tree);
  const commands = {
    "uxbasic.openWorkbench": () => workbench.openDashboard(),
    "uxbasic.refreshProject": () => tree.refresh(),
    "uxbasic.manageProfiles": () => workbench.manageProfiles(),
    "uxbasic.toolchainDoctor": () => workbench.toolchainDoctor(),
    "uxbasic.openTerminal": () => workbench.openTerminal(),
    "uxbasic.runFileInTerminal": (resource) => workbench.runFileInTerminal(resource),
    "uxbasic.runAst": () => workbench.runInterpreter("AST"),
    "uxbasic.runMir": () => workbench.runInterpreter("MIR"),
    "uxbasic.compareInterpreters": () => workbench.compareInterpreters(),
    "uxbasic.exportAllLayers": () => workbench.exportAllLayers(),
    "uxbasic.emitJavaScript": () => workbench.emitJavaScript(),
    "uxbasic.runQuickJs": () => workbench.runQuickJs(),
    "uxbasic.buildQuickJsRuntime": () => workbench.buildQuickJsRuntime(),
    "uxbasic.emitWat": () => workbench.emitWat(),
    "uxbasic.emitWasm": () => workbench.emitWasm(),
    "uxbasic.validateWasm": () => workbench.validateWasm(),
    "uxbasic.runWasmExport": () => workbench.runWasmExport(),
    "uxbasic.buildWasmRuntime": () => workbench.buildWasmRuntime(),
    "uxbasic.buildBrowserBundle": () => workbench.buildBrowserBundle(),
    "uxbasic.openBrowserBundle": () => workbench.openBrowserBundle(),
    "uxbasic.syncLanguageSurface": () => workbench.syncLanguageSurface(),
    "uxbasic.buildExe": () => workbench.buildExe(),
    "uxbasic.buildCurrentDll": () => workbench.buildCurrentDll(),
    "uxbasic.buildCompiler": () => workbench.buildCompiler(),
    "uxbasic.buildLibraries": () => workbench.buildLibraries(),
    "uxbasic.stopRunning": () => workbench.stopRunning(),
    "uxbasic.cleanOutputs": () => workbench.cleanOutputs()
  };
  for (const [id, handler] of Object.entries(commands)) context.subscriptions.push(vscode.commands.registerCommand(id, handler));

  registerLanguageFeatures(context, workbench);

  const aliases = {
    "uxbasic.runCurrentAst": "uxbasic.runAst",
    "uxbasic.runCurrentMir": "uxbasic.runMir",
    "uxbasic.exportLayerJson": "uxbasic.exportAllLayers",
    "uxbasic.openLayerDashboard": "uxbasic.openWorkbench",
    "uxbasic.openDashboard": "uxbasic.openWorkbench",
    "uxbasic.runTraceSession": "uxbasic.exportAllLayers",
    "uxbasic.buildWeb": "uxbasic.buildBrowserBundle",
    "uxbasic.emitJs": "uxbasic.emitJavaScript",
    "uxbasic.runWasm": "uxbasic.runWasmExport"
  };
  for (const [oldId, newId] of Object.entries(aliases)) context.subscriptions.push(vscode.commands.registerCommand(oldId, () => vscode.commands.executeCommand(newId)));
}

function deactivate() {}
module.exports = { activate, deactivate };
