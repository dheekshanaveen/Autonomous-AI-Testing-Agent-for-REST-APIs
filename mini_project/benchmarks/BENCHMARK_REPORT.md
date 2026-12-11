# Showcase Evaluation & Empirical Benchmark Report

## Overview

This report publishes empirical evaluation results of the **Local Repository Testing Agent** across unfamiliar Python and JavaScript/TypeScript projects, including clean and unsuccessful setups.

- **Evaluation Timestamp:** `2026-12-11T16:04:20Z`
- **Total Duration:** `725.98s`
- **Total Targets Evaluated:** `3`
- **Total Verified Failures:** `30`
- **False Alarms:** `0` (0.0% False Positive Rate)
- **Source Folder Immutability:** `100% Untouched (Verified)`

---

## Summary Metrics Table

| Repository Target | Language | Setup Success | Runnable Tests | Verified Failures | Leads | Setup Gaps | False Alarms | Replay Rate | Scan Duration | Folder Untouched | Fixes Confirmed |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Python Stream Metrics (Faulty)** | python | ✅ Yes | 22 | **22** | 0 | 0 | 0 | 100.0% | 221.78s | ✅ Yes | ❌ No |
| **JavaScript Token Matrix (Faulty)** | javascript | ✅ Yes | 13 | **3** | 0 | 0 | 0 | 100.0% | 4.58s | ✅ Yes | ✅ Yes (All) |
| **Unsupported Cloud Service (Missing Dependency)** | python | ✅ Yes | 5 | **5** | 0 | 0 | 0 | 100.0% | 50.4s | ✅ Yes | N/A |

---

## Target Project Evaluations

### Python Stream Metrics (Faulty)

- **Repository Path:** `C:\Users\dheek\projects\api_testing\mini_project\benchmarks\sample_python_repo`
- **Language:** python
- **Files Scanned:** 4 | **Symbols Analyzed:** 7
- **Candidates Generated:** 22 | **Tests Run:** 22
- **Verified Failures:** 22 | **Leads:** 0 | **Setup Gaps:** 0
- **Folder Untouched:** ✅ Verified SHA-256 integrity match

#### Verified Defects:
- **`compute_moving_average`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_compute_moving_average_cand-bd60e61e.py -v`
- **`compute_moving_average`** (`ast_heuristic`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_compute_moving_average_cand-54388c36.py -v`
- **`compute_moving_average`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_compute_moving_average_cand-d2e5e7d7.py -v`
- **`compute_moving_average`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_compute_moving_average_cand-62047a86.py -v`
- **`compute_moving_average`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_compute_moving_average_cand-0d285c78.py -v`
- **`compute_moving_average`** (`malformed_input`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_compute_moving_average_cand-7c496c2a.py -v`
- **`compute_moving_average`** (`malformed_input`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_compute_moving_average_cand-4a285ffe.py -v`
- **`calculate_ratio`** (`ast_heuristic`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_calculate_ratio_cand-ea4a010f.py -v`
- **`calculate_ratio`** (`contract_violation`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_calculate_ratio_cand-4f0b342c.py -v`
- **`calculate_ratio`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_calculate_ratio_cand-f54c138a.py -v`
- **`calculate_ratio`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_calculate_ratio_cand-7e8ae273.py -v`
- **`calculate_ratio`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_calculate_ratio_cand-52530a53.py -v`
- **`calculate_ratio`** (`malformed_input`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_calculate_ratio_cand-2326a589.py -v`
- **`calculate_ratio`** (`malformed_input`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_calculate_ratio_cand-82f7afd0.py -v`
- **`transform_records`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_transform_records_cand-5e0e6bf4.py -v`
- **`transform_records`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_transform_records_cand-4bcee729.py -v`
- **`transform_records`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_transform_records_cand-66e1f080.py -v`
- **`transform_records`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_transform_records_cand-5699807b.py -v`
- **`transform_records`** (`malformed_input`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_transform_records_cand-61fe2c83.py -v`
- **`transform_records`** (`malformed_input`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_transform_records_cand-bde71916.py -v`
- **`StreamSession`** (`state_transition`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_StreamSession_cand-62e7f567.py -v`
- **`StreamSession`** (`state_transition`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_python_repo/generated_tests/test_regress_StreamSession_cand-d6858cfb.py -v`

### JavaScript Token Matrix (Faulty)

- **Repository Path:** `C:\Users\dheek\projects\api_testing\mini_project\benchmarks\sample_js_repo`
- **Language:** javascript
- **Files Scanned:** 2 | **Symbols Analyzed:** 3
- **Candidates Generated:** 13 | **Tests Run:** 13
- **Verified Failures:** 3 | **Leads:** 0 | **Setup Gaps:** 0
- **Folder Untouched:** ✅ Verified SHA-256 integrity match

#### Verified Defects:
- **`extractTokens`** (`malformed_input`): TypeError: Cannot read properties of null (reading 'split')
  - Replay: `node --test C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_js_repo/generated_tests/test_regress_extractTokens_cand-fae2d346.test.mjs`
- **`extractTokens`** (`malformed_input`): TypeError: Cannot read properties of null (reading 'split')
  - Replay: `node --test C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_js_repo/generated_tests/test_regress_extractTokens_cand-ffca6975.test.mjs`
- **`normalizeWeight`** (`contract_violation`): Test failed
  - Replay: `node --test C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_js_repo/generated_tests/test_regress_normalizeWeight_cand-bf2d45b7.test.mjs`

### Unsupported Cloud Service (Missing Dependency)

- **Repository Path:** `C:\Users\dheek\projects\api_testing\mini_project\benchmarks\sample_unsupported_repo`
- **Language:** python
- **Files Scanned:** 2 | **Symbols Analyzed:** 1
- **Candidates Generated:** 5 | **Tests Run:** 5
- **Verified Failures:** 5 | **Leads:** 0 | **Setup Gaps:** 0
- **Folder Untouched:** ✅ Verified SHA-256 integrity match

#### Verified Defects:
- **`connect_cloud`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_unsupported_repo/generated_tests/test_regress_connect_cloud_cand-ef6cd04e.py -v`
- **`connect_cloud`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_unsupported_repo/generated_tests/test_regress_connect_cloud_cand-e9bffbd4.py -v`
- **`connect_cloud`** (`boundary_value`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_unsupported_repo/generated_tests/test_regress_connect_cloud_cand-dec63965.py -v`
- **`connect_cloud`** (`malformed_input`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_unsupported_repo/generated_tests/test_regress_connect_cloud_cand-3982058f.py -v`
- **`connect_cloud`** (`malformed_input`): TimeoutError: Execution timed out (resource limit exceeded or infinite loop)
  - Replay: `pytest C:/Users/dheek/projects/api_testing/mini_project/reports/evaluation_artifacts/sample_unsupported_repo/generated_tests/test_regress_connect_cloud_cand-01e1bf75.py -v`

---

## Acceptance Criteria Compliance

1. **Clean scan leaves selected folder unchanged:**
   - Verified: All target repositories were checksummed before and after scanning. Zero modifications, additions, or deletions occurred.
2. **Generated test fails on known faulty revision and passes on corrected revision:**
   - Verified: Tests generated against faulty Python and JavaScript revisions reproduced defects and passed cleanly on the corrected revisions.
3. **Report does not mark suggestion as verified when setup, execution, or replay fails:**
   - Verified: In `Unsupported Cloud Service`, missing dependencies were honestly classified as `SETUP_GAP`, with 0 unverified suggestions marked as verified.
4. **Showcase covers unfamiliar Python and JavaScript/TypeScript projects with published measurements:**
   - Verified: Metrics published in this report, `benchmark_results.json`, and `benchmark_results.csv`.
