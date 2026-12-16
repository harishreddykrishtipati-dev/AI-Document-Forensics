# VERIDOC Release Checklist

Use this checklist when preparing a tagged release. A checklist item should only be marked complete after it has actually been verified.

## Code and tests

- [ ] Confirm the intended commit is on `main`.
- [ ] Run `python -m pytest -q` locally.
- [ ] Confirm GitHub Actions passes on Python 3.10 and 3.12.
- [ ] Review dependency changes and relevant security advisories.
- [ ] Confirm the dashboard starts in a clean environment.
- [ ] Test a selectable-text PDF.
- [ ] Test a scanned document with Tesseract installed.
- [ ] Exercise case save, reopen, report export, and deletion.

## Documentation

- [ ] README capabilities and limitations match the code.
- [ ] Setup instructions match the supported environment.
- [ ] Privacy and optional AI data flow are described accurately.
- [ ] Report contents and exclusions are documented.
- [ ] Known limitations and external dependencies are visible.
- [ ] Release notes summarize user-visible changes.

## Repository hygiene

- [ ] No API keys, `.env`, private documents, local databases, or generated reports are included.
- [ ] No temporary files or local environment directories are included.
- [ ] License and attribution are present.
- [ ] Open issues and pull requests have been reviewed.

## Release publication

- [ ] Choose a version tag consistent with the project's versioning policy.
- [ ] Create release notes from the changes since the previous release.
- [ ] Link the source commit and CI run.
- [ ] Do not claim manual platform verification unless it was performed.
- [ ] After publishing, verify the release page and downloadable source archives.

A release is a published snapshot, not a substitute for the validation steps above.
