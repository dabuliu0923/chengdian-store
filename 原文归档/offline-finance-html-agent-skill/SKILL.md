---
name: offline-finance-html-agent-skill
description: This skill should be used when building, validating, or delivering offline single-file HTML financial agents such as cash-flow forecasting, budget analysis, and warning systems. It covers architecture II selection, inline data, browser-native XLSX parsing, file:// compatibility, forecasting logic, embedded tests, logging, and delivery packaging.
agent_created: true
---

# Offline Finance HTML Agent Skill

## Overview

Build portable financial agents as a single `index.html` with inline data and zero runtime dependencies. Use this skill when the user requires double-click execution, Excel import, rolling forecasts, alerts, financing suggestions, embedded tests, logs, or a distributable package.

## Workflow

### 1. Clarify Constraints and Select Architecture

- Choose architecture I, II, or III from data source, database need, authentication, synchronization, and portability requirements.
- Choose architecture II for small static datasets that must remain portable: inline JSON and business data into the HTML.
- Confirm accounting basis, source files, opening cash balance, forecast horizon, scenario coefficients, safety line, and alert rules.
- Do not fabricate policy clause numbers, approval permissions, or accounting treatments.

### 2. Design the Unified Data Model

- Normalize all business rows into events with `date`, `type`, `party`, `amount`, `probability`, `source`, and optional `scenario`.
- Split receivables into collection events by aging bucket.
- Split payables into payment events by due bucket.
- Preserve source row references for traceability.
- Make skipped rows and parse failures visible in the UI.

### 3. Implement Browser-Native XLSX Parsing

- Parse XLSX as ZIP: central directory, `sharedStrings.xml`, worksheet XML, cell coordinates, and cell types.
- Locate headers by scoring structured column matches, not by a single keyword.
- Map field aliases and filter title rows, total rows, blank rows, and non-business rows.
- Avoid a `DecompressionStream`-only path; include a pure JavaScript raw DEFLATE inflater or a verified fallback.
- Validate the inflater against `zlib.inflateRawSync` with multiple samples.

### 4. Implement Forecasting and Alerts

- Start the forecast from the week of the earliest business event, not from today.
- Apply probability precedence: event probability > party probability > default probability.
- Calculate weekly closing cash as opening cash + inflows - outflows.
- Apply scenario coefficients to inflows/outflows or probability-weighted values consistently.
- Trigger alerts when closing cash falls below the safety line.
- Calculate the funding gap and match eligible financing options.

### 5. Build Verifiable Interactions

- Bind every button to a real action.
- Give every action a visible effect: rendered rows, opened modal, updated state, downloaded file, print dialog, or explicit log message.
- Add an upload log area for success, failure, and skipped-row feedback.
- Provide settings, report export, and an embedded test module.

### 6. Test Before Delivery

- Unit-test known forecast outputs and alert thresholds.
- Load the page with jsdom and click every button; capture runtime errors and DOM or stub side effects.
- Test real file selection and `file://` opening in a real browser.
- Confirm the embedded test module reports pass/fail with expected values.

### 7. Package the Deliverable

- Place `index.html`, `CHANGELOG.md`, `useractivity.log`, and `start.bat` in the project root.
- Record versions as `V1.x` in `CHANGELOG.md`.
- Record timestamp, action, result, and effect in `useractivity.log`.
- Package only deliverable files; exclude `.workbuddy`, temporary scripts, and internal memory.
- Use UTF-8 for Chinese filenames and verify the archive listing.

## Non-Negotiable Rules

- Do not fabricate policy clauses or approval permissions.
- Do not silently swallow parse failures.
- Do not fix the forecast start to today.
- Do not let a default probability override an event probability.
- Do not deliver a button without verified behavior.
- Do not use external CDNs when `file://` execution is required.

## Resources

- `scripts/validate_delivery.py`: validate required files, inline assets, logs, and optional ZIP contents.
- `scripts/smoke_test.js`: load the HTML with jsdom, click all buttons, and report runtime errors or missing effects.
- `references/xlsx-file-protocol.md`: XLSX parsing and `file://` compatibility pitfalls.
- `references/finance-modeling.md`: cash-flow event model, formulas, scenarios, and test cases.
- `assets/delivery-templates.md`: templates for `CHANGELOG.md`, `useractivity.log`, and `start.bat`.
