# Architecture and Implementation Patterns

## Architecture tiers — pick the smallest

The tier follows three questions: Does it need a remote database? Does it need a secret (API key / password)? Is the dataset too large to inline comfortably?

- **archI — pure frontend**: all questions no. One HTML file, inline CSS/JS, localStorage for persistence. Double-click to run.
- **archII — inlined JSON**: local only, but a bundled dataset is wanted. Same as archI with JSON embedded in a `<script>` block.
- **archIII — frontend + Node proxy**: needs a remote DB or a secret that must never reach the browser. Ship a frontend SPA plus a Node server built only from standard modules (`http`, `fs`, `path`). Keep credentials in `.env`; the proxy holds the SELECT whitelist and forwards model calls.

Design rules that held up in practice:
- Credentials live only on the server side; the delivered package includes `.env.example`, never the real `.env`.
- SQL layer accepts SELECT only, rejects multiple statements, write keywords, and comments; falls back to an embedded mock dataset when offline.
- Port in use → auto-increment and write the actual port to a `proxy.port` file so the launcher opens the right address.
- Provide two run modes: double-click (demo, degraded features with an explicit banner) and a launcher script (full capability). State clearly which features need the backend.

## Single-file implementation patterns

- Inline all CSS and JS. For `.xhtml`, wrap script bodies in `//<![CDATA[` … `//]]>` and confirm the file parses as XML.
- Font and styling choices can be inlined; there is no external dependency.
- Keep all mutable user data in `localStorage` by default; namespace keys to avoid collisions.
- Ship realistic sample data inside the file so every feature is demonstrable offline. Real business data, when the user provides it, is more persuasive than invented mock rows — embed the exact fields and label the source.
- Expose `window.__selfTest = { runOne, runAll, TESTS, ... }` as a hook for automated checks. It is harmless in production and makes regression cheap.

## Embedded test module design

- Number cases TC1, TC2, … Each case carries `{id, name, cat, run, input, async?}`.
- Each `run` returns `{html, pass, time}` consistently, so the renderer stays uniform.
- `runOne(id)` returns a Promise, writes pass/fail plus elapsed time, logs the event, and catches exceptions into a FAIL row.
- `runAll()` chains cases with `Promise.resolve().then(...)` so output nodes are never written concurrently. Append a per-step run log and a final `pass/total` summary.
- Verify with a jsdom harness that executes inline scripts and calls each case's `run` directly; stub network functions before init. See `pitfalls.md` items 1 and 5.

## Test harness skeleton (adapt per project)

```js
const { JSDOM, VirtualConsole } = require('jsdom');
const src = fs.readFileSync(path.join(process.cwd(), 'inde.xhtml'), 'utf8');
const vc = new VirtualConsole();
const errs = [];
vc.on('jsdomError', e => errs.push('jsdomError: ' + (e?.detail?.message || e.message)));
vc.on('error', e => errs.push('error: ' + e.message));
const dom = new JSDOM(src, {
  runScripts: 'outside-only', virtualConsole: vc,
  contentType: 'application/xhtml+xml', pretendToBeVisual: true,
  url: 'http://localhost/inde.xhtml',
  beforeParse(w){
    w.fetch = () => Promise.reject(new Error('offline'));
    w.apiPost = () => Promise.resolve({ok:false});
    w.checkHealth = () => Promise.resolve(false);
  }
});
[...dom.window.document.querySelectorAll('script')].forEach(s => {
  if(s.textContent) new dom.window.Function(s.textContent).call(dom.window);
});
// then call window.__selfTest.TESTS[i].run() directly and assert pass
```
