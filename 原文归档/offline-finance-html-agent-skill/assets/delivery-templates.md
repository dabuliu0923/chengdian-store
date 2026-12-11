# Delivery Templates

## CHANGELOG.md

```markdown
# CHANGELOG — [Product Name]

## Technical Architecture

- Architecture: II (front-end + preloaded inline JSON)
- Runtime: double-click index.html; no server; no external network
- Data: inline business data, test data, and financing options

## V1.0 (YYYY-MM-DD)

- Initial release.
- Core features: data import, rolling forecast, alerts, financing suggestions.
- Embedded test module and user activity log.
```

## useractivity.log

```text
# Format: timestamp | user action | output summary | result | effect
2026-01-01 10:00:00 | Open application | Loaded sample data | PASS | 15 events initialized
2026-01-01 10:01:00 | Run forecast | 12 weeks rendered | PASS | Week 3 alert triggered
2026-01-01 10:02:00 | Run embedded test | Expected and actual values matched | PASS | All assertions passed
```

## start.bat

```bat
@echo off
cd /d "%~dp0"
start "" "index.html"
echo %date% %time% | Application started >> useractivity.log
```

## Packaging Checklist

- Required root files exist.
- `CHANGELOG.md` contains `V1.x` entries.
- `useractivity.log` is non-empty and uses the documented format.
- `index.html` has no external script or stylesheet dependencies.
- ZIP contains only deliverable files.
- Chinese filenames are UTF-8 and display correctly after extraction.
