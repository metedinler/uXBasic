const bundle = process.argv[2];
const missingSurface = process.argv.includes("--missing-surface");
const output = {textContent: ""};
const consoleLines = [];

global.document = {
  getElementById(id) {
    if (missingSurface) return null;
    return id === "uxb-console" || id === "ux-output" ? output : null;
  },
};
global.console = {
  log(value) { consoleLines.push(String(value)); },
  error(value) { consoleLines.push("ERROR:" + String(value)); },
};

require(require("path").resolve(bundle));
setImmediate(() => {
  const expected = "browser-output-ok";
  if (missingSurface) {
    if (output.textContent !== "") {
      process.stderr.write("missing-surface unexpectedly received DOM output\n");
      process.exit(1);
    }
  } else {
    if (!output.textContent.includes(expected) || consoleLines.length !== 0) {
      process.stderr.write(`DOM sink mismatch: output=${JSON.stringify(output.textContent)} console=${JSON.stringify(consoleLines)}\n`);
      process.exit(1);
    }
  }
  process.stdout.write(JSON.stringify({output: output.textContent, consoleLines}) + "\n");
});
