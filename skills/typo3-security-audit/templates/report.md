# TYPO3 security audit — <extension key>

## Summary

<UTC date, package and version, TYPO3 version, scope and most important action. Briefly state whether DDEV tests ran.>

| Critical | High | Medium | Low | Total confirmed |
| --- | --- | --- | --- | --- |
| <count> | <count> | <count> | <count> | <count> |

**Checks passed** — <One or two sentences grouping successful checks by area. Include reliable totals if available. Omit individual tests, commands and inventories. If nothing passed, say so.>

**Limitations** — <Briefly identify significant gaps, skipped or inconclusive checks and unresolved risks. Omit this line if none.>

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

<Include private disclosure or release coordination advice when relevant. Append the Security Team draft only for qualifying findings.>

<Only if the user explicitly requested a detailed report, append detailed-coverage.md. Otherwise omit the appendix entirely.>
