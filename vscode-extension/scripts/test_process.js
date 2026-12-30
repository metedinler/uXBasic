"use strict";

const assert = require("assert");
const { shellInvocation } = require("../src/uxbProcess");

function main() {
  const configured = shellInvocation("echo uxb-shell-test", {
    ComSpec: "C:\\Windows\\System32\\cmd.exe",
    SystemRoot: "C:\\Windows"
  }, "win32");
  assert.strictEqual(configured.command, "C:\\Windows\\System32\\cmd.exe");
  assert.deepStrictEqual(configured.args, ["/d", "/s", "/c", "\"echo uxb-shell-test\""]);
  assert.strictEqual(configured.windowsVerbatimArguments, true);

  const fallback = shellInvocation("echo uxb-shell-test", { SystemRoot: "D:\\Windows" }, "win32");
  assert.strictEqual(fallback.command, "D:\\Windows\\System32\\cmd.exe");
  assert.deepStrictEqual(
    shellInvocation('"C:\\Program Files\\uXBasic\\uxb.exe" int "a file.uxb"', {}, "win32").args,
    ["/d", "/s", "/c", '"\"C:\\Program Files\\uXBasic\\uxb.exe\" int \"a file.uxb\""']
  );
  console.log("PASS shell invocation resolution and quoting");
}

try {
  main();
} catch (error) {
  console.error(error);
  process.exitCode = 1;
}
