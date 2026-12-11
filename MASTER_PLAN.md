# Master plan — API testing agent

Status: agreed direction, 11 December 2026

## Goal

Point the tool at a local REST API project. It runs the project's normal tests, discovers its API, creates a few meaningful workflow tests, reproduces failures, and reports the request sequence, expected result, actual result, evidence, and likely code location. After the developer fixes the project, the same saved tests run again and show whether the problem is resolved.

The first release focuses on Python REST APIs with OpenAPI descriptions. It is a small, reliable product. Broader repository and language support can follow after this workflow works on a second, unrelated project.

## Demonstration that proves the value

Use a small order application with a running API and a simple UI or interactive API page. Normal login, order creation, and order viewing work; its existing happy-path tests pass.

The headline defect is an ownership failure: Alice creates a private order, then Bob requests its ID and receives its details. The HTTP response can be valid according to its JSON schema while violating the stated access rule. The agent must generate and run the Alice/Bob sequence, repeat it from clean state, save a runnable regression test, and identify the route and missing ownership check as the likely cause.

The fixed revision rejects Bob's request and still allows Alice's. The agent runs the **same saved test** against the fixed revision. A second demonstration defect may cover a business rule such as a duplicate refund, but only after the ownership case is reliable.

The existing `orderpulse_demo` is a command-line example, not this REST application. The `legacy_rest_prototype` has useful OpenAPI and HTTP code, but its current ownership test is written for one known endpoint and its sample API openly names the planted defect. We will reuse suitable components, not its hardcoded demonstration claim.

## First-release input and output

Input:

- Path to a local API repository.
- A small configuration file or CLI options for how to start the app, its test command, test accounts, and the access rule being checked. OpenAPI supplies routes and schemas; credentials and business permissions cannot always be inferred safely.
- Optional path to a corrected revision for fix verification.

Output:

- Existing test result and app health result.
- Discovered endpoints and checks attempted.
- One grouped issue per unique defect, with severity, exact requests and responses, rule source, replay command, and likely source location.
- Setup gaps and untested areas, clearly separated from defects.
- Saved regression tests and Markdown/JSON reports.
- A before/after result for each saved test when a fixed revision is provided.

## Testing coverage in the first release

| Check | What it catches | Evidence required |
| --- | --- | --- |
| Existing tests | Shows the normal project baseline | Exact command and result |
| OpenAPI response checks | Undocumented status codes and response schema mismatches | Operation and schema reference plus actual response |
| Invalid input checks | Input that causes an unexpected server error instead of documented validation | Exact request, documented response, actual response |
| Object ownership workflow | A second user reads or changes a private object | Two identities, object creator, policy, both users' responses |
| Replay | Separates repeatable behavior from one-off failures | Matching outcome in a fresh run |
| Fix verification | Shows that a reported regression is resolved | Frozen test fails on original and passes on fixed revision |

An API can return a schema-valid `200` while doing the wrong thing. Ownership checks therefore need a stated access rule and a multi-request test; an OpenAPI schema check alone is insufficient. Other semantic rules require equally clear expectations.

## Build order

### 1. Repair the foundation

- Fix the current Windows subprocess test failure.
- Separate application failures from dependency, permission, test generation, and runner failures.
- Run against a disposable copy so target files stay unchanged. Keep report output outside the target.
- Make passing control cases pass before accepting any generated finding.

**Done when:** the current suite passes on the development machine, and a repeated environment error is never called a vulnerability.

### 2. Build the real demo API

- Create a small running order app with two users, an order store, OpenAPI, happy-path tests, and a visible way to use the app.
- Keep faulty and fixed revisions with the same API contract.
- Put the ownership policy in normal product documentation or configuration, without announcing the precise vulnerable route or fix.

**Done when:** the app works and its existing tests pass, while a manually run cross-user sequence demonstrates the hidden defect.

### 3. Add a generic API workflow to the agent

- Detect OpenAPI and the app launch command.
- Parse endpoints, request/response schemas, and security requirements.
- Run baseline tests; start the app in a controlled environment; check health.
- Execute schema, invalid-input, and configured ownership workflows through one HTTP executor.
- Save request/response evidence and executable regression tests.

**Done when:** the workflow is configured by project data, not names such as Alice, Bob, or `/orders` in the agent code.

### 4. Verify and explain findings

- Replay from clean application state and compare the same failure, not merely two nonzero exit codes.
- Group duplicate observations and attach the rule that establishes why behavior is wrong.
- Map the route to likely source code when possible; label diagnosis as a hypothesis if the code does not prove it.
- Reuse the frozen test for the corrected revision.

**Done when:** a developer can reproduce one issue from the report, fix it, and see that exact regression test pass without breaking its control case.

### 5. Evaluate outside the demo

- Run on at least one separate Python API project with no planted issue and one with a known issue.
- Record setup success, tests attempted, true findings after manual review, false alarms, skipped checks, and runtime.
- Update the README, demo guide, and presentation claims to match measured results.

**Done when:** the demo works from a clean setup and the report makes no unsupported “zero false positives” or “works on any repo” claim.

## Later, after the first release

- Additional business-rule workflows such as refund limits and inventory consistency.
- More frameworks and JavaScript/TypeScript APIs.
- Property-based input generation, broader security checks, and CI integration.
- Optional local AI suggestions, always tested under the same verification rules.
- Suggested fixes. The scan itself will not silently edit the target repository.

## First implementation task

Start with step 1: repair and test the runner/classifier boundary. The current code can label a repeated Windows permission error as a verified target failure. That must be resolved before adding API vulnerability checks.

## Implementation checkpoint

The current implementation and measured results are documented in [SYSTEM_GUIDE.md](SYSTEM_GUIDE.md) and [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md). Response contract checks, bounded invalid-input generation and static repository inspection are implemented. Independent evaluation has an execution harness and a recorded blocked download attempt; successful independent evaluation is still outstanding. This plan is not fully complete.
