const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const ctx = vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(__dirname, '../src/freehand/web/md.js'), 'utf8'), ctx);
const formula = String.raw`\boxed{
\begin{gathered}
\text{Совместное влияние обстоятельств}\\
\Downarrow\\
\text{Достаточное действующее последствие}\\
\Downarrow\\
\text{Избирательное функциональное продолжение}\\
\Downarrow\\
\text{Новое совместное влияние обстоятельств}
\end{gathered}
}`;
for (const input of [formula, '$$\n' + formula + '\n$$', '\\[\n' + formula + '\n\\]']) {
  const html = ctx.markdown(input);
  assert.match(html, /<math /);
  assert.match(html, /class="m-boxed"/);
  assert.equal((html.match(/<mtr>/g) || []).length, 7);
  assert.equal((html.match(/<mo>⇓<\/mo>/g) || []).length, 3);
  assert.match(html, /<mtext>Совместное влияние обстоятельств<\/mtext>/);
  assert.doesNotMatch(html, /class="[^"]*m-src/);
}
assert.doesNotMatch(ctx.markdown('~~~latex\n' + formula + '\n~~~'), /<math /);
assert.doesNotMatch(ctx.markdown('\\boxed{unfinished'), /<math /);
assert.match(ctx.markdown(String.raw`$\boxed{\text{<script>}}$`), /&lt;script&gt;/);
assert.doesNotMatch(ctx.markdown(String.raw`$\boxed{\text{<script>}}$`), /<script>/);

