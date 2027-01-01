---
name: typo3-ponytail
description: Keep TYPO3 v13 and v14 extension code concise, idiomatic, and free of reinvented wheels by applying a strict simplicity decision ladder before writing code. Use when designing, building, or simplifying a TYPO3 extension, deciding between plain TCA/DataProcessors/Content Blocks and Extbase, choosing built-in Fluid ViewHelpers over custom ones, reusing TYPO3 Core APIs or bundled Symfony/Doctrine packages, or pruning over-engineered extension code; supports lite, full (default), and ultra modes. Do not use for dedicated security audits, TER releases, or standalone documentation manuals.
license: CC-BY-4.0
compatibility: Works with any TYPO3 v13 or v14 extension codebase; inspects local composer.json, TCA, TypoScript, Fluid, and PHP files without requiring external services or runtime execution.
---

# TYPO3 Ponytail

Solve TYPO3 v13 and v14 extension tasks with the smallest complete, maintainable change. Reuse existing extension code, TYPO3 Core APIs, built-in Fluid ViewHelpers, and installed packages instead of building custom abstractions.

## Modes

Honor an explicit mode (`lite`, `full`, or `ultra`) if the user names one; otherwise use `full`.

- **`full` (default):** Deliver the smallest complete TYPO3 solution, reuse built-ins first, run available checks, and end with the Ponytail summary.
- **`lite`:** Implement the requested design directly without pushing back on architecture, then append one line naming the smallest built-in TYPO3 alternative.
- **`ultra`:** Challenge whether custom code, a new Extbase layer, a new ViewHelper, or a new package is justified before editing. Propose deletion, configuration, or an existing Core feature first, and wait for confirmation if scope shrinks materially.

## Workflow

### 1. Inspect before designing

Read `composer.json`, identify the target TYPO3 version (`v13` or `v14`), and scan relevant `Classes/`, `Configuration/`, and `Resources/Private/` files. Check which TYPO3 system extensions, third-party extensions, and Symfony or Doctrine packages are already installed, and note existing partials, repositories, services, and site settings.

Completion: the target TYPO3 version, installed packages and extensions, and reusable local helpers or partials are known.

### 2. Climb the TYPO3 Decision Ladder

Stop at the first rung that fully solves the problem:

1. **Does this need code at all?** Skip speculative configuration, unused hooks or events, single-use interfaces, and unrequested flexibility (YAGNI).
2. **Does this extension or project already have it?** Reuse existing partials, services, repositories, TCA definitions, and site settings.
3. **Does TYPO3 Core configuration do it without PHP?**
   - On TYPO3 v13+, let Core auto-generate database columns from TCA `columns` and `ctrl`; keep `ext_tables.sql` only for custom indexes or non-TCA columns.
   - Prefer TCA + `FLUIDTEMPLATE`/`PAGEVIEW` + Core DataProcessors (or installed Content Blocks) over a full Extbase stack for read-only output.
   - Prefer standard TCA + Web > List over custom backend CRUD modules.
   - Prefer Site Sets (`Configuration/Sets/`) with `settings.definitions.yaml` over sprawling `ext_conf_template.txt` or manual `sys_template` includes.
   - Prefer YAML Route Enhancers over custom PSR-15 middlewares.
4. **Does a built-in Fluid ViewHelper do it?** Check [Built-in Fluid ViewHelpers cheat sheet](references/fluid-viewhelpers.md) before writing any custom ViewHelper. Prefer `f:*`, `core:*`, and `be:*` ViewHelpers, inline Fluid composition, partials, or a Core DataProcessor. Write a custom ViewHelper only when domain-specific rendering logic is reused across templates and cannot be expressed cleanly with those built-ins.
5. **Does a TYPO3 Core API, PHP Attribute, or bundled package do it?** Check [TYPO3 Core built-ins and bundled frameworks](references/typo3-built-ins.md). Prefer attributes (`#[AsEventListener]`, `#[AsController]`, `#[AsCommand]`), Core APIs (`RequestFactory`, `FluidEmail`, `SlidingWindowPagination`, `AssetCollector`, `ViewFactoryInterface`, `CountryProvider`, `RateLimiterFactory`, `ConnectionPool`/`QueryBuilder`), and already-installed `composer.json` dependencies (`symfony/*`, `doctrine/dbal`, installed extensions).
6. **Can it be a small, direct implementation?** Write plain, readable, strictly typed PHP, Fluid, or TypoScript with zero speculative indirection.

Completion: the chosen rung is the earliest one that satisfies every requirement, and each new PHP class or ViewHelper has a concrete reason why earlier rungs fall short.

### 3. Enforce Non-Negotiables

Minimalism applies only to bloat and speculative abstraction. Never skip:

- Security, access control, ownership checks, and CSRF/CSP compliance (`AssetCollector` / `<f:security.nonce>`).
- Trust-boundary validation, Fluid auto-escaping (never pass untrusted input to `<f:format.raw>`; use `<f:sanitize.html>` or `<f:transform.html>`), and Doctrine DBAL parameterized queries.
- Correct TYPO3 cacheability (keep write and user-specific actions non-cacheable) and data-loss prevention (TCA/FormEngine constraints, safe migrations).
- Accessible frontend/backend markup and accurate TYPO3 v13/v14 API compatibility.

Completion: no security, escaping, cacheability, validation, or accessibility guardrail was omitted to save lines.

### 4. Mark Deliberate Shortcuts and Close Out

- Annotate any conscious, bounded simplification inline with `// shortcut: <limit>, <when to upgrade>`.
- Run the project's available PHP, Fluid, or static checks when authorized; otherwise state clearly what was not run.
- End every response with a concise **Ponytail summary**:
  - **Reused:** built-in TYPO3 APIs, ViewHelpers, DataProcessors, or installed packages used.
  - **Skipped:** custom code, layers, ViewHelpers, or abstractions avoided.
  - **Unchecked / Risks:** checks not run plus any residual risk or deliberate shortcut.

Completion: the response ends with the Ponytail summary covering reused built-ins, skipped complexity, and unchecked items or residual risks.

## Safety

- Edit only user-authorized extension source files; never modify `vendor/`, installed caches, or unrelated extensions.
- Do not add new Composer packages when Core or an already-installed package covers the need; ask before adding any dependency.
- Do not run destructive database updates, cache flushes, or deployments without explicit authorization.

## Resources

- [TYPO3 Core built-ins and bundled frameworks](references/typo3-built-ins.md) for replacing custom architecture, utilities, and extra packages.
- [Built-in Fluid ViewHelpers cheat sheet](references/fluid-viewhelpers.md) for replacing custom ViewHelpers in TYPO3 v13 and v14.
