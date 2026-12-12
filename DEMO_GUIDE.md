# Live demo guide: API testing agent

For the exact actions and what to say to judges, use [JUDGES_PRESENTATION.md](JUDGES_PRESENTATION.md).

## Recommended: use the interactive menu

From the project folder, run only:

```powershell
.\start.cmd
```

You can also double-click `start.cmd` in File Explorer. The launcher selects the project's Python environment and opens the numbered menu. Running `python -m local_agent` without a subcommand also opens the menu. `--help` is reference text, not a selectable menu.

For the judges, follow this sequence:

1. Choose **2** to open the faulty app. Sign in as Mia, create a purchase and view it. Leave its ID in the field.
2. Choose **4**, then press Enter at the path prompt, to inspect the demo repository.
3. Choose **1** to run the complete demonstration. The tool runs the app baseline, discovers OpenAPI operations, executes eight generated cases twice, and checks the supplied corrected revision. Progress appears as it runs. Expect two findings and two verified fixes.
4. Choose **6** to open the evidence report in the browser. Expand original and corrected request/response evidence.
5. Return to the faulty app, select Leo, click Sign in and view the same purchase ID. It exposes Mia's purchase.
6. Choose **3** to open the corrected app. Create a new purchase as Mia on that app, then sign in as Leo and view that new ID. It returns HTTP 403. The two apps have separate databases.
7. Choose **7** to rerun the saved test cases against the corrected demo. Expect all attempted saved checks to pass.
8. Choose **0** to exit and stop the menu's demo servers.

Choose **5** to test another local API repository. The menu asks for its folder and optional configuration/fixed-revision paths. Supported setup requirements and limitations still apply.

The browser applications use temporary copies and selected ports; their URLs are printed and opened automatically. Keep the menu running while using them. No fixed port or separate server terminal is needed in this mode. The main report is `results.html` in the printed presentation output folder; Markdown, JSON, saved cases and replay files remain available there too.

The tool's own pytest suite is for development/rehearsal, not a required live presentation step. Baseline application tests are already run inside option 1. The corrected fixture is supplied in advance; the agent verifies it rather than writing a patch automatically.

## Advanced command reference

The remainder gives individual commands for debugging or a manual presentation. The menu above performs the normal demo without copying those commands repeatedly.


Updated: 11 December 2026. This guide describes the current `api-scan` workflow and the bundled store API. For implementation details, fabricated data, hardcoded assumptions and limitations, see [SYSTEM_GUIDE.md](SYSTEM_GUIDE.md).

## Project and demo locations

The active tool repository is the outer `C:\Users\Shashi kiran\Grinding\mini_project` folder. A nested duplicate was found in Git history and preserved outside the repository; see [REPOSITORY_LAYOUT.md](REPOSITORY_LAYOUT.md) for the exact backup and explanation.

The original separate demo is `C:\Users\Shashi kiran\Grinding\orderpulse_demo`. It was inspected but has not been upgraded into an HTTP API. **This guide uses newly authored `examples/store_api` fixtures inside the tool repository**, not that original OrderPulse application. These are controlled examples, not independent evaluation.

## What the demonstration proves

The app runs and its two existing tests pass, yet two authored defects remain:

- A second customer can read another customer's private purchase.
- The catalog API returns a string where OpenAPI promises an integer price.

The agent discovers compatible routes from OpenAPI, generates a bounded set of cases, repeats them through real HTTP requests, and checks the same saved cases against a corrected revision. The current fixture generates eight cases: one ownership workflow, two response-contract cases and five invalid-input cases. Six cases pass and two expose the known defects; both defects are resolved on the fixed fixture.

These are deliberately authored demonstration targets. This is not independent validation on a production application. The tool uses deterministic strategies and configured policies; no LLM is involved.

## 1. Preparation

Use the current working copy of `mini_project`, including the new `local_agent/api_workflow.py`, `local_agent/api_support.py`, `examples/` and `evaluation/` files. These local changes have not been committed or pushed by this agent; an old clone will not necessarily contain them.

The current API demo needs Python and the project's Python environment. Node.js and the separate OrderPulse repository are not required for this demo.

In PowerShell:

```powershell
cd 'C:\Users\Shashi kiran\Grinding\mini_project'
.\venv\Scripts\python.exe -m local_agent --help
```

Check that `api-inspect` and `api-scan` appear. On a fresh machine, create `venv` and install the project dependencies before presenting:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Do not recreate an existing working environment during the presentation. The API runtime and sample app themselves use Python's standard library.

Optional rehearsal verification:

```powershell
.\venv\Scripts\python.exe -m pytest tests -q -k 'not showcase_and_acceptance_criteria' -p no:cacheprovider
```

Last recorded result: **32 passed, 1 deselected**. The excluded test is the old benchmark showcase that rewrites its stored benchmark artifacts. Test counts can change with future code changes.

## 2. Show ordinary tests passing

In terminal 1:

```powershell
cd 'C:\Users\Shashi kiran\Grinding\mini_project\examples\store_api'
..\..\venv\Scripts\python.exe test_baseline.py
```

Expected: `Ran 2 tests` and `OK`.

Explain:

> The existing tests cover creating and reading one's own purchase and rejecting a negative total. They do not test cross-user access or the catalog's HTTP response type.

These baseline tests call application functions directly. The agent's generated API cases later exercise real HTTP requests.

## 3. Open and use the faulty app

Use a separate disposable browser-demo copy. That keeps manually created SQLite files out of the original scan target.

In terminal 1:

```powershell
$projectRoot = 'C:\Users\Shashi kiran\Grinding\mini_project'
Set-Location -LiteralPath $projectRoot
$browserDemoPath = Join-Path $projectRoot ('reports\browser_faulty_' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path (Join-Path $projectRoot 'reports') | Out-Null
Copy-Item -LiteralPath (Join-Path $projectRoot 'examples\store_api') -Destination $browserDemoPath -Recurse
Set-Location -LiteralPath $browserDemoPath
& (Join-Path $projectRoot 'venv\Scripts\python.exe') server.py --port 8080
```

Keep this terminal open. Open `http://127.0.0.1:8080` in a browser.

1. Select **Mia** and click **Sign in**.
2. Leave the item as Keyboard and the total as 12000 cents.
3. Click **Create purchase**; the purchase ID field fills automatically.
4. Click **View purchase** and show HTTP 200 and `owner_id: customer-1`.
5. Keep the purchase ID. Do not switch users yet if you want the agent to reveal the problem first.

The page is a small demonstration UI. It automatically supplies demo passwords when an account is selected. It does not call a payment provider.

## 4. Inspect the repository

In terminal 2:

```powershell
cd 'C:\Users\Shashi kiran\Grinding\mini_project'
.\venv\Scripts\python.exe -m local_agent api-inspect examples/store_api --output reports/store_inspection.json
```

Show framework `stdlib-http`, route candidates, the test file and the suggested server launch command. The demo uses a standard-library HTTP server; this is not a FastAPI app. Inspection also has limited support for detecting FastAPI entry points and decorated routes.

Explain:

> This step reads source structure without running the app. It gives setup and route hints. The API checks use the running app's OpenAPI description and the configured access policy.

The demo's launch command, accounts, authentication fields, private resource schema and ownership policy are in `examples/store_api/api-agent.json`.

## 5. Run the automated API checks

In terminal 2, from the repository root:

```powershell
.\venv\Scripts\python.exe -m local_agent api-scan examples/store_api --output reports/api_demo --verify-fix examples/store_api_fixed
```

The agent starts its own temporary servers on selected loopback ports. It does not attach to the browser server on port 8080. Each case is repeated in fresh local application copies; then the same case is run twice on the fixed revision.

Expected findings:

```text
/purchases/{purchase_id}: CONFIRMED_POLICY_VIOLATION; fix confirmed: True
/catalog: CONFIRMED_CONTRACT_VIOLATION; fix confirmed: True
Source unchanged: True
```

Other lines show passing cases for `/purchases`. There are eight generated cases on this fixture. A passing case can print `fix confirmed: False`: the flag only confirms a previously failing case was repaired. It does not mean that a passing case became broken. Inspect `fixed_runs` for the actual fixed-app results.

Check the command's exit code if useful:

```powershell
$LASTEXITCODE
```

Expected: **1**, because the original app has confirmed findings, even though the fixed revision resolves them. Exit 2 indicates a setup gap, inconclusive result or original-source integrity failure. Exit 0 means attempted checks passed, not that the whole app is secure.

## 6. Walk through the report

Open [reports/api_demo/api_report.md](reports/api_demo/api_report.md). Its JSON companion is [reports/api_demo/api_report.json](reports/api_demo/api_report.json).

For the ownership finding, point out:

- The explicit policy: only the creator may read a private purchase.
- Both accounts authenticate as different identities.
- The owner creates and successfully reads a purchase.
- The other account receives the same purchase ID and owner identity with HTTP 200.
- The sequence reproduces in a second run.
- Source candidates point to the request handler and `read_purchase`.
- The fixed revision returns HTTP 403 for the outsider while the owner control still passes.

For the catalog finding, show OpenAPI requiring integer `price_cents` and the faulty response containing string `"12000"`. The fixed response contains integer `12000`.

Show the passing invalid-input cases too: missing item, missing total, wrong item type, wrong total type and total below its declared minimum. They first establish that valid control input is accepted.

Explain:

> A response can have a successful HTTP status and still be wrong. Here, one problem violates an explicit access rule and another violates the response contract. The source locations are investigation hints; the agent does not prove every step of a code-level root cause.

Show operation coverage and limitations. Passwords and session tokens are redacted from HTTP evidence; this is not comprehensive redaction of all sensitive data.

## 7. Reproduce the ownership problem in the browser

Return to `http://127.0.0.1:8080` with Mia's purchase ID still in the field.

1. Select **Leo**.
2. Click **Sign in** so the active token changes.
3. Click **View purchase** for the existing ID.
4. Show HTTP 200 and Mia's `customer-1` owner ID.

That is the visible consequence of the missing ownership check. A schema-valid purchase response is not sufficient evidence that access was authorized.

For the second defect, open `http://127.0.0.1:8080/catalog` and point to the quotation marks around `price_cents`.

## 8. Show the corrected code and app

Compare `examples/store_api/server.py` and `examples/store_api_fixed/server.py`. The relevant ownership fix is:

```python
if obj["owner_id"] != user:
    return 403, {"error": "Forbidden"}
```

The catalog fix changes a quoted string price to an integer. Both fixes were authored in advance as the corrected fixture. The tool verifies them; it did not automatically generate or apply them.

In terminal 3, launch a separate copy of the fixed app:

```powershell
$projectRoot = 'C:\Users\Shashi kiran\Grinding\mini_project'
Set-Location -LiteralPath $projectRoot
$browserDemoPath = Join-Path $projectRoot ('reports\browser_fixed_' + [guid]::NewGuid().ToString('N'))
Copy-Item -LiteralPath (Join-Path $projectRoot 'examples\store_api_fixed') -Destination $browserDemoPath -Recurse
Set-Location -LiteralPath $browserDemoPath
& (Join-Path $projectRoot 'venv\Scripts\python.exe') server.py --port 8081
```

Open `http://127.0.0.1:8081`. Create a new purchase as Mia on this server. Sign in as Leo and read that new ID: expect HTTP 403. Sign back in as Mia and read it: expect HTTP 200. IDs from the faulty server belong to a different database and must not be used as the fixed-app control.

Open `http://127.0.0.1:8081/catalog`: the price should now be a JSON integer.

## 9. Replay the frozen tests against the fixed revision

In terminal 2, from the project root:

```powershell
.\venv\Scripts\python.exe reports/api_demo/replay.py --repo examples/store_api_fixed --plan reports/api_demo/test_plan.json --output reports/api_fixed_replay
$LASTEXITCODE
```

Expected: eight PASS results, no setup gaps, original source unchanged, exit code **0**.

Keep these generated artifacts together:

- `replay.py`: copied workflow runtime.
- `api_support.py`: runtime support and validation code.
- `test_plan.json`: saved cases and OpenAPI expectations.

Replay still needs compatible application configuration and dependencies. It reuses the saved expectations rather than generating new tests from the corrected app's contract.

## 10. Optional: show measured evaluation

```powershell
.\venv\Scripts\python.exe -m evaluation.evaluate --output reports/api_evaluation
```

Open [reports/api_evaluation/evaluation.md](reports/api_evaluation/evaluation.md). Expected fixture results:

| Target | Generated cases | Findings | Fixes confirmed |
| --- | ---: | ---: | ---: |
| Authored faulty store | 8 | 2 | 2 |
| Authored fixed control | 8 | 0 | Not applicable |

The evaluation compares observed findings against separately declared fixture expectations. It reports unexpected and missed findings; it does not define correctness merely by repetition.

Independent third-party evaluation remains **blocked/not evaluated**: GitHub cloning and PyPI access failed in this execution environment. Docker's daemon was also unavailable. These failures are recorded in the evaluation manifest and report. Do not present the authored fixtures as successful independent evaluation or claim a global zero false-positive rate.

## 11. Troubleshooting and presentation boundaries

| Symptom | Action or explanation |
| --- | --- |
| `api-scan` is not recognized | Check you have the current local files, the correct directory and the intended Python interpreter. |
| Port 8080/8081 is occupied | Stop your previous demo server with Ctrl+C or select another port and update the browser URL. |
| Wrong user still appears active | Click Sign in after changing the account selector. |
| Fixed app returns 404 for the demo purchase | Create a fresh purchase on the fixed app; the two servers use separate databases. |
| Scan exits 1 | Expected when the original target contains a confirmed finding. |
| Passing case prints `fix confirmed: False` | It already passed; inspect fixed-run outcome rather than treating that flag as an app failure. |
| Setup gap or inconclusive result | Inspect the report. Do not present it as a confirmed vulnerability. |
| Browser data differs from scan evidence | Manual and automated servers use different copies and randomly generated purchase IDs. |
| Someone asks whether it tests any repository | Explain the supported API shapes, configuration requirements and coverage report. |
| Someone asks whether it uses AI or fixes code | Current strategies are deterministic; this version verifies supplied fixes. |

Stop the manually started servers with Ctrl+C after the demo. The agent terminates its own direct server processes after each case. Local process execution is not an OS sandbox and should be used only with trusted projects.

A fair presentation claim is: “The tool generates and executes selected OpenAPI and configured ownership checks, reproduces concrete violations, records evidence and verifies saved regressions against a corrected revision.”

## Windows file-lock repair and current counts

If an old report contains `WinError 32` for `api_agent_.../service.log` or its temporary repository, it records a cleanup failure from the earlier runtime. The repair preserves results and reports cleanup warnings separately. Restart `start.cmd`, choose 1 and then 6 to generate and open a new report; an already open historical HTML page will not change automatically.

The menu now prints **Cases generated**, **Completed** and **Blocked** separately, followed by passed cases and findings. On the bundled faulty fixture the verified expectation is 8 generated, 8 completed, 0 blocked, 6 passed and 2 confirmed findings. Blocked cases stay visible rather than making the generated test count appear to shrink.

## Reset between presentation attempts

Choose **8 ? Clean up / reset demo apps** to stop the browser demo servers and clean their temporary databases and files. Saved reports, source code and corrected revisions remain intact. Existing browser app tabs stop responding; choose 2 or 3 again to open fresh instances.

Each automated scan already creates and cleans its own copies. You do not need option 8 between scans for correct test results. With unchanged source/configuration and working setup, the demo should consistently generate 8 cases, complete 8, pass 6 and report 2 findings with both supplied fixes verified. Random IDs, session tokens, ports and report timestamps normally change. A new setup problem must be shown as blocked or a warning rather than hidden.
