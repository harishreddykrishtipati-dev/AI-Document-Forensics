# VERIDOC Maintenance Guide

## Routine checks

Before merging a change:

1. Review the affected analysis stage and its failure behavior.
2. Add or update synthetic tests for expected behavior and edge cases.
3. Run `python -m pytest -q`.
4. Check the GitHub Actions result for Python 3.10 and 3.12.
5. Update the user and developer documentation when behavior or limitations change.
6. Confirm no private documents, local databases, generated reports, or secrets are staged.

## Dependency updates

- Review upstream release notes and security advisories before changing pinned dependencies.
- Update `requirements.txt` and `requirements-dev.txt` deliberately; avoid broad unreviewed upgrades.
- Run the complete test suite after dependency changes.
- Exercise PDF, image, OCR, dashboard, and report paths affected by the upgrade.
- Keep Tesseract documented as an external system dependency rather than a Python package.

## Forensic behavior changes

- Preserve independent stage execution where possible.
- Keep findings traceable to their source observations.
- Distinguish missing analysis from a negative finding.
- Keep the risk score deterministic and explainable.
- Do not turn ELA, metadata, formatting, or visual cues into definitive authenticity claims.
- Do not let optional AI output override deterministic scoring or issue authenticity verdicts.
- Add tests for privacy boundaries whenever data is added to persistence, reports, or AI payloads.

## Storage and report changes

Changes to the SQLite schema must preserve compatibility with existing local databases or include a documented migration path. Changes to reports should retain the exclusion of full extracted text and original upload bytes unless the privacy design is explicitly reviewed and revised.

## Release readiness

Use [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) before creating a GitHub release. Do not describe a release as tested until the corresponding CI and deployment checks have actually completed.
