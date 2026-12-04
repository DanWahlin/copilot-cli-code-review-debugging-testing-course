---
name: quality-checklist
description: Review Shelfmark changes against the team's Python, error handling, and regression test standards.
---

# Quality checklist

Review the requested changes without editing them.

1. Check public Python functions for type hints.
2. Check that errors are reported rather than silently ignored.
3. Check that each bug fix has a regression test for the original symptom.
4. Report actionable findings with file locations and distinguish uncertainty
   from confirmed defects.

Never assume a test passed unless you ran it or saw its result.
