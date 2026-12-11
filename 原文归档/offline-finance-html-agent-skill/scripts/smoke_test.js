#!/usr/bin/env node
/** Click every button in a single-file HTML app and report runtime effects. */

const fs = require("fs");
const path = require("path");

function loadJsdom() {
  const candidates = [
    process.env.JSDOM_PATH,
    "jsdom",
    "C:/Users/ASUS/.workbuddy/binaries/node/workspace/node_modules/jsdom",
  ].filter(Boolean);
  for (const candidate of candidates) {
    try {
      return require(candidate);
    } catch (_) {
      // try next candidate
    }
  }
  throw new Error("jsdom not found. Install it or set JSDOM_PATH.");
}

async function main() {
  const htmlPath = process.argv[2];
  if (!htmlPath) {
    console.error("Usage: node smoke_test.js <path-to-index.html>");
    process.exit(2);
  }

  const { JSDOM, VirtualConsole } = loadJsdom();
  const html = fs.readFileSync(path.resolve(htmlPath), "utf8");
  const runtimeErrors = [];
  const sideEffects = { alerts: 0, confirms: 0, prints: 0, downloads: 0, storageWrites: 0 };
  const virtualConsole = new VirtualConsole();
  virtualConsole.on("jsdomError", (error) => {
    if (!/Not implemented: navigation to another Document/i.test(error.message)) {
      runtimeErrors.push(error.message);
    }
  });

  const dom = new JSDOM(html, {
    runScripts: "dangerously",
    pretendToBeVisual: true,
    // Use a non-opaque origin so localStorage-backed actions are observable.
    // Verify actual file:// opening separately in a real browser.
    url: "https://offline-finance-agent.local/index.html",
    virtualConsole,
    beforeParse(window) {
      window.alert = () => { sideEffects.alerts += 1; };
      window.confirm = () => { sideEffects.confirms += 1; return true; };
      window.print = () => { sideEffects.prints += 1; };
      window.scrollTo = () => {};
      try {
        const originalSetItem = window.Storage.prototype.setItem;
        window.Storage.prototype.setItem = function (key, value) {
          sideEffects.storageWrites += 1;
          return originalSetItem.call(this, key, value);
        };
      } catch (_) {}
      try {
        window.URL.createObjectURL = () => { sideEffects.downloads += 1; return "blob:stub"; };
        window.URL.revokeObjectURL = () => {};
      } catch (_) {}
    },
  });

  const { document } = dom.window;
  const buttons = Array.from(document.querySelectorAll("button"));
  const results = [];

  for (const button of buttons) {
    const label = (button.textContent || button.id || button.className || "button").trim().slice(0, 80);
    const before = document.documentElement.outerHTML.length;
    const beforeText = document.body ? (document.body.textContent || "").length : 0;
    const beforeSideEffects = JSON.stringify(sideEffects);
    let thrown = null;

    try {
      button.click();
    } catch (error) {
      thrown = error.stack || error.message;
      runtimeErrors.push(thrown);
    }

    await new Promise((resolve) => setTimeout(resolve, 30));

    const after = document.documentElement.outerHTML.length;
    const afterText = document.body ? (document.body.textContent || "").length : 0;
    const afterSideEffects = JSON.stringify(sideEffects);
    const domChanged = before !== after || beforeText !== afterText;
    const sideEffectChanged = beforeSideEffects !== afterSideEffects;
    results.push({
      label,
      id: button.id || null,
      domChanged,
      sideEffectChanged,
      passed: !thrown && (domChanged || sideEffectChanged),
      error: thrown,
    });
  }

  const failed = results.filter((item) => !item.passed);
  console.log(JSON.stringify({
    htmlPath: path.resolve(htmlPath),
    buttonCount: buttons.length,
    passedCount: results.length - failed.length,
    failedCount: failed.length,
    runtimeErrors,
    sideEffects,
    results,
  }, null, 2));

  dom.window.close();
  process.exit(failed.length || runtimeErrors.length ? 1 : 0);
}

main().catch((error) => {
  console.error(error.stack || error.message);
  process.exit(2);
});
