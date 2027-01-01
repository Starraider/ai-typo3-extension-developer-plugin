# TYPO3 security audit

This skill performs a security audit of a TYPO3 v13 or v14 extension or sitepackage. It combines source code review with tests in local DDEV to identify security vulnerabilities and explain how to fix them.

## What this skill solves

The [security audit](SKILL.md) checks for vulnerabilities that could let users read restricted records, change data without permission or run untrusted JavaScript in another user’s browser. It also looks for signs of malware, including unexplained background connections and emails that expose credentials or other sensitive data. The private Markdown report ranks confirmed findings by severity, identifies the affected code and gives step-by-step instructions for fixing each issue and verifying the fix in DDEV.

## Use when

- Reviewing an extension before release or checking a sitepackage after changing templates, browser code or permissions.
- Checking for signs of malware, unexplained background connections or email that exposes sensitive information.
- Requesting security findings with file locations, priority, remediation and regression checks.

The agent reviews source first, then [runs relevant tests](references/runtime.md) inside the existing local DDEV web service. These can include PHPUnit unit and functional tests, JavaScript tests and HTTP checks against the local DDEV server. Live sites, staging servers and all other external test targets are excluded.

## Expected outputs

The [report](templates/report.md) defaults to `typo3-security-audit-<key>-YYYY-MM-DD.md` in the project root containing `.ddev/`. Specify a folder or an exact Markdown filename to change the destination. The skill creates missing folders and preserves existing reports. Use a private path inside the project, outside the document root and any other served directories. Keep reports out of public repositories and release archives.

A refused or unverified environment produces no report. The report lists each check, its expected and observed behavior, and reasons for skipped or inconclusive tests. Advisory checks depend on available local data and cannot establish that every dependency is current.

Every confirmed finding includes a step-by-step fix guide, verification criteria and a safe fallback. The report distinguishes changes you control from fixes that require a vendor or TYPO3 Core update.

The [malware review](references/review.md) covers scheduled jobs, server and browser connections, JavaScript bundles, recipient selection and sensitive data in email. The agent avoids executing suspect code. Local tests with mocks can verify expected behavior without contacting external systems.

The report includes a [private email draft](templates/security-email.md) addressed only to `security@typo3.org` in two cases.

- **In-house releases published in TER** qualify for every confirmed security vulnerability, including Low and Medium findings. The draft asks the team to verify affected versions, prevent downloads of vulnerable releases and coordinate a fix. Issues confined to unpublished changes are excluded.
- **Third-party extensions, third-party sitepackages and TYPO3 Core extensions** qualify for confirmed High or Critical vulnerabilities.

The skill never sends a disclosure or changes TER. If ownership or publication is unclear, the agent asks for clarification. The [TYPO3 Security Team's guidance](https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/Security/SecurityTeam/Index.html) recommends private reporting and coordinated releases, including for your own extensions.

## Context requirements

- Identify one package by extension key, Composer name or project-relative path. Supply a trusted local development checkout with an already running DDEV web service and local engine. The client must be able to run shell commands, pass stdin and write the requested report through DDEV.
- The [launcher](scripts/ddev-audit.py) uses Python 3.9+ on the host and at `/usr/bin/python3` in the web service. DDEV must support JSON describe, raw exec and hook skipping. The [worker](scripts/web.py) checks DDEV identity and rejects explicit non-development TYPO3 contexts. Environment variables cannot prove that a mount is safe. Use a known development copy only.
- Make lockfiles, build manifests and any relevant advisory snapshots or audit JSON available inside that project. The skill makes no registry requests and starts no extra container.
- Tests use installed PHPUnit, Node.js, Vitest or Jest where available. Functional tests need isolated local fixtures. The web check uses a read-only route on the web service's loopback port 80. The helper does not isolate arbitrary application code from the network. The agent checks for external dependencies and skips unsafe paths.
- For in-house packages, provide the TER release history or identify the published versions if available. Local release records help distinguish published code from later changes.

## Installation

Install the plugin in a compatible Agent Skills client or copy this entire directory to `.agents/skills/typo3-security-audit/` in a trusted project or `~/.agents/skills/typo3-security-audit/` for personal Codex use. The portable entry point is [SKILL.md](SKILL.md). [Codex metadata](agents/openai.yaml) supplies the display name and suggested prompt. Reload the client and confirm the skill appears in its skill list.

## Example prompts

- "Use $typo3-security-audit for packages/acme_events in my local DDEV project. Run the relevant tests and check the local events page."
- "Review the security of our corporate_site sitepackage, including Fluid and the production bundles in this development copy. Save the Markdown report in reports/security/."
- "Audit acme/catalog in DDEV. Use the local advisory JSON in reviews/ and save the report as reviews/catalog.md."
- "We published events in TER. Check the Scheduler jobs, background requests and notification emails in our DDEV copy. Include the Security Team draft if needed."

## Validation

From the plugin source checkout, run the New Skill validator, reference validator and offline helper tests.

```sh
~/.agents/skills/new-skill/scripts/validate-skill.sh skills/typo3-security-audit --strict-portable
skills-ref validate skills/typo3-security-audit
python3 -I skills/typo3-security-audit/evals/test_helpers.py
```

The helper tests use temporary synthetic files and mocked DDEV dispatch, test processes and HTTP responses. They do not perform an audit. For integration testing, use `evals/evals.json` from the source checkout with an authorized local DDEV fixture. Check scope, local server responses, test results, report location, JavaScript coverage and blocked-run behavior.

## Related skills

Use `typo3-extbase-plugin` for implementation and `typo3-ter-publication` for TER release preparation.

## License

CC BY 4.0, as licensed by the containing plugin.
