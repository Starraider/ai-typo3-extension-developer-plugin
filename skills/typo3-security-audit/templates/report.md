# TYPO3 security audit — <extension key>

## Summary

<UTC date, package and version, project-relative path, TYPO3 version, scope and overall coverage. Summarize the source review, tests actually run inside local DDEV and most important action.>

| Critical | High | Medium | Low | Total confirmed |
| --- | --- | --- | --- | --- |
| <count> | <count> | <count> | <count> | <count> |

## Scope and coverage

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

## DDEV test results

<Identify local test isolation, synthetic fixtures, mocks and cleanup. If no tests ran, state source review only and explain each blocker.>

| Test or local route | Expected behavior | Observed result and exit or HTTP status | Outcome and limitations |
| --- | --- | --- | --- |
| <redacted command or route and related finding ID> | <assertion> | <counts, response or setup error> | <passed, failed, inconclusive or skipped with reason> |

## Confirmed findings

<Repeat the finding and its full remediation guide together in priority order. If no findings were confirmed, state that within scope and omit the example block.>

### F-01 — <short title>

- **Severity and confidence** — <rating, rationale, prerequisites and affected roles>
- **Evidence** — <project-relative file and line references, expected and actual behavior>
- **Impact** — <affected data or operation and bounds>
- **Verification** — <controls rechecked, counterevidence and conclusion>
- **Origin** — <component responsible for the defect, authorship and evidence>

#### How to fix F-01

<Explain the root cause and the protection the fix must restore. Describe proposed steps only.>

1. **Prepare** — <affected versions, files and prerequisites, immediate containment and trade-offs>
2. **Implement** — <ordered edits to specific functions, templates or settings and a safe corrected example where useful. Separate upstream fixes from supported local upgrades or mitigations.>
3. **Integrate** — <dependent configuration, migrations, asset rebuilds and cache handling where relevant>
4. **Verify in DDEV** — <synthetic fixtures, permitted behavior that must still work, protected behavior that must be prevented and exact expected outcomes>
5. **Recover safely** — <fallback steps that maintain protection if verification fails>

## JavaScript

<Source and delivered assets, registrations, inline and third-party code, browser controls reviewed, related finding IDs and gaps.>

## Malware and outbound communications

<Summarize background execution and file integrity checks. Report network and email results separately, even if neither was found. Distinguish source evidence and observed behavior with local mocks or mail capture. Neither establishes historical delivery to an external system.>

| Trigger and file reference | Channel and redacted destination | Data categories | Expected purpose and authorization | Assessment and finding ID if confirmed |
| --- | --- | --- | --- | --- |
| <entry point and location> | <network or email, recipient role or masked host> | <categories only> | <evidence> | <authorized, unresolved or confirmed unsafe> |

<Include immediate protective recommendations for credible indicators. Keep unconfirmed suspicions outside finding totals and disclosure drafts.>

## Dependencies and advisories

<Package and ecosystem, locked version, usage, advisory source and date, applicable IDs, fixed version, related finding IDs or unavailable checks.>

## Open questions and limitations

<Unconfirmed concerns, excluded surfaces, incomplete checks, reasons and evidence needed. Keep these out of the totals.>

## Recommended next steps

<Prioritized fixes by finding ID, optional hardening, verification plan and any private reporting or release coordination advice.>

<Append the completed security-email.md section for confirmed vulnerabilities affecting in-house TER releases at any severity, or confirmed High or Critical third-party or Core findings. Otherwise remove this instruction.>
