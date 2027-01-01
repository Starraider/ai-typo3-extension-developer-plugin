# TYPO3 Ponytail

Keep TYPO3 v13 and v14 extension development concise, idiomatic, and fast by reusing Core APIs, built-in Fluid ViewHelpers, and installed packages instead of reinventing the wheel.

## What this skill solves

AI-assisted extension development often over-engineers simple features: creating full Extbase stacks for read-only output, writing custom Fluid ViewHelpers for formatting already in `f:*`, adding redundant `ext_tables.sql` columns, or installing new Composer packages for tasks TYPO3 Core already handles. This skill applies a TYPO3-specific simplicity decision ladder before writing code, adapted from Dietrich Gebert's [Ponytail](https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail/SKILL.md) skill, without compromising security, escaping, validation, cacheability, or accessibility.

## Use when

- Designing or implementing a new TYPO3 v13 or v14 extension feature and wanting the smallest complete solution.
- Choosing between plain TCA + DataProcessors / Content Blocks and a full Extbase plugin.
- Checking whether a built-in Fluid ViewHelper (`f:*`, `core:*`, `be:*`) or Core API replaces custom PHP code.
- Simplifying or reviewing over-engineered extension code in `lite`, `full` (default), or `ultra` mode.

Do not use it for dedicated security and malware audits, TER release preparation, or standalone extension documentation manuals; use the related skills below instead.

## Expected outputs

- The smallest complete implementation or recommendation grounded in the earliest working rung of the TYPO3 Decision Ladder.
- Reused built-in ViewHelpers, Core APIs, DataProcessors, PHP attributes, or already-installed Composer packages (with version-accurate TYPO3 v13/v14 guidance).
- Inline `// shortcut: <limit>, <when to upgrade>` annotations for any deliberate, bounded simplification.
- A concise **Ponytail summary** listing what was reused, what complexity was skipped, and what was left unchecked or carries residual risk.

## Context requirements

- A TYPO3 v13 or v14 extension source tree (or a clear feature description stating the target TYPO3 version).
- `composer.json` (and `composer.lock` when checking already-installed packages or extensions).
- Optional authorized PHP/TYPO3 environment for running static checks; the skill performs read-only inspection and targeted source edits without requiring external services.

## Installation

Install the complete Agent Plugin through a compatible client. For standalone use, copy this entire directory (including `references/`) into the client's project or global skills directory. The portable entry point is [SKILL.md](SKILL.md); [agents/openai.yaml](agents/openai.yaml) provides optional Codex presentation metadata.

## Supported clients

The skill uses only the portable Agent Skills frontmatter and is intended for any compatible client (Claude Code, Codex, Cursor, Antigravity, OpenCode, and Qoder).

## Example prompts

- "Use `$typo3-ponytail` to add a read-only team directory with category filtering, truncated bios, and formatted start dates in our TYPO3 v14 extension—skip unnecessary boilerplate and custom ViewHelpers."
- "In `ultra` mode, review my plan to add a custom backend module, a cURL wrapper service, and a custom SVG icon ViewHelper for an existing table."
- "Use `$typo3-ponytail` in `lite` mode to implement this requested Extbase action as asked, then name the smallest built-in TYPO3 alternative."
- "Simplify this TYPO3 v13 extension PR by replacing redundant ViewHelpers, legacy service tags, and custom pagination math with built-in Core features."

## Validation

Run the `new-skill` validator and the reference validator when available:

```bash
scripts/validate-skill.sh skills/typo3-ponytail --strict-portable
skills-ref validate skills/typo3-ponytail
```

Then validate the containing plugin package with `validate_agent_plugin.py --strict .` and verify no CRLF line endings appear in Markdown files.

## Related skills

- [TYPO3 Extbase Plugin](../typo3-extbase-plugin/README.md) when an Extbase plugin is genuinely the right rung for forms, writes, or rich domain logic.
- [TYPO3 FlexForms](../typo3-flexforms/README.md) for TYPO3 v14 FlexForm XML and registration.
- [TYPO3 Scheduler Task](../typo3-scheduler-task/README.md) when a Symfony Console command via Scheduler does not suffice and a TCA-backed task record is required.
- [TYPO3 Translatable Extension Data](../typo3-translatable-extension-data/README.md) for localized custom records and language-aware queries.
- [TYPO3 Security Audit](../typo3-security-audit/README.md) for dedicated DDEV security and malware audits.

## License

This project and all contained Agent Skills are licensed under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](../../LICENSE).

Copyright (c) 2026 Sven Kalbhenn ([https://www.skom.de](https://www.skom.de)).

Adapted for TYPO3 extension development from the MIT-licensed [Ponytail](https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail/SKILL.md) skill by Dietrich Gebert (MIT License, [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail)).
