"use strict";

const path = require("node:path");

const output = { textContent: "" };
global.document = {
  getElementById(id) { return id === "uxb-console" ? output : null; }
};

const runtime = process.argv[2];
const program = process.argv[3];
if (!runtime || !program) throw new Error("runtime and generated program are required");
require(path.resolve(runtime));
require(path.resolve(program));

setTimeout(() => {
  const expected = "S363 browser output\n";
  if (output.textContent !== expected) {
    console.error(JSON.stringify({ expected, actual: output.textContent }));
    process.exitCode = 1;
    return;
  }
  console.log("PASS_S363_BROWSER_DOM_OUTPUT");
}, 50);
