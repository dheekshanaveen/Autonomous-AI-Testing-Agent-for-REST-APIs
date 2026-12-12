# Judge presentation script: live API testing demonstration

Use this as your speaking script. Estimated presentation time: 8–12 minutes, plus questions. Use the numbered menu throughout; do not run the development pytest suite during the presentation.

## Quick sequence

**Start → 2 → use app → 4 + Enter → 1 → 6 → expose issue in original browser → 3 → demonstrate corrected app → 7 → 0**

The demo is an authored example, not the separate original OrderPulse repository. The corrected revision is supplied in advance. The scanner generates and executes tests; it does not automatically write the fix.

## Before judges arrive

1. Open the outer project folder: `C:\Users\Shashi kiran\Grinding\mini_project`.
2. Double-click `start.cmd`, or open PowerShell there and run ` .\start.cmd `.
3. Keep the terminal large enough to show progress and results. Keep your browser available next to it.
4. Rehearse the sequence once. Confirm the demo finds two issues and fixed replay passes. Exit the rehearsal menu and reopen it for a fresh presentation.
5. Know the three files you may want to show if asked: `examples/store_api/api-agent.json`, `examples/store_api/server.py`, and `examples/store_api_fixed/server.py`.

The menu selects ports automatically and starts the browser apps in temporary copies. Leave it open throughout the presentation. Do not hardcode browser port 8080 for this menu-based demonstration; use the URL it prints/opens.

## Step 1 — Introduce the problem (30–45 seconds)

**Show:** The main menu.

**Say:**

> “An application can start successfully, and its existing tests can pass, while an API still returns incorrect data or exposes another user's private information. Our project generates additional API checks, executes them, repeats observed failures, and saves evidence that a developer can reproduce.”

> “For this demonstration we use a controlled order application with two deliberately introduced defects. We will show normal usage, detect the defects through real HTTP requests, and verify the same saved cases against a corrected revision.”

Do not describe the app as an unfamiliar third-party production repository.

## Step 2 — Show the normal application working (1 minute)

**Do:** Choose **2 — Open faulty application in browser**.

In the browser:

1. Select **Mia**.
2. Click **Sign in**.
3. Leave the item as **Keyboard** and total as **12000** cents.
4. Click **Create purchase**.
5. The purchase ID field fills automatically. Click **View purchase**.
6. Show **HTTP 200**, the purchase ID, and `owner_id: customer-1`.
7. Leave the purchase ID in the field and keep the tab open.

**Say:**

> “The normal customer flow works. Mia signs in, creates a purchase, and views it. The data is stored in SQLite. A successful status tells us the request succeeded, but it does not prove every access rule or response contract is correct.”

Do not click Create purchase again after switching to Leo; that would create Leo's own object instead of testing access to Mia's object.

## Step 3 — Show repository inspection (45 seconds)

**Do:** Return to the terminal. Choose **4 — Inspect a repository**. At the path prompt, press **Enter** to select the demo.

**Show:** Framework, route candidates, source locations and suggested launch command.

**Say:**

> “The inspection reads Python source to identify framework and route candidates and a likely launch command. The running API's OpenAPI description supplies the operation and schema information for test generation.”

> “Accounts and the private-resource rule are explicit configuration. The tool does not infer every business permission from source code.”

If asked, the demo uses the Python standard-library HTTP server. FastAPI inspection is also supported in a limited form; do not call this particular app FastAPI.

## Step 4 — Run the complete automated demonstration (1–2 minutes)

**Do:** Choose **1 — Run complete demo**. Let it finish. It prints progress as each case runs.

**While it runs, say:**

> “First, the agent runs the application's existing baseline tests in a temporary copy. It then starts the API, reads OpenAPI and generates response-contract, invalid-input and configured ownership tests.”

> “Each case runs twice in fresh application copies. The same case is then executed against the supplied corrected revision. This makes the original and corrected results comparable.”

**Show the results:**

```text
Application baseline: PASSED
Cases: 8 | Passed: 6 | Confirmed findings: 2

FOUND: Object ownership at /purchases/{purchase_id}
  Supplied fix: VERIFIED

FOUND: response_contract at /catalog
  Supplied fix: VERIFIED

Original source unchanged: True
```

Wording and spacing may differ slightly; these are the meaningful outcomes.

**Say:**

> “The application's ordinary baseline passed, but two generated checks exposed problems. Six additional cases passed. We report each case's outcome rather than treating every generated input as a bug.”

The two existing baseline tests are limited function-level checks: create/read one's own purchase and reject a negative total. Do not claim they already cover the entire application or browser flow.

## Step 5 — Explain the evidence (2 minutes)

**Do:** Choose **6 — Open latest results in browser**.

### Finding A: object ownership

Find `CONFIRMED_POLICY_VIOLATION` for `/purchases/{purchase_id}`. Expand **Original request and response evidence**.

**Show:**

1. Mia and Leo authenticate with different identities.
2. Mia creates a purchase owned by `customer-1`.
3. Mia can read the correct purchase — the owner control succeeds.
4. Leo can also retrieve that same purchase with HTTP 200.
5. The behavior repeats in the next fresh run.

**Say:**

> “The rule states that purchases are private. The owner is allowed to view the record, but another customer must be denied. The test establishes both identities and the resource's owner, then proves that the outsider received the same private record.”

> “The response can match the JSON schema and still violate access policy. The ownership workflow provides the extra expectation needed to identify that problem.”

Point to source candidates if visible. Explain that these are investigation hints. The diagnosis is based on the observed violation and a strategy template, not an AI proof of a specific source line.

### Finding B: response type

Find `CONFIRMED_CONTRACT_VIOLATION` for `/catalog`. Expand its original evidence.

**Show:** The API returns:

```json
{"item": "Keyboard", "price_cents": "12000"}
```

OpenAPI expects integer `price_cents`, but the value is a string.

**Say:**

> “This request also returns HTTP 200. The contract check finds that its data type is wrong. Such a mismatch can break an API consumer even when the server reports success.”

Do not claim a specific frontend failure was demonstrated; this check proves a response contract mismatch.

Briefly point out the passing malformed-input checks and **Inspection and coverage**. The test set includes missing fields, wrong types and a value below its declared minimum. Coverage remains bounded.

## Step 6 — Reproduce the privacy problem yourself (45 seconds)

**Do:** Return to the original faulty-app tab opened in step 2.

1. Keep Mia's purchase ID in the field.
2. Select **Leo**.
3. Click **Sign in**; changing the selector alone does not switch the token.
4. Click **View purchase**.
5. Show HTTP 200 with Mia's `customer-1` record.

**Say:**

> “This is the same problem outside the automated test. Leo can retrieve a purchase created by Mia. The application runs, but it is enforcing authentication without enforcing the private object's ownership rule.”

## Step 7 — Show the corrected behavior (1 minute)

**Do:** Return to the menu and choose **3 — Open corrected application in browser**.

On the corrected app:

1. Select **Mia**, click **Sign in**, then **Create purchase**.
2. Click **View purchase** and show HTTP 200.
3. Keep this new ID. Select **Leo** and click **Sign in**.
4. Click **View purchase** and show **HTTP 403**.
5. Optionally sign back in as Mia and show she can still read it.

The apps use separate databases. Create a new purchase on the corrected app; do not reuse the faulty app's ID.

**Say:**

> “The corrected revision checks the resource's ownership before returning it. It denies the outsider while preserving legitimate owner access.”

If asked to show code, compare `read_purchase` in the two server files. The supplied fix adds:

```python
if obj["owner_id"] != user:
    return 403, {"error": "Forbidden"}
```

The catalog fix changes a string price to an integer. Both fixes are prepared in the corrected fixture; the tool did not generate or apply them.

## Step 8 — Prove the saved tests pass after the fix (1 minute)

**Do:** Return to the menu and choose **7 — Replay latest saved tests against corrected demo**.

**Show:**

```text
Application baseline: PASSED
Cases: 8 | Passed: 8 | Confirmed findings: 0
All attempted saved checks passed.
Original source unchanged: True
```

**Say:**

> “These are the saved cases from the original scan. Their expectations were not regenerated to fit the corrected application. The same ownership and contract checks now pass, along with the other attempted cases.”

> “This gives the developer a reusable regression test, so the same error can be checked again after later changes.”

Option 7 prints the fixed replay report path. Option 6 continues opening the original comparison report, which also contains corrected-revision evidence; this preserves both sides for discussion.

## Step 9 — State the contribution and limits (30–45 seconds)

**Say:**

> “The implemented contribution is a repeatable workflow: inspect a supported API project, derive selected checks from OpenAPI and configured rules, execute them through HTTP, save evidence and compare the same tests across revisions.”

> “Current support is limited to selected API shapes and a bounded schema validator. Credentials and ownership policies still require configuration. The demonstration uses authored defects; independent third-party evaluation remains incomplete because repository downloads were blocked in the development environment.”

> “The current version executes trusted projects locally. It does not provide a strong OS sandbox, find every vulnerability or automatically repair the source.”

Choose **0** when the presentation is over to stop the menu's demo servers.

## Likely judge questions

| Question | Accurate answer |
| --- | --- |
| Is this a real execution or a prerecorded result? | The menu calls the same scanner. It starts temporary application copies and records live HTTP responses. The example faults are authored, but the observations are executed. |
| What is hardcoded? | The strategy shape and selected status conventions are coded in the agent. The demo users, inputs and private-resource policy are authored/configured. Purchase IDs and tokens are generated at runtime. |
| How does the tool know access is wrong? | The configured policy says the resource is private. The test establishes creator and outsider identities and checks the returned resource. |
| Does OpenAPI detect the ownership problem by itself? | OpenAPI supplies route and schema information. The configured policy and two-user workflow establish the ownership violation. |
| Does it work with a different API? | Menu option 5 accepts another repository. Compatibility depends on supported routes, authentication, configuration and available dependencies. Independent generalization is not yet established. |
| Did you test another repository? | Renamed fixture tests exercise route-name independence. Third-party download/evaluation was attempted but blocked; that is not a successful independent evaluation. |
| Does it use AI? | Current discovery and checking are deterministic. No LLM is required or used in this version. |
| Did it automatically fix the bug? | No. We supplied the corrected revision. It verifies that the original saved tests pass on that revision. |
| Why not just run existing tests? | Existing tests only assess their written assertions. This tool adds selected schema and workflow cases that the demo baseline does not cover. |
| Is replay enough to prove a bug? | Replay proves repeatability. The documented contract or declared policy supplies the reason the behavior is considered wrong. |
| Is no finding equivalent to a secure application? | No. The report states the checks attempted and the remaining coverage limits. |

## If something goes wrong during presentation

- **Browser did not open:** use the URL printed by the menu.
- **Menu disappears:** rerun `start.cmd`; servers from the earlier menu should have been stopped. Start again from option 2.
- **Wrong user seems active:** click Sign in after changing the dropdown.
- **Fixed app returns 404:** create a purchase on the fixed app; its database differs from the original app's database.
- **Scan has a setup gap:** show and explain the setup gap. Do not present it as a confirmed vulnerability.
- **Need to stop:** choose 0. Ctrl+C exits the menu rather than skipping to another presentation step.

If time is short, use **2 → 1 → 6 → 3 → 7** and skip repository inspection and code comparison. Keep the authored-fixture and supplied-fix explanation.

## Reset between presentation attempts

Choose **8 ? Clean up / reset demo apps** to stop the browser demo servers and clean their temporary databases and files. Saved reports, source code and corrected revisions remain intact. Existing browser app tabs stop responding; choose 2 or 3 again to open fresh instances.

Each automated scan already creates and cleans its own copies. You do not need option 8 between scans for correct test results. With unchanged source/configuration and working setup, the demo should consistently generate 8 cases, complete 8, pass 6 and report 2 findings with both supplied fixes verified. Random IDs, session tokens, ports and report timestamps normally change. A new setup problem must be shown as blocked or a warning rather than hidden.
