---
name: single-file-app-workflow
description: This skill should be used when building a self-contained single-file HTML/HTM web application with all resources inlined and zero external dependencies, or when iterating such an app (add feature / fix bug / improve UX). It covers the full loop from requirement clarification, architecture selection (pure frontend vs inlined JSON vs Node proxy), implementation, runtime smoke testing, version/CHANGELOG discipline, packaging for distribution, and Git commit-before-delete hygiene. Trigger phrases include 单文件HTML, 零外部依赖, 做一个应用/仪表盘/工具页, 发给别人使用, 内置测试示例, 一键自测, 加功能/改bug/优化交互, 打包交付, 版本迭代. Especially relevant for Chinese-language users who want localStorage persistence, local preview before deploy, and fact-vs-guess separation in answers.
agent_created: true
---

# Single-File App Workflow

## Overview

A repeatable production line for one-file web apps: clarify before coding, pick the smallest architecture that works, implement with inlined resources, prove it with runtime smoke tests, record every iteration, and package it so it still works on someone else's machine. The workflow encodes hard-won lessons from a real 财经科研 assistant built from V1.0 through V1.3 — including a button-dead bug that only a runtime test could catch.

## Workflow Decision Tree

- **New app request** → start at Phase 0, do not write code first.
- **Iteration on existing app** (new feature / bug fix / UX tweak) → start at Phase 0 step 3 (confirm requirement), then Phase 2 → 5.
- **"Give me a local preview"** → Phase 2 + Phase 4 local path only; skip deploy until confirmation.
- **"Package it to send to others"** → Phase 4 packaging + Phase 5 Git hygiene.

## Core Workflow

### Phase 0 — Clarify before coding (mandatory)

1. Read and understand the full requirement. If any function logic is missing or ambiguous, ask a concrete question. Never fill gaps by assumption.
2. Suggest reasonable additions that improve product soundness or usability. If extra materials are needed, request them explicitly.
3. State back the understood scope: overall structure, proposed modules, how modules connect, and each module's technical approach. **Wait for user confirmation before building.**
4. If the user supplies no data, generate realistic sample data so features can be previewed.
5. Fix the data layer early: default to browser `localStorage` unless the user requires otherwise.
6. Preview locally first; deploy only after explicit confirmation.

Answer-style rules that apply throughout (from user convention):
- Every answer is grounded in publicly verifiable facts; say "不知道 / 需要再核一下" instead of guessing.
- Separate "可验证事实" from "推测（待确认）"; delete anything unverifiable.
- Lead with the conclusion, then reasons; every sentence has an explicit subject.
- Original rephrasing only; quote with MLA citation when citing existing material.

### Phase 1 — Select architecture (keep it small)

Choose the smallest tier that satisfies the requirement. Detail in `references/architecture-and-implementation.md`.

| Tier | When | Shape |
|------|------|-------|
| archI 纯前端 | all logic local, no secret, no DB | one HTML file, inline CSS/JS, localStorage |
| archII 内联JSON | local but needs a bundled dataset | archI + inlined JSON data |
| archIII 代理 | needs remote DB / API key that must not appear in frontend | frontend SPA + Node built-in-module proxy |

For archIII: keep credentials in `.env` (never in the shipped package), allow SELECT-only SQL behind a whitelist, and auto-increment the port with the chosen port written to a `proxy.port` file.

### Phase 2 — Implement (single-file discipline)

- Inline every resource. One `.html` (or `.xhtml`) file must run from `file://` with no network.
- For XHTML, wrap inline scripts in `//<![CDATA[ ... //]]>` so the document stays XML well-formed; verify with an XML parser.
- Build a generic `el(tag, attrs, html)` helper that accepts **both** a string class name and an attribute object — normalize the input type before iterating. (See pitfalls reference.)
- Add an embedded test module with numbered cases (TC1…) and a one-click "run all". Make `runOne` return a Promise and `runAll` chain them sequentially to avoid concurrent overwrites of the same output node.
- Expose a small `window.__selfTest` hook for automated smoke tests.
- Keep data in `localStorage`; embed realistic sample data for offline preview.

### Phase 3 — Prove it (runtime smoke test, not just syntax)

Syntax checks and XML validation do **not** catch init-time runtime errors. Always:
1. Run `node --check` on any JS/server file and an XML well-formedness parse on XHTML.
2. Execute the page in jsdom with `runScripts` and capture `jsdomError`/`error`. Stub `fetch`, `apiPost`, `checkHealth` before init.
3. Call each test case's function directly (bypass DOM `innerHTML` when jsdom's XHTML mode rejects `&` entities) and assert `pass === true`.
4. For the backend, start the server and probe `/api/health`, plus each API route with a real request.
5. Record results into `useractivity.log` and note any exception.

Only claim "works for others" after all of the above pass.

### Phase 4 — Version, document, package

Per iteration, mirror the version number in every place: greeting/UI, settings/about, server `/api/health`, CHANGELOG, and the usage log. Add one CHANGELOG entry stating exactly what changed.

Package contents: core code, dictionaries/data, `CHANGELOG.md`, `useractivity.log`, `.env.example` (never real `.env`), and a file manifest with recipient instructions. Use Python `zipfile` for deterministic packing. Details in `references/delivery-and-git.md`.

### Phase 5 — Git, then delete old versions

- Commit and push **first**. Delete local old versions **only after push is confirmed**. Never delete before confirmation.
- Verify the directory is actually a Git repository (`git rev-parse --is-inside-work-tree`) and a remote exists before planning a push. If not a repo, report the fact and skip deletion — do not fabricate a successful push.

## Resources

- `references/pitfalls.md` — six documented runtime/tooling pitfalls with root causes and fixes.
- `references/architecture-and-implementation.md` — architecture tiers, single-file patterns, test-module design.
- `references/delivery-and-git.md` — version sync checklist, packaging spec, Git-before-delete rule, answer-style conventions.
