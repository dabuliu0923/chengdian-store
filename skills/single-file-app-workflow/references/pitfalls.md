# Pitfalls — Root Causes and Fixes

A field log of failures that cost real debugging time. Each entry states the symptom, the mechanism, and the durable fix. These are verifiable facts from an actual build; treat them as hazards to design around, not as guesses.

## 1. Tool helper assumes object attrs, receives a string class name

- **Symptom**: every button dead, greeting missing, floating test button absent, test panel blank.
- **Mechanism**: `el(tag, attrs, html)` iterated with `for...in` assuming an object. Callers passed a string like `'card'`; the loop did `setAttribute('0','c')`, throwing `InvalidCharacterError`, which aborted `init()` on its first line. Syntax checks and XML validation both passed — only runtime execution exposed it.
- **Fix**: normalize the input at the top of the helper:

```js
function el(tag, attrs, html){
  var e=document.createElement(tag);
  if(attrs){
    if(typeof attrs==='string'){ e.className=attrs; }
    else { for(var k in attrs){
      if(k==='class') e.className=attrs[k];
      else if(k==='html') e.innerHTML=attrs[k];
      else e.setAttribute(k,attrs[k]);
    }}
  }
  if(html!=null) e.innerHTML=html;
  return e;
}
```

- **Lesson**: a runtime smoke test that actually executes `init()` is mandatory. Static checks are insufficient.

## 2. Editing inside a CDATA block merges a comment with code

- **Symptom**: a data assignment silently disappeared after a targeted edit.
- **Mechanism**: an edit joined a `// 时间序列` comment with the `EMBED.ts=` assignment onto one line, commenting out the assignment.
- **Fix**: when editing inside CDATA, keep the separator newline; re-run the XML well-formedness check immediately after each edit.

## 3. Complex Python via bash heredoc breaks on quotes

- **Symptom**: script with embedded quotes failed to parse/run from a heredoc.
- **Fix**: write the script to a `.py` file with the file tool, then execute the file. Do not pipe complex quoted code through a heredoc.

## 4. Sandbox intercepts localhost curl with a gateway x-api-key error

- **Symptom**: `curl http://localhost/...` returned an unrelated API-key gateway error.
- **Fix**: probe localhost with Node's built-in `http` module against `127.0.0.1` directly. Avoid curl for local health checks in restricted environments.

## 5. jsdom XHTML mode rejects `&` inside innerHTML as "undefined entity"

- **Symptom**: direct-call test harness passed all cases, but the DOM-rendering path failed each with `1:78: undefined entity`.
- **Mechanism**: setting `innerHTML` containing a raw `&` in an `application/xhtml+xml` document triggers strict entity parsing. This is a harness artifact, not an app bug in HTML mode.
- **Fix**: in the smoke test, invoke each test function directly and inspect its returned `html` string, bypassing the `innerHTML` write. Keep a separate check that the page opens in normal HTML mode.

## 6. PowerShell tool output swallowed in this environment

- **Symptom**: the PowerShell tool returned only a meaningless fixed string; invoking PowerShell from Bash was blocked by policy.
- **Fix**: use Python (e.g. `zipfile`) for packaging and file operations that would otherwise need PowerShell. Do not keep retrying the broken tool.

## 7. Edge headless screenshot viewport clamped to ~481px

- **Symptom**: a 390px-wide screenshot was cropped on the right and misread as a layout-overflow bug.
- **Fix**: verify narrow layouts using an iframe that constructs a real viewport, with `--allow-file-access-from-files`. Do not trust headless `--window-size` below the clamp.
