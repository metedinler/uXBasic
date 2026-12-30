const P = require('./uxbparsenum.js');
const buf = require('fs').readFileSync(0);
const parts = buf.toString('latin1').split('\0'); if (parts[parts.length - 1] === '') parts.pop();
const out = [];
for (const s of parts) {
  const row = [];
  for (let kind = 1; kind <= 10; kind++) for (let lax = 0; lax < 2; lax++) {
    const [st, b] = P.raw(s, kind, lax);
    row.push(st === 0 ? '0:' + b.toString(16) : String(st));
  }
  out.push(row.join(' '));
}
process.stdout.write(out.join('\n') + '\n');
