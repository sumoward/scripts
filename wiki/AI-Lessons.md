# AI Lessons Learned — Vocollect A500 Log Cleaner (scripts)

This page captures what I learned while building, modernizing, and testing **scripts** with AI coding tools.

## Key Takeaways

- Reviewing failure modes with AI surfaced two important file-safety guards: rejecting output paths that alias the input log, and preserving the cleaned log if ZIP publication fails.
- Keeping the script dependency-free on Python 3.10+ makes it easy to drop onto any machine when troubleshooting warehouse logs.
- Automated tests against representative fixed-width log lines protect against regressions in noise-stripping rules.

## Workflow Notes

- I keep verification automated (unit tests, linters, or offline checks) so AI-assisted changes are validated objectively rather than by eye.
- I review security-sensitive paths—credentials, proxy headers, serialization, and file I/O—explicitly before publishing a repository.
