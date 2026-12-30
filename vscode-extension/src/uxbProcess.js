"use strict";

const cp = require("child_process");
const path = require("path");

function shellInvocation(commandText, env, platform) {
  const shellEnv = env || process.env;
  const targetPlatform = platform || process.platform;
  if (targetPlatform === "win32") {
    const root = shellEnv.SystemRoot || shellEnv.SYSTEMROOT || shellEnv.windir || "C:\\Windows";
    return {
      command: shellEnv.ComSpec || shellEnv.COMSPEC || path.win32.join(root, "System32", "cmd.exe"),
      args: ["/d", "/s", "/c", `"${String(commandText)}"`],
      windowsVerbatimArguments: true
    };
  }
  return {
    command: shellEnv.SHELL || "/bin/sh",
    args: ["-lc", String(commandText)],
    windowsVerbatimArguments: false
  };
}

function quoteShell(value) {
  const s = String(value || "");
  if (!/[\s&|<>^()]/.test(s)) return s;
  return `"${s.replace(/"/g, '\\"')}"`;
}

function runCaptured(command, args, options) {
  const opts = options || {};
  return new Promise((resolve) => {
    const proc = cp.spawn(command, args || [], {
      cwd: opts.cwd,
      env: opts.env,
      windowsHide: true,
      windowsVerbatimArguments: opts.windowsVerbatimArguments === true,
      shell: false
    });
    let stdout = "";
    let stderr = "";
    if (opts.onStart) opts.onStart(proc);
    proc.stdout.on("data", (d) => {
      const text = d.toString();
      stdout += text;
      if (opts.channel) opts.channel.append(text);
    });
    proc.stderr.on("data", (d) => {
      const text = d.toString();
      stderr += text;
      if (opts.channel) opts.channel.append(text);
    });
    proc.on("error", (error) => resolve({ code: -1, stdout, stderr: stderr + error.message, error }));
    proc.on("close", (code) => resolve({ code: code == null ? -1 : code, stdout, stderr }));
  });
}

function sendToTerminal(vscode, name, cwd, command, args, env) {
  const terminal = vscode.window.createTerminal({ name, cwd, env });
  terminal.show(true);
  terminal.sendText([quoteShell(command), ...(args || []).map(quoteShell)].join(" "), true);
  return terminal;
}

function quotePowerShell(value) {
  return `'${String(value == null ? "" : value).replace(/'/g, "''")}'`;
}

function sendToPowerShellTerminal(vscode, name, cwd, command, args, env) {
  const terminal = vscode.window.createTerminal({ name, cwd, env, shellPath: "powershell.exe" });
  terminal.show(true);
  terminal.sendText(["&", quotePowerShell(command), ...(args || []).map(quotePowerShell)].join(" "), true);
  return terminal;
}

module.exports = {
  quoteShell,
  shellInvocation,
  runCaptured,
  sendToTerminal,
  sendToPowerShellTerminal
};
