# Security Policy

## Supported version

Security fixes are prepared for the latest code on the `main` branch. This is a research and screening application, not a hardened multi-user document-management service.

## Reporting a vulnerability

Please do not publish exploitable details, private documents, API keys, database files, or proof-of-concept samples containing real personal information in a public issue.

If GitHub private vulnerability reporting is enabled for this repository, use it. Otherwise, contact the repository maintainer through the GitHub profile and request a private channel before sharing technical details. Include the affected component, impact, reproduction steps using synthetic data, and any suggested mitigation.

Please allow reasonable time for investigation and a fix before public disclosure.

## Security boundaries

- Never commit `.env`, API keys, real identity documents, invoices, certificates, or local SQLite databases.
- Use synthetic fixtures when reporting parsing or analysis problems.
- Treat local case-history databases and exported reports as sensitive because they may contain document-derived information.
- Do not interpret forensic indicators or risk scores as proof of tampering or authenticity.

Thank you for helping keep VERIDOC and its users safe.
