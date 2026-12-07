# PDF visual specification (from the supplied QA Reporting Templates)

Read layout.json for fixed titles, KPI labels, process steps and evidence-table column order. The renderer uses this schema for A4 portrait visual pages with navy headings, light blue KPI cards, teal bars, linked flow boxes, alternating table rows, decision block and a page footer. Every report starts a new page. Long evidence tables continue onto additional pages with repeating headers rather than being clipped.

## Build the report_data.json input

Create this JSON in the actual run output directory from the canonical evidence model (never copy sample values to real reports). Use metadata strings project, release, build, run_id, environment, report_date and state (DRAFT or VERIFIED EVIDENCE). Use NOT AVAILABLE for missing metadata. Metadata values max 150 characters; preserve full metadata in the manifest. reports is an object keyed by two-digit report ID (01 through 09 for the full pack). Each entry contains:
- kpis: precisely three display values, in layout.json order. Strings for percentages, units, ratios or unknowns.
- metrics: array of objects with label (max 80 characters) and value (nonnegative measured number, or null if unknown). No invented measurements. Use homogeneous units for each chart. Empty array if no measurements. Summarize long metric lists with traceable groupings.
- unit: optional display suffix, e.g. "%" or " ms".
- scale_max: optional positive numeric maximum, e.g. 100 for percent, 25 for an approved 1-5 likelihood x impact score. If omitted, renderer scales to largest observed value (minimum 1). Null values do not draw bars.
- rows: list of rows, each a list with the exact number of columns in layout.json. Values are plain strings or finite numbers. Include meaningful rows or use [] if no evidence. Do not misrepresent unknown as 0. Preserve full details in the Markdown/CSV companion; include source IDs in the relevant table cells if helpful.
- decision: concise interpretation, limitations, unresolved issues and approval/recommendation as appropriate.
- evidence: list source IDs as human-readable text, e.g. "E001 (JUnit), E007 (requirements); full details in manifest"; when missing state NOT AVAILABLE. Never use fake sources.

## Nine-report mappings

| ID | KPI strip | Metric bars | Evidence table | Decision |
|---|---|---|---|---|
| 01 TSR | Planned, Passed, Pass rate | Passed, Failed, Blocked, Skipped (if any), Not run | Exit criteria, target, actual, status | Release recommendation and unmet/unknown gates |
| 02 RTM | Requirements, Mapped, Coverage | Test count per requirement/feature | Requirement ID/feature, test IDs, planned, pass/fail/block/pending | Mapping vs verified coverage; gaps |
| 03 Defects | Raised, Closed, Open | Open severity distribution | Defect ID, severity, issue, status/owner | Blockers and disposition |
| 04 Execution | Executed, Blocked, Pending | Passed by suite/layer | Suite, planned, pass, fail, blocked, pending | Completion, pass rate, exclusions and baseline/rerun differences |
| 05 UAT | UAT scenarios, Accepted, Pending | Acceptance outcomes | Workflow, result, approver/status | Actual decision or PENDING; unsigned signature/date blanks when needed |
| 06 Release notes | Version, Changes, Known defects | Change counts by type | Type, change, reference | Draft/approval state and recorded deployment/rollback constraints |
| 07 Coverage | Automated/eligible, Line coverage, Branch coverage | Automation % by layer and measured line/branch % | Layer, planned eligible, automated, automation % | Denominators, exclusions and instrumentation provenance |
| 08 Risks | Risks, High risks, Ownerless | Approved numeric risk score per risk | Risk, L x I, mitigation, owner | Outstanding risk and authorization; define actual scoring scale/cutoff |
| 09 Performance | Peak users, p95 at peak, Error rate | p95 by tested load | Users, p95 ms, requests/s, error rate, approved SLA row if supplied | Observed SLA verdict and scope limitations |

For report 02 and 04, explain pending (not run and skipped, if applicable) in the decision and in companion export; never silently count skipped as a pass. Report 07 uses eligible planned cases for automation denominator; if the supplied project has approved alternative definitions, disclose them. Line coverage label must describe the actual measured line/statement metric; do not substitute test count. Report 08 must not assume the sample scoring scale. Report 09 must not normalize dissimilar workload runs. Missing specialized tests = NOT TESTED.

The chart is a visual snapshot, not a substitute for the full evidence, provenance, per-case records or audit table. Process flow is a generic workflow illustration, not proof that steps were executed.

## Render command

From repository root (with the same Python environment as your existing project, and ReportLab available):
```shell
python skills/qa-release-reporting/render_reports.py --input "<run-output>/report_data.json" --output-dir "<run-output>/pdf"
```
For a subset, pass --reports 01 04 etc and provide exactly those IDs in the input. Do not use --allow-sample for real release reports. The output folder must not already contain generated PDF names, to preserve prior results. If ReportLab is missing, ask for permission before installation, or use an authorized equivalent renderer and verify the real PDF; otherwise report PDF generation blocked.

The input example and preview in examples/ contain SAMPLE DATA only. They are intentionally isolated from live reporting, and the script refuses sample input unless explicitly given --allow-sample.
