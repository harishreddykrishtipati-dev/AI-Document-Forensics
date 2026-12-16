# Contributing to VERIDOC

Thanks for taking an interest in VERIDOC. Contributions should make document screening more reliable, explainable, privacy-conscious, or easier to maintain.

## Development setup

Use Python 3.10 or newer. From the repository root:

```bash
python -m venv .venv
```

Activate the environment, then install the development dependencies:

```bash
pip install -r requirements-dev.txt
```

Tesseract OCR is an external system dependency. Install it separately and make sure `tesseract --version` works before testing OCR against scanned documents. Most unit and integration tests use synthetic inputs and do not require a local OCR installation.

## Before opening a pull request

Run the complete test suite:

```bash
python -m pytest -q
```

For dashboard changes, also launch the application and check the affected workflow:

```bash
streamlit run app.py
```

GitHub Actions runs the automated suite on Python 3.10 and 3.12. A passing local run is useful, but the CI result should also be checked before merging.

## Engineering guidelines

- Keep forensic checks independent where practical so one unavailable analysis stage does not discard other findings.
- Prefer explicit evidence with a source, explanation, and limitation over unsupported authenticity claims.
- Treat unusual formatting, metadata, visual differences, and ELA output as review indicators—not proof of manipulation.
- Keep risk scoring deterministic and explainable. Do not describe the heuristic score as a probability.
- Keep optional AI review optional. Do not send original documents or extracted personal field values to hosted AI services.
- Preserve privacy boundaries: do not persist original uploads by default, and do not add sensitive metadata such as GPS EXIF fields to routine analysis.
- Add synthetic fixtures for new parsing and analysis behavior. Avoid committing real identity documents, invoices, certificates, API keys, database files, or other private material.
- Update the relevant documentation when changing user-visible behavior, setup steps, report contents, or analysis limitations.

## Pull request checklist

- [ ] The change has a focused purpose and a clear description.
- [ ] Relevant tests have been added or updated.
- [ ] `python -m pytest -q` passes.
- [ ] Documentation reflects any user-visible changes.
- [ ] No secrets, private documents, generated databases, or temporary artifacts are included.
- [ ] Forensic claims are appropriately qualified and do not present screening clues as proof of authenticity or tampering.

Thank you for helping keep VERIDOC useful, transparent, and responsible.
