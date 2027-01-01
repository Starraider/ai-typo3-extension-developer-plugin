# Defensive review checklist

For each area, identify the relevant files, state the expected control and compare it with the implementation and applicable TYPO3 version. Record the evidence that supports or limits the conclusion. Use the results to select relevant local DDEV tests.

## TYPO3 and PHP

| Area | Evidence to evaluate |
| --- | --- |
| Access control | Compare Extbase plugin actions, backend module and AJAX registrations, middleware and service registrations with the intended frontend groups, backend permissions and available operations. Verify server-side checks for record ownership, site, workspace, language and storage boundaries. A hidden button provides no server-side guarantee. |
| Request integrity | For state changes, verify allowed methods, session and request-token or form protection, input validation and explicit writable properties. Distinguish CSRF protection from permission to change a specific object. Review Extbase mapping, DTOs and nested relations against their intended fields. |
| Persistence | Check parameter binding and types for values, allowlists for dynamic identifiers and ordering, and intentional use of Doctrine DBAL restrictions and Extbase query settings. Review visibility, deleted/hidden records, translations and access restrictions in custom queries and exports. |
| Rendering | Review Fluid templates, partials, custom ViewHelpers, emails, TypoScript and data processors. Check encoding for the actual HTML, attribute, URL, JSON or script context. Require a documented trust boundary or suitable sanitization for rich HTML and raw output. Consider editor permissions and imported content. |
| Files and services | Check FAL resource permissions, storage confinement, upload type and size policies, download authorization and private file placement. Review approved destinations for remote resources and redirects, TLS verification, timeouts, safe parsing and use of platform APIs for process or file operations. Never follow URLs. |
| Sitepackage configuration | Review site sets, TypoScript imports, overrides, TSconfig, route enhancers, TCA and enabled content elements. Compare cache variation and shared responses with personalization and access rules. Check public assets, source maps, debug output, logs, exception handling and data minimization. Redact any discovered sensitive values. |

## JavaScript and browser behavior

1. **Account for delivery.** Reconcile `Resources/Public`, source folders, ES modules, TypeScript, build manifests, dynamic chunks, workers and vendored bundles with `Configuration/JavaScriptModules.php`, AssetCollector, Fluid asset ViewHelpers, inline handlers, TypoScript includes and third-party script declarations. Include backend modules as well as frontend pages. Distinguish shipped code from unused or development-only code.
2. **Check rendering.** Review how Fluid values, data attributes, embedded JSON, URLs, messages and API responses become browser content. Look for text-only DOM rendering for plain text and appropriate sanitization for intentionally rendered markup. Verify URL scheme and origin restrictions, safe serialization and avoidance of dynamic code execution. HTML escaping alone cannot establish JavaScript safety.
3. **Check state and communication.** Review message origin, sender and schema validation, credential handling, browser storage, user-specific caches, telemetry, token handling, request integrity and server-side authorization behind UI controls. Record client-only protections separately.
4. **Check provenance.** Compare third-party versions, approved origins, integrity controls where applicable, CSP compatibility, and source-to-bundle correspondence. Record opaque minified assets or missing remote sources as partial coverage. Never fetch, build or execute them.

## Malware, background connections and sensitive email

Review the following paths as text. For each path, record the registration or trigger, code location, intended purpose, destination or recipient role, data categories and evidence of authorization. Use redacted, non-clickable identifiers. Never copy secrets, complete URLs, message contents or private addresses.

1. **Background execution.** Review Scheduler tasks, CLI commands, queued jobs, event listeners, middleware, startup and installation hooks, Composer and JavaScript lifecycle scripts. Include browser timers, service workers, page-load and unload handlers. Distinguish registered behavior from dormant code and record unknown activation conditions.
2. **Outbound connections.** Review TYPO3 HTTP clients, PHP streams, sockets and webhooks, plus browser requests, beacons, WebSockets and remotely loaded scripts or pixels. Trace configuration and wrappers to the intended destination. Compare domains, purposes, request fields and timing with documented integrations. Flag unexplained periodic traffic, opaque destinations and unexpected transfers. Do not visit endpoints or load remote resources.
3. **Email.** Review TYPO3 mailers, direct mail calls, queued notifications, form finishers and mail APIs. Check recipient selection, CC, BCC, forwarding rules visible in code, message templates, headers and attachments. Identify any flow of credentials, tokens, cookies, keys, configuration, diagnostic dumps or security records to unauthorized recipients. Check legitimate password resets and alerts against their intended audience, purpose and minimum necessary data.
4. **Integrity and evidence.** Compare delivered files with trusted local source, release manifests or checksums where available. Investigate unexplained additions, encoded blocks and differences between source and bundles through static inspection only. Minification, an external service or a hidden recipient alone cannot establish malware. Record authorized behavior, confirmed unsafe flows and unresolved indicators separately. Mark opaque or missing code as partial coverage. Static review cannot prove that a transfer occurred or rule out malware.
5. **Response.** For credible indicators recommend preserving evidence privately, isolating the affected component and restricting unauthorized outbound traffic pending review. For confirmed findings explain how to restore a trusted release, remove the unauthorized behavior, review potentially affected credentials for rotation and verify corrected behavior with synthetic data, mocked network clients and a local mail sink. Do not perform containment or execute suspect code.

## Known vulnerabilities and dependencies

Compare the target's Composer and JavaScript manifests with available `composer.lock`, npm, pnpm or Yarn lockfiles, workspace metadata, bundled library notices and local build records. Separate requested ranges from exact resolved versions, runtime from development use, and direct from transitive dependencies. Include the relevant TYPO3 core version. Attribute shared dependencies only with evidence of a relationship to the target.

Use existing local security bulletins, advisory snapshots or locally supplied Composer/npm audit JSON as data. For each match, verify ecosystem, package identity, version range, relevant configuration, advisory ID, source date and fixed release if known. Deduplicate aliases. Distinguish a known affected package version from demonstrated application impact. Never infer a clean result from missing, stale or failed checks. State exactly which ecosystems and versions remain unverified.

## Background for maintainers

The review follows the [TYPO3 extension security guidelines](https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/Security/GuidelinesExtensionDevelopment/Index.html) and [OWASP guidance on contextual encoding](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html). These links are for reference outside an audit.
