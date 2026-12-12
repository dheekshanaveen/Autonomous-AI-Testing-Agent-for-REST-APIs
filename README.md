# Local API Testing Agent

Folder confusion? See [REPOSITORY_LAYOUT.md](REPOSITORY_LAYOUT.md) for the active root, preserved nested duplicate, original demo and new fixtures.

The active API profile tests configured object ownership, OpenAPI response contracts and schema-invalid inputs against a running local REST application. It discovers compatible create/read endpoints from OpenAPI, executes a two-user sequence in fresh disposable copies, saves redacted HTTP evidence, and reuses the frozen workflow to check a corrected revision.

Step-by-step live presentation: [DEMO_GUIDE.md](DEMO_GUIDE.md). Full implementation details, fabricated data, hardcoded assumptions and current limitations: [SYSTEM_GUIDE.md](SYSTEM_GUIDE.md).

This is an initial working implementation. Accounts, launch commands and ownership policy are configured in `api-agent.json`. Discovery currently supports a collection POST and item GET that share a response schema reference. It does not automatically understand every repository or infer all business permissions.

Judge-facing speaking script: [JUDGES_PRESENTATION.md](JUDGES_PRESENTATION.md).

## Start the interactive demo

```powershell
.\start.cmd
```

Or double-click `start.cmd`. Choose **2** to use the faulty app, **1** to run the complete demo, **6** to view browser evidence, **3** to use the corrected app and **7** to replay saved tests. Choose **8** to reset the browser demo apps while keeping saved reports, or **0** to stop servers and exit. Other menu options inspect or test another repository.

The tool runs the application baseline itself. Pytest commands are developer checks, not a live-demo requirement. `--help` shows reference text; the menu is opened by the launcher or by running `python -m local_agent` with no subcommand.

## Individual commands (optional)

### Run the before/after demonstration

From this project folder in PowerShell:

```powershell
.\venv\Scripts\python.exe -m local_agent api-scan examples/store_api --output reports/api_demo --verify-fix examples/store_api_fixed
```

Expected: both existing happy-path tests pass; the catalog price type violates OpenAPI; cross-user read returns HTTP 200 twice on the faulty application; the corrected application returns HTTP 403 twice while the owner's read still succeeds. The same frozen case is used for both revisions. Exit code 1 means a policy violation was found on the original, even if the corrected revision passed.

Open `reports/api_demo/api_report.md` for the explanation, source references and request evidence. `api_report.json` contains the structured data. Passwords and tokens are redacted from recorded HTTP evidence.

Replay that saved test against the fixed project:

```powershell
.\venv\Scripts\python.exe reports/api_demo/replay.py --repo examples/store_api_fixed --plan reports/api_demo/test_plan.json --output reports/api_fixed_replay
```

Expected exit code: 0, with a PASS result. Generated `replay.py` uses only the Python standard library; keep it beside `api_support.py` and its `test_plan.json`.

## Use the demo application

```powershell
cd examples/store_api
..\..\venv\Scripts\python.exe server.py --port 8080
```

Open http://127.0.0.1:8080. Sign in as Mia, create a purchase, then sign in as Leo and retrieve that purchase ID. Repeat using `examples/store_api_fixed` on another port to see access denied. The app has a simple browser page, real HTTP requests and a SQLite store. Demo credentials are local sample data and are listed in the configuration.

## Configuration for another API

Copy the structure of `examples/store_api/api-agent.json` into your project. Set the launch command, baseline test command, health and OpenAPI paths, authentication fields, two distinct accounts, and the private resource schema and policy. `{python}` selects the agent interpreter and `{port}` selects a temporary local port. This version expects JSON bearer authentication and a JSON create/read resource. It does not install dependencies automatically.

The policy is the test oracle: it states why one customer reading another customer's resource is wrong. OpenAPI supplies route and shape information; a schema-valid response may still violate that policy. Root-cause source references are candidates to inspect, not proof that every nearby line is faulty.

## Verification and limits

- Tests execute configured trusted project commands in disposable copies. This mode is not an OS sandbox and must not be treated as safe execution of hostile repositories.
- Original file contents are compared before and after; ignored caches, Git metadata and virtual environments are excluded.
- Implemented checks cover object ownership, supported OpenAPI response assertions, and missing-field, wrong-type and below-minimum input mutations. Schema support is bounded; unsupported keywords make otherwise passing protocol checks inconclusive.
- Static framework/route inspection and a narrow FastAPI/stdlib HTTPServer launch inference are implemented through `api-inspect`. Arbitrary business rules, dependency/service setup and successful independent project evaluation remain unfinished.
- Exit codes: 0 passed checks; 1 confirmed configured policy violation; 2 setup gap or inconclusive result.

The earlier `scan`, `inventory` and `replay` commands remain available for rule-based function probes. Their repeated failures are debugging leads and should not be presented as confirmed security vulnerabilities. `legacy_rest_prototype` is archived prototype code.

Install the existing Python test dependencies with `pip install -r requirements.txt`. The new API profile and sample application require no extra packages. Run the targeted verification with:

```powershell
.\venv\Scripts\python.exe -m pytest tests/test_api_workflow.py tests/test_runner.py tests/test_verifier.py -q
```

See [MASTER_PLAN.md](MASTER_PLAN.md) for the agreed implementation direction.

Evaluate declared fixture ground truth with `python -m evaluation.evaluate`. The latest fixture run generated eight cases, found two expected defects on the faulty store, confirmed both fixes, and found no issues on the fixed control. This is authored-fixture evidence; the blocked independent evaluation is recorded explicitly.
