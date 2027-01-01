## Detailed coverage appendix

<Include only on explicit request. Document every check, including passes, with its purpose, evidence and result. Explain gaps. Refer to finding IDs instead of duplicating fixes.>

### Scope and coverage

<Package origin (in-house, third-party, TYPO3 Core or unresolved), supporting evidence, local modifications, roles, protected data, active features, assumptions, checks performed and source revision if known.>

<For in-house packages record TER publication status, extension key, release evidence, affected and unaffected versions, outstanding uncertainties and the disclosure decision.>

| Area | Status | Evidence and limitations |
| --- | --- | --- |
| PHP, Extbase and access control | <status> | <files and controls> |
| Data, files and integrations | <status> | <files and controls> |
| Fluid, TypoScript, site configuration and caches | <status> | <files and controls> |
| JavaScript and browser behavior | <status> | <files and controls> |
| Malware and background execution | <status> | <registrations, triggers and integrity evidence> |
| Outbound connections | <status> | <server and browser paths> |
| Outbound email | <status> | <mail paths and recipient controls> |
| Dependencies | <status> | <locks and advisory coverage> |

### DDEV test results

<Identify local test isolation, synthetic fixtures, mocks and cleanup. If no tests ran, state source review only and explain each blocker.>

| Test or local route | Expected behavior | Observed result and exit or HTTP status | Outcome and limitations |
| --- | --- | --- | --- |
| <redacted command or route and related finding ID> | <assertion> | <counts, response or setup error> | <passed, failed, inconclusive or skipped with reason> |

### JavaScript

<Source and delivered assets, registrations, inline and third-party code, browser controls reviewed, related finding IDs and gaps.>

### Malware and outbound communications

<Summarize background execution and file integrity checks. Report network and email results separately, even if neither was found. Distinguish source evidence and observed behavior with local mocks or mail capture. Neither establishes historical delivery to an external system.>

| Trigger and file reference | Channel and redacted destination | Data categories | Expected purpose and authorization | Assessment and finding ID if confirmed |
| --- | --- | --- | --- | --- |
| <entry point and location> | <network or email, recipient role or masked host> | <categories only> | <evidence> | <authorized, unresolved or confirmed unsafe> |

<Include immediate protective recommendations for credible indicators. Keep unconfirmed suspicions outside finding totals and disclosure drafts.>

### Dependencies and advisories

<Package and ecosystem, locked version, usage, advisory source and date, applicable IDs, fixed version, related finding IDs or unavailable checks.>
