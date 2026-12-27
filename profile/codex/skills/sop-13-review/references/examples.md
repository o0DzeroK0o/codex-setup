# Worked examples · SOP 13

## CSV export used by payroll

**Request** — Review whether the new CSV column name breaks the payroll importer.

**Starting state** — A refactor changes a CSV header from employee_id to id. The export’s own column-count test still passes.

**Action** — Run the payroll importer on a generated two-row fixture from both revisions. Compare named-field resolution and accepted rows.

**Expected evidence** — If the importer rejects both rows, issue CHANGES_REQUIRED and identify the missing header. Accept only after the approved header is restored or a coordinated migration passes.

## Boundary case

The review found a reproducible breaking change. A complete review can receive PASS for its procedure while the patch disposition is CHANGES_REQUIRED. If no essential caller is available, mark the missing coverage.

## Skip this workflow

“Write a general essay about code quality.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.

## A passing check on an obsolete artifact

A CSV snapshot predates an exporter change. An updated test only counts columns. Generate a new file and run the payroll importer with the original employee identifier. If the importer cannot resolve it, report the breaking change even if the number of assertions is unchanged.
