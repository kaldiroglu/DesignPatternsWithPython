"""Exporting a report: the same report as CSV, HTML or Markdown, checked first and audited last.

`domain` holds the report, the users, the audit log and the sample data. `copies`,
`switching` and `base_class` are the three designs without the pattern, one module per
stage. `solution` is the pattern: `ReportExporter`, whose `export` is the template method.
"""
