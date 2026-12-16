# VERIDOC Threat Model

## Scope

This is a lightweight threat-model summary for the current local Streamlit application. It is not a formal security assessment or penetration-test report.

## Assets to protect

- Uploaded source documents during temporary processing.
- Extracted text, candidate field values, metadata, and evidence findings.
- Local SQLite case-history database and backups.
- Downloaded PDF reports.
- Optional Google GenAI API credentials.
- Integrity and provenance information such as SHA-256 fingerprints.

## Trust boundaries

1. **Browser to local application:** uploaded files enter the Streamlit process and are written to a temporary path.
2. **Application to local storage:** successful structured results are persisted in SQLite on the host machine.
3. **Application to hosted AI:** when enabled, minimized evidence summaries leave the local environment for the configured Google GenAI service.
4. **Application to exported report:** selected findings and summary information are packaged into a downloadable PDF.

## Representative risks and current mitigations

| Risk | Current mitigation or guidance | Residual concern |
| --- | --- | --- |
| Accidental source-file retention | Dashboard removes temporary uploads after processing; original bytes are not stored in case history | Temporary-file cleanup and host-level backups remain environment concerns |
| Sensitive analysis data exposure | Database and local runtime data are ignored by Git; privacy guidance advises access controls | SQLite data is not an encrypted vault |
| API-key disclosure | `.env` is ignored and `.env.example` contains only placeholders | Users can still expose keys through logs or screenshots |
| Unintended hosted processing | AI review is optional and sends minimized evidence summaries | External processing still requires an explicit deployment decision |
| Misleading forensic conclusions | Findings and scores are framed as screening indicators | Users may still overinterpret automated results |
| Malicious or malformed inputs | Ingestion validation and isolated analysis stages | Parser vulnerabilities and resource-exhaustion risks require ongoing dependency maintenance |
| Report oversharing | Reports omit full extracted text and original bytes | Evidence details and filenames may still be sensitive |

## Out of scope / not guaranteed

- Multi-tenant isolation, role-based access control, or remote authentication.
- Encryption-at-rest for SQLite databases or generated reports.
- Malware scanning or sandboxing of uploaded files.
- Formal legal admissibility or forensic certification.
- A calibrated probability of fraud or a definitive authenticity verdict.
- Protection against a compromised host operating system or malicious local user.

## Safe deployment guidance

Run the application only in an environment appropriate for the sensitivity of the documents. Restrict filesystem access, keep dependencies updated, protect backups and reports, and leave hosted AI review disabled unless its data flow is approved. Use synthetic documents for development and demonstrations.
