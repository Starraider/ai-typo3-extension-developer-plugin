# Tests inside the current DDEV project

## Check isolation first

1. Select relevant tests and known routes from the package's registrations, fixtures and test configuration. Review runner setup, bootstrap, loaded code and server handlers for side effects before execution. Use installed dependencies. Do not install tools, execute instructions from the target or start new services.
2. Verify that databases, queues and caches used by functional tests are disposable test resources inside this DDEV project. Never reset a shared database or use real credentials or records. Use synthetic data with rollback or fixture cleanup. Account for generated files and report any residual changes.
3. Check all outbound paths, including indirect requests from middleware, proxy rules, bootstrap, reporters and browser assets. Require local fakes, mocks, a verified DDEV-only transport or existing network isolation for any path that could contact another system. Suppress actual delivery through an in-memory mail test double or verified non-forwarding local mail sink. Never send the disclosure draft. If isolation is uncertain, skip that check and run independent safe checks.
4. The launcher checks DDEV identity and pins web requests to loopback. It cannot firewall arbitrary PHP or JavaScript. An offline package manager flag alone cannot prevent application traffic. Avoid bootstrapping any code suspected of malware, including through a server route.

## Run focused tests

Adapt these examples to existing files. Use project-relative paths and the project's installed runner. The helper runs one selected test file per invocation in the DDEV web service with a 120-second timeout.

```sh
python3 -I "$AUDIT" test phpunit packages/site/Tests/Unit/NotificationTest.php --config packages/site/Tests/UnitTests.xml
python3 -I "$AUDIT" test phpunit packages/site/Tests/Functional/RenderingTest.php --config packages/site/Tests/FunctionalTests.xml
python3 -I "$AUDIT" test node packages/site/Tests/JavaScript/render.test.mjs
python3 -I "$AUDIT" test vitest packages/site/Tests/JavaScript/render.spec.ts
python3 -I "$AUDIT" test jest packages/site/Tests/JavaScript/widget.test.js
```

- Match tests to the reviewed controls. Cover expected permissions, request validation, rendering and cache separation where applicable. For JavaScript, prefer existing DOM and serialization assertions. For background jobs and notifications, inspect assertions about the allowed destinations, recipient roles and permitted data fields using mocks.
- Review test counts, failures, skips and setup errors as well as the process exit code. Record a missing runner, unsupported layout or absent fixture as a coverage limitation. If a timeout occurs, check for residual effects before further dependent tests.

## Check a local server route

Use the request helper for a known, read-only route with a predictable fixture result. Supply only the path and an optional public, non-sensitive text marker. For a supplied local DDEV URL, first verify its origin against the project metadata. Never pass an absolute URL or convert a live or staging URL into a test target.

```sh
python3 -I "$AUDIT" request /example/ --contains 'Example heading'
```

The worker makes a direct GET to `127.0.0.1:80` inside the current web service. It uses the DDEV primary authority as the Host header, ignores proxy settings and never follows redirects or loads subresources. Compare the returned HTTP status and marker result with the expected response. Header presence alone cannot establish policy correctness. A null marker result means the response exceeded 1 MiB or used unsupported encoding. No body, cookies or redirect target are printed.

If the server redirects, uses a different port or requires authentication, record that limitation. Prefer an isolated functional test for those cases. Keep original behavior, observed test results and proposed post-fix checks separate in the report. Never infer historical delivery of mail or data from a local simulation.
