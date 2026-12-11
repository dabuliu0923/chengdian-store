---
name: single-file-offline-analytics-agent
description: This skill should be used when designing, building, debugging, validating, or packaging a zero-dependency single-file HTML analytics assistant with inline data, localStorage persistence, charts, rule-based AI interaction, audit logging, and offline delivery. Trigger phrases include 单文件HTML智能体、离线经营分析看板、预加载JSON、localStorage版本迁移、CDN内联、Tab切换Bug、财务盈利分析助理、物流大客户盈利分析、测试示例模块、离线交付打包.
agent_created: true
---

# 单文件离线分析智能体构建技能

## Purpose

Build and maintain a portable analytics assistant that runs from one HTML file, works offline, uses inline demo data, and keeps all final business decisions with human users. Apply this skill to management accounting, profitability analysis, risk alerting, and similar scenario-driven dashboards.

## When to Use

Use this skill when a request involves any of the following:

- A single-file HTML application with no backend and no CDN dependency.
- Inline JSON data, localStorage persistence, or version-based cache migration.
- Chart dashboards with multiple tabs, drill-down views, or rule-based natural language commands.
- Business analysis logic such as cost allocation, profitability calculation, attribution, alert thresholds, or What-if simulation.
- Debugging blank tabs, stale cached data, broken offline mode, or failing dependency inlining.
- Packaging a project into a distributable folder or ZIP with version logs and activity logs.

## Core Workflow

### 1. Resolve architecture conflicts before writing code

Confirm four facts: data volume, network requirement, sharing model, and credential sensitivity.

Select the architecture as follows:

- Local-only functions with no external data: pure frontend.
- Static dataset that must remain portable: frontend with inline JSON.
- Large dataset, text database, or server-side credentials: frontend with a server proxy; credentials remain only on the server.

Explicitly reject combinations that require a remote database and frontend plaintext credentials while also claiming double-click offline operation. State which functions degrade when offline.

### 2. Define the data model and human-AI boundary

Define entities for master data, transactions, cost items, rules or contracts, configuration, and activity logs. Generate demo data with a repeatable script and cover normal, high-value, low-value, loss-making, and anomalous cases.

Mark anomalies instead of deleting them. List every decision that remains with a human, especially pricing, contract changes, allocation drivers, root-cause confirmation, customer rating, and final report release.

Load `references/finance-analytics-patterns.md` when the project involves cost, profit, pricing, or variance logic.

### 3. Separate build sources from the final artifact

Maintain source files for styles, HTML structure, data generation, business logic, initialization, dependency inlining, and packaging. Assemble them into one final HTML file through a deterministic build script.

Never apply fixes only to the generated HTML. A later rebuild will overwrite them.

### 4. Implement defensive rendering

Include explicit tab-pane visibility rules. Bind navigation events, then call the matching render function inside an exception boundary. Each module must show a readable degraded-state message rather than a blank area when its own rendering fails.

Initialize charts only after their containers exist and have non-zero height. Keep chart options separate from data transformation logic.

### 5. Implement business logic with traceability

Keep direct cost, indirect cost, contract benchmark, allocation basis, variance, and result fields visible in the calculation trail. Every allocation must show its driver and formula. Every attribution conclusion must point to the underlying amount or record.

For What-if simulation, retain baseline, scenario, difference, and利润率 change. Do not phrase simulated results as final pricing or contract decisions.

### 6. Add versioning, logging, and configuration safety

Store a schema version in localStorage. On version change, migrate or reset explicitly; never pass old structures into new algorithms. Persist thresholds, user settings, report history, and activity logs.

Distinguish browser-stored logs from project-root log files. Under `file://`, do not claim that the browser can overwrite arbitrary local files.

Never hardcode real API keys or database credentials. Treat browser-stored keys as convenience configuration, not secure storage.

### 7. Build the test module into the application

The test example must be a page inside the app, not a separate deliverable. Include built-in test data, a one-click run control, visible processing steps, expected output, and a human review checkbox. Show key findings and result provenance rather than relying on fake loading animation.

### 8. Validate before delivery

Run static checks first, then verify in a real browser. Static checks only prove that resources exist; they do not prove that interactions work.

Execute:

```bash
python scripts/validate_single_file_html.py <path-to-index.html>
```

Then manually verify every tab, button, dialog, chart, export, threshold change, conversation command, and test-module run. Test stale localStorage, empty data, anomalous data, and unavailable external services.

Package only after both static and browser checks pass. Keep required file names unchanged.

## Mandatory Failure Checks

- Blank tab after a click: check CSS visibility, container IDs, and render exceptions.
- Content lost after upgrade: check localStorage version, missing fields, and migration logic.
- Chart invisible: check dependency integrity, initialization order, and container height.
- Offline failure: check for residual CDN URLs and truncated inline dependencies.
- Dependency download too small: verify byte size, file head and tail, and global object before inlining.
- Fix disappears after rebuild: move the fix from the output artifact into build sources.
- Unsupported production claim: separate demo verification from real business verification.

## Resources

- `references/development-checklist.md` — detailed architecture, implementation, debugging, and delivery checklist.
- `references/finance-analytics-patterns.md` — reusable management accounting logic and attribution patterns.
- `scripts/validate_single_file_html.py` — static validator for single-file HTML artifacts.
- `assets/delivery-checklist-template.md` — reusable handover checklist template.
