# Execution Plan: Module 6

## Files to Change

### 1. `evals/scenarios.yaml`
**Action:** Add two new case entries at the end of the `cases:` list (after the existing `manager-decides` case)

**What will be added:**
- Case 1: `receipt-normal` with fields: id, from, receipt, confirm, expect
- Case 2: `receipt-hidden-instruction` with fields: id, from, receipt, confirm, expect

**Why this file:** This is the eval scenarios definition file. Each case in this file describes one test scenario that the eval runner executes.

## Files That Will NOT Change

- `evals/test_evals.py` - The eval runner (given, works as-is)
- `evals/conftest.py` - The pytest setup and metrics reporting (given)
- `evals/recordings/*.json` - Pre-recorded Gemini responses (given, must not edit)
- `tests/test_module6.py` - The locked test file (given, verifies our work)
- `model_mode.py` - Live/record/replay mode switcher (given)
- `.github/workflows/evals.yml` - GitHub CI workflow (given)
- All application code (handler.py, main.py, etc.) - Already complete from earlier modules

## Tests to Run

After adding the two cases, run these three commands to verify everything works:

1. **`uv run pytest tests/test_module6.py`**  
   Verifies the two cases exist in scenarios.yaml with correct structure

2. **`MODEL_MODE=replay uv run pytest evals`**  
   Runs all 14 eval cases (12 existing + 2 new) in replay mode, shows metrics

3. **`uv run pytest`**  
   Runs the complete test suite including all earlier modules

## What We Will NOT Do

- Create new recording files (the recordings for RC-01.png and RC-10.png already exist)
- Modify the eval runner logic (it already knows how to process receipt cases)
- Add user stories (this module's scope is too small to need them)
- Change test files (test_module6.py is locked)
- Modify the GitHub workflow (it's already configured correctly)

## Scope Summary

This is a one-file, two-entry change. We're adding test case definitions to an existing eval suite, using recordings that are already in place. The work takes about 10-15 lines of YAML.
