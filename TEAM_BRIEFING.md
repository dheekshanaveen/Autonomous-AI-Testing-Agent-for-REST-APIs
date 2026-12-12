# Team briefing: API testing and regression verification agent

Use this briefing to understand the implemented project and divide the presentation between four members.

## Project summary

Our project is an automated REST API testing and regression verification agent. It inspects a local Python API repository, reads its OpenAPI specification, generates selected test cases, and executes real HTTP requests. It checks response contracts, invalid-input handling, and configured object ownership rules. It repeats tests to establish reproducibility, saves execution evidence, and reruns the same tests against a corrected revision to verify the fix.

The current implementation is **deterministic and rule based**. It does not use an LLM.

## Problem being solved

An application can run normally and pass its existing tests while still returning incorrect data or exposing private information.

Our tool adds checks that the existing tests may have missed. It produces reproducible evidence rather than only saying that something looks suspicious.

## System workflow

```text
Local repository
      |
      v
Static inspection
      |
      v
OpenAPI + project configuration
      |
      v
Test generation
      |
      v
Real HTTP execution in temporary copies
      |
      v
Repeated execution and classification
      |
      v
Evidence report + saved test cases
      |
      v
Verification against corrected revision
```

## Technical terms

| Term | Meaning in our project |
| --- | --- |
| Static analysis | Reads Python source using an Abstract Syntax Tree (AST) to identify framework, route and entry-point candidates. |
| OpenAPI specification | Describes API operations, request structures and expected responses. |
| Test oracle | The rule used to decide whether a result is correct: a schema requirement or configured ownership policy. |
| Contract testing | Checks whether an API response matches its documented status and supported schema constraints. |
| Negative testing | Sends invalid inputs and checks whether the application rejects them appropriately. |
| Stateful workflow testing | Executes connected actions, such as login, create purchase, and retrieve purchase. |
| Regression verification | Runs the same saved test against corrected code to check whether the original issue is resolved. |

## What the demonstration finds

The bundled store app has two deliberately introduced defects:

1. **Broken Object Level Authorization (BOLA).** Mia creates a private purchase. Leo can retrieve it even though he is a different user. Authentication succeeds, but the application misses the ownership check.
2. **Response schema violation.** `/catalog` promises an integer price but returns `"12000"` as a string. HTTP 200 indicates success, yet the response violates its contract.

The app's **two existing baseline tests pass**, because they do not cover these behaviors.

## Where the eight generated cases come from

The agent contains predefined testing strategies. It applies those strategies to the app's OpenAPI document and configuration:

- One ownership workflow.
- Two response-contract cases.
- Five invalid-input cases: missing item, missing total, wrong item type, wrong total type, and total below its minimum.

Eight is the result for this example, not a fixed count for every application.

With unchanged example code, configuration and working setup, the faulty fixture should produce eight completed cases, six passes and two confirmed findings. The supplied corrected fixture should pass all eight cases.

## What is real and what is prepared

- The application, users, example data, defects and corrected revision are prepared demonstration fixtures.
- Test execution is live: servers start, HTTP requests execute, and database records are created.
- Findings and reports are generated from the observed responses.
- Corrected code is supplied beforehand. **The agent verifies fixes; it does not automatically write them.**
- Fresh application copies reduce interference between runs. They are not an OS security sandbox.
- IDs, session tokens, ports and report timestamps can change between runs without changing the expected test outcomes.

The main project is the outer `Grinding\mini_project` folder. The current API demonstration uses `examples/store_api` and `examples/store_api_fixed` inside it. The separate original `Grinding\orderpulse_demo` repository is an older helper-based demonstration, not the API target used here.

## Four-member presentation division

| Member | Responsibility | What to explain |
| --- | --- | --- |
| 1 | Problem and objective | Why passing ordinary tests is insufficient and what additional evidence the tool produces. |
| 2 | Architecture | AST inspection, OpenAPI, configuration, test oracles and test generation. |
| 3 | Live demonstration | Use the app, run the scan, open the report, show corrected behavior and replay saved tests. |
| 4 | Results and limitations | Repeated execution, evidence, fix verification, supported scope and unfinished evaluation. |

## Live demo sequence

Start from the project folder:

```powershell
.\start.cmd
```

Then use the menu:

1. Choose **2**: open the faulty app. Sign in as Mia, create a purchase and view it.
2. Choose **1**: run the baseline, generated API checks and supplied-fix verification.
3. Choose **6**: open the generated browser report and explain the two findings.
4. Return to the faulty app, sign in as Leo and view Mia's purchase ID to demonstrate the privacy problem.
5. Choose **3**: open the corrected app. Create a new purchase there as Mia, then sign in as Leo and show HTTP 403 for that new ID.
6. Choose **7**: replay saved tests against the corrected demo; all attempted cases should pass.
7. Choose **0** when finished. Option **8** resets browser demo apps between attempts while keeping saved reports.

For exact speaking lines, see [JUDGES_PRESENTATION.md](JUDGES_PRESENTATION.md). For detailed actions and troubleshooting, see [DEMO_GUIDE.md](DEMO_GUIDE.md).

## Closing statement

> Our contribution is an integrated workflow that turns supported API contracts and configured access rules into executable checks, reproducible findings, and saved regression tests.

## Limits to state honestly

Independent third-party API evaluation remains incomplete. Do not claim universal vulnerability detection, automatic repair, or that these testing techniques are entirely new. Supported repository layouts, authentication flows, schema validation and test generation remain bounded.
