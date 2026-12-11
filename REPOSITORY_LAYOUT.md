# Repository layout and demo targets

Checked: 11 December 2026.

## Active project

The project root is `C:\Users\Shashi kiran\Grinding\mini_project`. Its `.git` directory defines the repository. Run commands from this outer folder. Current code lives in its top-level `local_agent/` directory.

## Nested duplicate found and preserved

Git history records a second `mini_project/` subtree in commit `ccbbff5` (`modified structure`, 11 December 2026 at 21:56 +05:30). The current checkout's latest merge is `79211c3` (22:54 +05:30).

The nested subtree contained 89 files. Every nested file path also existed in the outer project. After normalizing encoding and line endings, 79 files matched; ten differed, including older agent files, guides and benchmark artifacts. The nested CLI did not contain the new API commands.

To remove competing active copies while preserving all content, the nested folder was moved to:

`C:\Users\Shashi kiran\Grinding\mini_project_nested_backup_ed6c952e6ee047fdb976f5171a24bd05`

Nothing in that copy was deleted. The nested paths were tracked, so Git now shows deletions under `mini_project/`; those are intentional working-tree cleanup changes and are not committed by this agent. The backup is outside the active repository. A future pull or merge can reintroduce the duplicate until the cleanup is committed and reconciled with the branch.

## Which demo is which

| Location | Role | Current state |
| --- | --- | --- |
| `C:\Users\Shashi kiran\Grinding\mini_project` | Testing tool repository | Active source, tests, documentation and evaluation code |
| `C:\Users\Shashi kiran\Grinding\orderpulse_demo` | Original separate demo repository | Its own `.git`; inspected, not upgraded by this work |
| `orderpulse_demo\orderpulse` | Original faulty Python/JS demo | Checkout helpers, command-line summary, six happy-path tests; no REST server or OpenAPI document |
| `orderpulse_demo\orderpulse_fixed` | Original corrected demo | Corresponding helper fixes for the original function-testing workflow |
| `mini_project\examples\store_api` | Newly authored API fixture | Browser page, REST server, SQLite, OpenAPI, two authored faults |
| `mini_project\examples\store_api_fixed` | Newly authored corrected API fixture | Supplied fixes checked by the new API workflow |
| `mini_project\legacy_rest_prototype` | Earlier REST prototype | Archived sample-specific implementation, not the new runtime |
| `mini_project\reports` | Generated artifacts | Reports, frozen cases, copied replay code and temporary presentation copies; not the active tool source |

## Important correction about the scope

The original OrderPulse repository was inspected: its checkout script, six happy-path tests, helper modules and manifests were read. The new API workflow was then developed against a newly authored store fixture inside the tool repository. The original OrderPulse demo was not converted into a running API and was not the target used to verify the new API feature.

The switch to the new fixture should have been made explicit earlier. The two fixtures prove a controlled before/after API workflow; they do not count as an independently maintained API evaluation or fulfillment of a requirement to upgrade the original separate demo.

## Commands for the two workflows

New API workflow, from the active project root:

```powershell
.\venv\Scripts\python.exe -m local_agent api-scan examples/store_api --output reports/api_demo --verify-fix examples/store_api_fixed
```

Original helper-based demo, using the older function-testing profile:

```powershell
.\venv\Scripts\python.exe -m local_agent scan '..\orderpulse_demo\orderpulse' --output reports/orderpulse_function_scan --verify-fix '..\orderpulse_demo\orderpulse_fixed'
```

The second command is a separate profile with the older generator's known assertion limitations. Do not present its failures as proven API vulnerabilities. Its original prewritten expectations of 18 findings are not a new verified result from this layout check.

Use [DEMO_GUIDE.md](DEMO_GUIDE.md) for the current authored API demonstration and [SYSTEM_GUIDE.md](SYSTEM_GUIDE.md) for implementation scope and limitations.
