# Implementation report and demonstration guide

Date: 11 December 2026. This document describes the code currently in this repository. Planned capabilities are marked explicitly.

## 1. What has actually been built

The current product is an API testing agent with three implemented test families:

1. **Object ownership:** create a private object as one user, read it as its owner, then attempt to read it as a different authenticated user.
2. **Response contracts:** call eligible API operations and compare the response status and JSON data with saved OpenAPI expectations.
3. **Invalid inputs:** derive missing-field, wrong-type and below-minimum payloads from request schemas, establish that a valid control payload works, then check documented rejection behavior.

There is also static Python repository inspection. It identifies known framework imports, decorated routes, candidate FastAPI entry points, dependency manifests and test files. A single top-level FastAPI app or a stdlib HTTPServer script exposing --port can yield a suggested Uvicorn command. This is structural discovery; it does not infer arbitrary application meaning, credentials or private-data policy.

The app is really launched, HTTP requests really execute, and SQLite records are really created. Test outcomes come from these executions. The bundled app, its users, its purchase data, its OpenAPI document and its two faults are authored demonstration fixtures.

**The full original vision is not complete.** The implementation has grown beyond the first ownership check, but universal vulnerability discovery, arbitrary business-rule inference, strong OS isolation and successful independent project evaluation are not established.

## 2. Work completed during this session

| Area | Concrete work | Files |
| --- | --- | --- |
| Original runner | Explicit pytest root/config, cache and plugin controls, disposable source copy, launch/collection error detection | `local_agent/runner.py` |
| Original verifier | Match replay error type/message; keep timeouts and environment errors out of fix confirmation; quote replay paths | `local_agent/verifier.py` |
| Original scan | Reject output inside source; retain tool errors as leads | `local_agent/agent_core.py`, `models.py` |
| API command | Add `api-scan`, external config, frozen plan and corrected revision options | `local_agent/cli.py` |
| Repository inspection | Add `api-inspect`; identify frameworks, routes, manifests and entry points | `local_agent/api_support.py` |
| API lifecycle | Copy repo, run baseline, launch server, health check, HTTP execution, replay, hashes and reports | `local_agent/api_workflow.py` |
| New strategies | OpenAPI contract tests, bounded schema validation, invalid-input mutations and coverage inventory | `local_agent/api_support.py` |
| Demo target | Browser page, JSON REST API, sessions and SQLite purchases; faulty/fixed versions | `examples/store_api`, `examples/store_api_fixed` |
| Verification | Live HTTP tests, clean control, bad account handling, renamed routes, framework inspection and validator checks | `tests/test_api_workflow.py` |
| Evaluation | Manifest with declared expected findings, measured outcomes, missed/unexpected findings and blocked external evaluation | `evaluation/targets.json`, `evaluation/evaluate.py` |
| Documentation | Plan, current status, README and this guide | `MASTER_PLAN.md`, `IMPLEMENTATION_STATUS.md`, `README.md`, this file |

The older REST prototype was inspected for reusable ideas. The new runtime does not simply invoke its hardcoded Alice/Bob test. The original function-based analyzer/generator remains largely unchanged; its weaknesses are not all repaired by the runner changes.

## 3. How a scan works

1. Read `api-agent.json` or an external `--config` file. Without one, try a narrowly supported FastAPI or stdlib HTTPServer launch inference.
2. Record source-file hashes, excluding Git, virtual environments, installed Node dependencies and caches.
3. Inventory Python source without importing the target.
4. If configured, run the existing test command in a temporary copy. A failed baseline is recorded as a setup gap; other possible checks can still execute.
5. Launch another temporary copy on a selected loopback port. Wait for the configured health route to return 200.
6. Retrieve OpenAPI from the running app. Use the documented operation and schema information to build cases.
7. Save the cases as `test_plan.json`. Copy the replay runtime into the output folder.
8. Run each case twice, launching a fresh application copy for each run. Local demo databases start empty because the checked-in fixture contains no database file.
9. Compare outcomes. Protocol checks compare status and normalized error signatures. Ownership checks repeat the same configured ownership violation; random resource IDs may differ.
10. If `--verify-fix` is supplied, execute the same case twice against copies of the corrected folder. The original launch and account configuration is reused, so corrected revisions must remain compatible.
11. Compare original source hashes and write Markdown/JSON reports.

A fresh folder does not reset external databases, cloud services or shared files outside that folder. External-state reset support would need additional configuration and implementation.

### How routes are selected

Ownership discovery searches for a collection POST and an item GET whose successful JSON responses reference the configured resource schema. The read path must be shaped like the collection path followed by a final path placeholder. This is a narrow discovery rule, not a general API dependency graph.

Protocol cases currently target GET and POST operations without unresolved required parameters. POST cases need a usable JSON request schema and a valid example or synthesized payload. Invalid-input checks additionally require documented 400 or 422 responses. Up to ten mutations per operation are generated.

The report records discovered operations, operations with cases, operations without cases and case counts. Authentication requests used to establish a session are not equivalent to a complete authentication audit.

### What the validator covers

The built-in validator checks a bounded subset: types, required/object properties, arrays, local schema references, enum/const, numeric bounds, string length/pattern, array length, additional properties, allOf/anyOf/oneOf/not and nullable. Unknown schema keywords are reported. If no supported mismatch occurs but unsupported constraints remain, the protocol outcome is inconclusive.

It is not a complete OpenAPI or JSON Schema implementation. Examples of gaps include format validation, external/recursive references, full dialect behavior, header/content negotiation, and all schema edge cases. Regular-expression behavior follows Python. The demo OpenAPI is hand authored and is not a complete description of every route or possible response.

## 4. The two demonstration defects

### Defect A: private purchase exposed to another user

Mia creates a purchase owned by `customer-1`. Leo authenticates as `customer-2` and requests its ID. The faulty `read_purchase` loads the record and returns it without enforcing ownership. Its HTTP 200 body can match the declared schema while violating the configured private-resource policy.

The fixed implementation adds:

```python
if obj["owner_id"] != user:
    return 403, {"error": "Forbidden"}
```

The test also requires that the owner can still retrieve the correct resource. Simply rejecting every user would fail that control.

### Defect B: catalog price has the wrong API type

The authored `/catalog` endpoint promises integer `price_cents`. The faulty server returns the string `"12000"`; the fixed server returns integer `12000`. The generated response-contract case detects the mismatch and checks it again against the fixed revision.

This second fault was deliberately added to demonstrate a data/API contract error. It is not a newly discovered production vulnerability. The original baseline tests do not cover the catalog response or cross-user access.

## 5. What is fabricated, configured, hardcoded or dynamic

| Item | Origin | Meaning |
| --- | --- | --- |
| Store application and schema | Authored for this project | A controlled test fixture, not a third-party production application |
| Mia/Leo, IDs, passwords | Hardcoded sample users in the app and config | No real customer accounts |
| UI password construction | Hardcoded `demo-` plus selected username | Demo convenience; not production authentication design |
| Keyboard, Regression keyboard, 12000 cents | Authored UI/example/config inputs | Test purchase data, not real payments |
| Ownership defect and catalog type mismatch | Intentionally authored faulty code | Known ground truth for local evaluation |
| Fixed folder | Authored corrected code | The agent verifies it; it does not generate or apply this patch |
| Ownership policy and schema name | Developer configuration | The tool does not infer that a resource is private |
| Launch/test commands, auth path/fields, account credentials | Developer configuration | These are setup instructions rather than automatic discovery |
| POST/GET pairing, two-user sequence, status rules | Hardcoded strategy in the agent | Reusable algorithm, limited to its supported shape |
| Account order | First configured user is owner, second is outsider | Not random role discovery or a full permissions matrix |
| Expected login/read/create statuses | Agent currently expects login/read 200 and create 200/201 | APIs with other valid conventions need adaptation |
| Default denial statuses | 403/404, configurable per ownership rule | Must match the actual policy |
| Session tokens | Generated at runtime with `secrets` | Real session values, redacted from saved HTTP evidence |
| Purchase IDs | Generated at runtime with `secrets` | Each run can use different IDs |
| SQLite rows and HTTP responses | Created/observed during real execution | Not fabricated report output |
| Test plan | Generated from strategy + OpenAPI + config | Not an AI-generated arbitrary exploit program |
| Replay code | Copy of the generic agent runtime | A reusable test executor with saved cases |
| Diagnosis prose | Rule/template-based explanation | Not an AI source-code proof |
| Source references | AST search for route strings and direct calls | Candidate locations, not a proven root cause |
| Expected findings in evaluation manifest | Manually declared for authored fixtures | Prevents defining “false positive” merely as “did not repeat” |

No LLM is used. No paid AI API is called. Credentials are plaintext in demo configuration; response redaction does not make configuration files secret storage.

## 6. Setup and automated verification

Run commands from the repository root. The existing environment is `venv`.

```powershell
cd 'C:\Users\Shashi kiran\Grinding\mini_project'
.\venv\Scripts\python.exe -m pytest tests/test_api_workflow.py tests/test_runner.py tests/test_verifier.py -q -p no:cacheprovider
```

For a new local installation, create a Python virtual environment and install `requirements.txt`. The API profile and sample app use the standard library; pytest/pydantic support the project and its test suite. No additional dependency was installed during the latest expansion because pip's network access failed.

Latest verification after this expansion: **32 tests passed, 1 deselected in 84.08 seconds**. The excluded test is the old benchmark showcase, which rewrites its stored benchmark artifacts. Standalone frozen replay against the corrected app also passed with exit code 0. These results cover local tests; they do not constitute independent third-party evaluation.

The live HTTP tests assert detection, repeated outcomes, owner controls, fixed-version results, redaction, source references, bad credentials and route-name independence. The baseline app tests call Python functions directly; they do not exercise login, HTTP or the browser UI. Browser behavior is demonstrated manually; automated browser testing has not been performed.

## 7. Presentation walkthrough

### A. Show the normal app and passing tests

In terminal 1:

```powershell
cd 'C:\Users\Shashi kiran\Grinding\mini_project\examples\store_api'
..\..\venv\Scripts\python.exe test_baseline.py
..\..\venv\Scripts\python.exe server.py --port 8080
```

Open `http://127.0.0.1:8080`. Sign in as Mia, create a purchase, and click View purchase. The ID field is populated after creation. Explain that normal usage works and two baseline tests passed, but those tests cover only creating/reading one's own purchase and rejecting a negative total.

The manually started app creates `store.sqlite` in this demo folder. That is normal app use, separate from an agent scan's temporary-copy execution. For a presentation, starting from a clean copy is preferable. Existing database rows are not automatically cleared by the scanner if the source already contains a database.

### B. Let the tool identify the problems

In terminal 2:

```powershell
cd 'C:\Users\Shashi kiran\Grinding\mini_project'
.\venv\Scripts\python.exe -m local_agent api-inspect examples/store_api --output reports/store_inspection.json
.\venv\Scripts\python.exe -m local_agent api-scan examples/store_api --output reports/api_demo --verify-fix examples/store_api_fixed
```

The scan launches its own temporary servers; it does not attach to the browser's port 8080. Show `reports/api_demo/api_report.md` and `api_report.json`.

Highlight the two distinct failures: another user's private purchase is returned, and the catalog price violates its declared response type. Show the invalid-input checks that pass rather than presenting every generated case as a bug.

The expected original scan exit code is 1 because findings exist on the original app. It can still report confirmed fixes on the corrected folder. A setup gap or inconclusive check produces code 2.

### C. Demonstrate the ownership issue visibly

Keep the created purchase ID. Select Leo, click Sign in, then View purchase for the same ID. On the faulty app the response is HTTP 200 and includes Mia's owner ID. State the configured rule: other customers must not read this private purchase.

### D. Explain and show the fix

Open both `server.py` files and show the ownership condition and the catalog value type change. These are existing authored fixes; the tool did not write them automatically.

Start the fixed app in terminal 3:

```powershell
cd 'C:\Users\Shashi kiran\Grinding\mini_project\examples\store_api_fixed'
..\..\venv\Scripts\python.exe server.py --port 8081
```

Open `http://127.0.0.1:8081`. Create a new purchase as Mia on this fixed app; do not paste an ID from the other database. Sign in as Leo and read that fixed-app purchase. It should return HTTP 403. Mia can still read it.

### E. Replay the frozen tests on the fixed app

```powershell
cd 'C:\Users\Shashi kiran\Grinding\mini_project'
.\venv\Scripts\python.exe reports/api_demo/replay.py --repo examples/store_api_fixed --plan reports/api_demo/test_plan.json --output reports/api_fixed_replay
```

Keep `replay.py`, `api_support.py` and `test_plan.json` together. The replay still reads launch/accounts from the target config, while test expectations are saved in the plan. Expected result on the corrected fixture: all generated cases pass, no setup gaps, exit 0.

Stop manually started servers with Ctrl+C when finished.

## 8. How the test is conducted

Ownership requests per run:

1. POST credentials for account 1; collect token and identity.
2. POST credentials for account 2; verify a different identity.
3. POST a purchase with account 1's token; verify returned ownership.
4. GET that purchase using account 1; require the correct ID and success.
5. GET it using account 2; flag exposure only if success returns the same ID and owner's identity.
6. Read OpenAPI and perform the supported response-shape check.

Response contract cases authenticate when the operation declares security, issue a request, and compare status and supported response assertions. Invalid-input cases first issue a valid control request, then a mutated one and check documented rejection. Two fresh runs are used per case. Fix verification repeats each case twice against the corrected folder.

Tests execute against the original API contract saved during generation; a corrected server cannot pass a frozen contract simply by changing its own OpenAPI document.

A repeated failure of a supported rule can confirm a policy/contract mismatch. It does not prove every surrounding behavior secure or establish that the specification itself is correct.

## 9. Interpreting artifacts and exit codes

| Artifact | Contents |
| --- | --- |
| `api_report.md` | Human-readable findings, baseline result, diagnosis and replay command |
| `api_report.json` | Run evidence, original/fixed outcomes, source candidates, inventory and coverage |
| `test_plan.json` | Frozen routes, payloads, policies and, for protocol tests, OpenAPI expectations |
| `replay.py` + `api_support.py` | Standalone standard-library runtime for those cases |
| `evaluation.json` / `evaluation.md` | Results against declared fixture ground truth and external evaluation status |

Both Markdown and JSON include fixed-run HTTP evidence, inspection details and coverage. JSON is convenient for automated inspection. Tokens/passwords in captured HTTP dictionaries are redacted by key-name heuristics; arbitrary personal data and baseline stdout/stderr are not comprehensively scrubbed.

Exit 0 means attempted checks passed. Exit 1 means at least one confirmed configured policy/contract mismatch exists. Exit 2 means a setup gap, inconclusive result or original-source integrity failure occurred; it takes precedence over finding status. Neither 0 nor a blank finding list establishes that every endpoint was tested.

## 10. Evaluation and remaining gaps

Run:

```powershell
.\venv\Scripts\python.exe -m evaluation.evaluate --output reports/api_evaluation
```

The evaluation manifest declares two expected authored defects on the faulty store and no findings on the corrected store. It measures observed, unexpected and missed findings rather than calling all reproduced failures true positives. New real repositories need reviewed expectations before precision/recall can be claimed.

Independent project evaluation was attempted using `https://github.com/10mohi6/simple-json-server`, but cloning failed because this execution environment could not connect to GitHub. Installing `jsonschema` also failed with a blocked PyPI connection. Docker is installed but its daemon is unavailable. These are recorded as blocked environment/setup actions, not as product findings or successful external tests. No independent third-party API has been successfully evaluated yet.

Current limits:

- Trusted local process execution with inherited host environment; no OS sandbox, restricted network, complete process-tree isolation or memory/CPU confinement.
- Launch inference is narrow (FastAPI or supported stdlib HTTPServer scripts). Most projects still need configuration, dependencies and service setup.
- Authentication is JSON login plus bearer tokens with configured identities. No OAuth flow, cookie flow, role inference or broad session-security audit.
- Ownership strategy covers read access using two users and configured fields. No complete write authorization, admin, sharing, tenant or property-permission model.
- Protocol generation supports selected GET/POST shapes. Required query/path parameters, pagination and more complex workflows can be skipped.
- Bounded schema support and mutation budget. No claim of complete JSON Schema conformance, security fuzzing or exhaustive input coverage.
- Static source mapping supplies hints. No dataflow proof, automatic reliable patch, or confirmation that a particular source line caused a symptom.
- Replay copies local files; it cannot automatically reset external services or databases.
- Automatic dependency installation, general business-rule inference, arbitrary repository support, CI integration and stronger isolation are still unfinished.
- The fixed app is a local fixture, not a production-ready reference implementation. Its simple accounts, sessions and HTTP server are for demonstration.
- Old function-level probes still have weak assertions and exception-handling assumptions. Their results must not be advertised as a general vulnerability scan.

## 11. What can be claimed in a review

Supported claim: “The tool inspects supported local Python API projects, generates a bounded set of OpenAPI and configured ownership tests, runs real HTTP workflows, records repeated violations and checks saved tests against a corrected revision.”

Unsupported claims: “It understands any repository,” “it finds all vulnerabilities,” “it uses AI to discover arbitrary business logic,” “it automatically fixes the project,” “it has zero false positives,” or “it is independently validated on real applications.”

The immediate implementation has meaningful behavior and reproducible evidence. The independent evaluation and broader environment support must still be completed before claiming that the full plan is finished.

Latest measured fixture evaluation: eight cases on each authored revision; two expected findings on the faulty app, both fixes confirmed; no findings on the fixed control. No independent real-world accuracy claim follows from this result.

## 12. Reading fix results for passing cases

The current report's `fix_confirmed` flag is true only when a case failed on the original and passed on the corrected revision. It is false for a case that already passed on the original, even if it also passes on the corrected app. That false value does not imply the corrected app is broken; no fix was required for that particular case. Inspect `fixed_runs` for its actual corrected-version outcome.

## 13. Interactive presentation menu

Run `.\start.cmd` from the project folder or double-click that file. Running the module with no subcommand opens the same menu. The existing command interface still works.

Menu actions open either app in the browser, run the complete configured demo with progress, inspect a repository, scan another API, open escaped HTML evidence and replay the saved cases on the corrected demo. The menu uses the same scanner and observed results; it is not a separate mock presentation. It keeps browser demo servers alive until exit, then closes their service contexts. No automatic code fix is implied by showing the supplied corrected revision.

The scanner now accepts an optional progress callback for the menu. Generated results add `results.html` for easy viewing, with original and corrected evidence expandable in the browser. Application-controlled text is HTML-escaped. Development pytest commands remain useful for preparation but are not required during a presentation.
