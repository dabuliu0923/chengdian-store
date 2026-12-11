# XLSX Parsing and file:// Compatibility

## XLSX Structure

An XLSX file is a ZIP archive. Parse these parts in order:

1. Read the ZIP central directory and locate entries by name.
2. Inflate `xl/sharedStrings.xml` if present.
3. Inflate `xl/workbook.xml` and relationship files to map sheet names to worksheet paths.
4. Inflate each `xl/worksheets/sheetN.xml`.
5. Parse rows and cells; resolve shared-string indexes and inline strings.
6. Convert Excel serial dates using the workbook date system.

## Header Detection

- Build candidate headers from the first 20 rows.
- Score each candidate by structured column matches such as customer, due date, amount, invoice number, aging bucket, and payment method.
- Choose the highest-scoring row.
- Reject title rows that contain business words but lack multiple structured columns.

## DEFLATE Compatibility

- `DecompressionStream('deflate-raw')` is not reliable in every `file://` browser context.
- Implement a synchronous pure-JavaScript raw DEFLATE inflater when zero-dependency `file://` support is required.
- Test the inflater against Node's `zlib.inflateRawSync` using multiple compressed samples.
- Check these common defects first:
  - decrementing a `const` loop variable;
  - incorrect distance-code extra-bits table;
  - off-by-one in length/distance repeat expansion;
  - output buffer growth;
  - truncated input and invalid block types.

## Error Visibility

- Show upload success, failure, skipped rows, and parsed event counts in the UI.
- Do not rely only on `console.log` or `alert`.
- Preserve source file name and source row number for each normalized event.

## Browser Test Boundary

- jsdom can validate parsing functions and button behavior but cannot fully simulate native file selection or downloads.
- Use a real browser automation pass for the final upload and `file://` smoke test.
