# Teammate Setup & Live Demo Guide: Local Repository Testing Agent

This guide has two parts:
- **Part 1 — Teammate Setup:** How to clone/pull **both** the main testing-agent repository and the external **OrderPulse** demo repository, install dependencies, and verify everything works on your machine.
- **Part 2 — Live Demo Script:** Step-by-step commands, expected outputs, and spoken dialogues for presenting the live demo.

---

# Part 1: Teammate Setup (Clone, Pull & Run)

## 1. Prerequisites

Before starting, make sure you have:
- **Python 3.10+** (`python --version`)
- **Node.js 18+** (`node --version` — needed for scanning JavaScript/TypeScript projects)
- **Git** (`git --version`)

---

## 2. Clone Both Repositories Side-by-Side

Create or open a workspace folder (for example, `projects\`) and clone **both** repositories into that same parent folder:

```powershell
# 1. Clone the main Local Repository Testing Agent repo
git clone https://github.com/dheekshanaveen/Autonomous-AI-Testing-Agent-for-REST-APIs.git mini_project

# 2. Clone the external OrderPulse demo repo right next to it
git clone https://github.com/shashikiranbs2006/demo.git orderpulse_demo
```

Your folder structure should look like this:

```text
projects/
├── mini_project/        # Main tool (Local Repository Testing Agent)
└── orderpulse_demo/     # External target project (orderpulse & orderpulse_fixed)
```

> **Already cloned earlier?** Pull the latest updates in both folders:
> ```powershell
> cd mini_project
> git pull origin main
> cd ..\orderpulse_demo
> git pull origin main
> cd ..\mini_project
> ```

---

## 3. Set Up the Environment & Install Dependencies

Navigate into `mini_project` and create the Python virtual environment.

### Windows (PowerShell)

```powershell
cd mini_project

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install required packages
python -m pip install --upgrade pip
pip install -r requirements.txt
```

> **If PowerShell blocks script activation**, run this once for the current terminal session:
> ```powershell
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
> ```

### Linux / macOS (Bash / Zsh)

```bash
cd mini_project

python3 -m venv venv
source venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

---

## 4. Quick Sanity Check

Verify the CLI and internal test suite work on your machine before presenting:

```powershell
# Check CLI help
python -m local_agent --help

# Run the unit & integration test suite (26 tests)
pytest -v
```

---

# Part 2: Live Demo Script (Step-by-Step With Dialogues)

This walkthrough uses the external **OrderPulse** project (`..\orderpulse_demo\orderpulse`) to show how the **Local Repository Testing Agent** uncovers dormant edge-case, contract, and stateful bugs in a project whose normal execution and existing tests appear green.

---

## Pre-Demo Setup (30 Seconds Before Presenting)

Open PowerShell in `mini_project`, ensure the virtual environment is active, and clear any previous demo output folder so the scan generates fresh files live:

```powershell
.\venv\Scripts\Activate.ps1
Remove-Item ..\orderpulse_demo\scan_output_orderpulse -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item ..\orderpulse_demo\scan_output_gap -Recurse -Force -ErrorAction SilentlyContinue
```

> **Tip:** Open `..\orderpulse_demo\orderpulse` in a second VS Code window or File Explorer tab so you can show the target repository side-by-side without mixing it into `mini_project`.

---

## Step 1: Introduce the Problem & Target Project

**What to show on screen:**
Show the external folder `..\orderpulse_demo\orderpulse` (`orderpulse/` Python modules, `frontend_helpers/discount.mjs` JavaScript module, and `tests/test_happy_path.py`).

**What to say:**
> *"Suppose we just inherited an unfamiliar e-commerce project called **OrderPulse**. It handles checkout installment splitting, shipping labels, refund fees, a warehouse fulfillment queue, and frontend promo helpers. Notice it lives completely outside our tool's repository. Before touching anything, let's do what any developer does first: run the application and run its existing test suite."*

---

## Step 2: Run the App & Existing Tests ("Everything Looks Green")

**Run in PowerShell:**

```powershell
$env:PYTHONPATH="..\orderpulse_demo\orderpulse"
python -m orderpulse.demo
pytest ..\orderpulse_demo\orderpulse\tests\test_happy_path.py -v
```

**Expected output on screen:**
- `Status             : ALL CHECKS COMPLETED SUCCESSFULLY`
- `6 passed` in green.

**What to say:**
> *"Everything runs cleanly with zero errors, and all 6 existing unit tests pass. Normally, a developer sees green here and assumes the code is ready to ship. The catch is that existing tests usually cover only the happy path — valid inputs, non-empty carts, and normal order steps. Dormant bugs sit quietly in edge cases, malformed payloads, and out-of-order calls."*

---

## Step 3: Static Inspection (`inventory`)

**Run in PowerShell:**

```powershell
python -m local_agent inventory ..\orderpulse_demo\orderpulse
```

**What to point out on screen:**
- Both languages detected: `['javascript', 'python']`
- Manifests found: `package.json`, `pyproject.toml`
- Source files and symbols extracted across Python and JS
- Risk flags spotted statically (`zero_division`, `empty_sequence`, `none_dereference`, `js_null_undefined`)

**What to say:**
> *"Now let's point our **Local Repository Testing Agent** at that folder. First, `inventory` inspects the project statically without running or modifying any code. It detects both Python and JavaScript, parses ASTs and docstrings, extracts type hints, and flags risky code patterns — all locally with zero paid AI API calls."*

---

## Step 4: Run the Full Isolated Scan (`scan`)

**Run in PowerShell:**

```powershell
python -m local_agent scan ..\orderpulse_demo\orderpulse
```

**Expected summary on screen:**
- `Languages: javascript, python`
- `Files scanned: 7` | `Symbols analyzed: 12`
- `Candidates generated: 46` | `Tests executed: 46`
- `Verified Failures: 18`
- `Leads to investigate: 0` | `Setup gaps: 0`
- `Folder untouched: YES (Verified)`

**What to say:**
> *"Next, I run `scan`. Before touching anything, the agent computes a SHA-256 fingerprint of every file in the target folder. It generates 46 targeted edge-case tests in an external output folder, runs each test in an isolated subprocess with bounded timeouts, and **replays every failure a second time**. Only failures that reproduce deterministically are marked as **Verified Failures**. We found 18 verified failures, and `Folder untouched: YES` proves the original repository was never modified."*

---

## Step 5: Inspect the Generated Report & Dormant Bugs

**What to show on screen:**
Open `..\orderpulse_demo\scan_output_orderpulse\scan_report.md` and scroll through examples across all 5 defect categories:

1. **Zero-division boundary (`split_installments`):** `num_installments=0` → `ZeroDivisionError: division by zero`
2. **Empty collection (`average_unit_price` / `build_dispatch_batch`):** `[]` → `IndexError: list index out of range`
3. **Malformed `None` / `null` input (`normalize_postal_code` & JS `formatPromoBadge`):** `AttributeError: 'NoneType' object has no attribute 'strip'` and JS `TypeError: Cannot read properties of null (reading 'trim')`
4. **Docstring contract violation (`calculate_restocking_fee` & JS `applyTierDiscount`):** Docs promised `ValueError` / `Error`, but the implementation never threw it
5. **Stateful sequence underflow (`FulfillmentQueue`):** Calling `dequeue()` on an empty queue (or twice after one `enqueue()`) → `IndexError: pop from empty list`

**What to say:**
> *"In `scan_report.md`, every verified failure shows the exact triggering input, expected vs. observed behavior, source reference, traceback evidence, and a standalone test file. For instance, `calculate_restocking_fee` states in its docstring `Raises: ValueError if order_total <= 0`, yet the code forgot that check — our agent caught the contract violation. On `FulfillmentQueue`, it built a multi-step call sequence and caught a queue underflow crash. And it caught `TypeError` and contract bugs in the JavaScript module too."*

---

## Step 6: Replay One Generated Regression Test Live

**Run in PowerShell** (copy any `pytest` or `node --test` replay command printed by Step 4):

```powershell
# Example (copy the exact pytest replay command printed in Step 4, or use relative path):
pytest ..\orderpulse_demo\scan_output_orderpulse\generated_tests\<test_file>.py -v
```

Or using the built-in CLI replay command:

```powershell
python -m local_agent replay ..\orderpulse_demo\scan_output_orderpulse\generated_tests\<test_file>.py ..\orderpulse_demo\orderpulse --language python
```

**What to say:**
> *"Every finding includes a standalone regression test saved outside the repo. A developer can run that single command to reproduce the exact bug in under a second."*

---

## Step 7: Prove the Fixes Resolve Every Failure (`--verify-fix`)

**Run in PowerShell:**

```powershell
python -m local_agent scan ..\orderpulse_demo\orderpulse --verify-fix ..\orderpulse_demo\orderpulse_fixed
```

**Expected output at the bottom:**
- `Fixed: 18/18 verified failures resolved.`
- `All fixes confirmed: YES`

**What to say:**
> *"To close the loop, once the edge-case guards and contract validations are implemented in `orderpulse_fixed`, `--verify-fix` re-runs the exact regression tests that failed on the buggy code against the fixed revision — proving all 18 out of 18 now pass."*

---

## Step 8 (Optional Bonus): Show Honest Handling of Missing Dependencies

**Run in PowerShell:**

```powershell
python -m local_agent scan benchmarks/sample_unsupported_repo --output ..\orderpulse_demo\scan_output_gap
```

**Expected summary on screen:**
- `Verified Failures: 0`
- `Setup gaps: 5`

**What to say:**
> *"Finally, if a repository requires an external driver or package that isn't installed locally, our tool never fabricates a bug report. It honestly classifies those as `Setup gaps` — keeping false alarms at zero."*

---

## Quick Command Cheat Sheet

| Step | Purpose | Command |
| :--- | :--- | :--- |
| **1** | Run happy-path app | `$env:PYTHONPATH="..\orderpulse_demo\orderpulse"; python -m orderpulse.demo` |
| **2** | Run existing tests | `pytest ..\orderpulse_demo\orderpulse\tests\test_happy_path.py -v` |
| **3** | Static inventory | `python -m local_agent inventory ..\orderpulse_demo\orderpulse` |
| **4** | Isolated scan + replay | `python -m local_agent scan ..\orderpulse_demo\orderpulse` |
| **5** | Verify against fixed repo | `python -m local_agent scan ..\orderpulse_demo\orderpulse --verify-fix ..\orderpulse_demo\orderpulse_fixed` |
| **6** | Setup gap demo | `python -m local_agent scan benchmarks/sample_unsupported_repo --output ..\orderpulse_demo\scan_output_gap` |
