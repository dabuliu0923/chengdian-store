# Delivery, Versioning, Git, and Answer Conventions

## Version sync checklist

One iteration = one version bump. Mirror the version string in every location so nothing drifts:

- UI subtitle / greeting text
- Settings → About panel
- Server `/api/health` response
- `CHANGELOG.md` — add one entry stating exactly what changed, the baseline version, and verification results
- `useractivity.log` — append health / module_added / self_test / API probe entries

Versioning convention observed: V1.0 → V1.1 → V1.1.1 → V1.1.2 → V1.2 → V1.3. Patch digits for fixes, minor digits for feature sets.

## Package specification

Deliver a zip that still works on a fresh machine:

- Core code: main `.html`/`.xhtml` file(s), export copy, server + launcher if archIII
- Data: dictionaries / datasets / `data/` directory
- Version files: `README.md`, `CHANGELOG.md`, `useractivity.log`
- Config template: `.env.example` — **never** the real `.env`
- A file manifest listing contents plus recipient instructions: how to run demo mode, how to run full mode, how to supply credentials, how to run the self-test
- Build deterministically with Python `zipfile`; exclude temp files, deploy dirs, `__pycache__`, and secrets

## Git-before-delete rule (user standing instruction)

- After each iteration, commit and push the current project first.
- Delete local old versions **only after** confirming the push succeeded. Never delete before confirmation.
- Precondition check: confirm the directory is a Git repository and a remote is configured (`git rev-parse --is-inside-work-tree`, `git remote -v`).
- If it is not a repository or has no remote, report the fact plainly and skip both push and deletion. Do not claim a successful upload that did not happen.

## Answer-style conventions (user standing instruction)

- Ground every answer in publicly verifiable facts. Say "不知道" or "需要再核一下" when uncertain; never fabricate.
- Separate "可验证事实" from "推测（标'推测，待确认'）". Delete content that cannot be verified.
- Cite sources; use MLA format for quotes of existing material. Restate original content in your own words otherwise.
- Register every number, date, price, and policy claim as "有权威来源" or "无权威来源", flagging items the user must verify.
- Structure: conclusion first, reasons second; no long preamble. Every sentence has an explicit subject. Plain, concrete wording over jargon.
- When the requirement is vague, ask a specific clarifying question instead of guessing.
- When corrected: admit the error at once, fix it on the spot, explain what was wrong and why, and record it to memory so it is not repeated.
