# Module 6 Audit Trail

## Start, 2026-12-14T11:55:23Z
**Student said:**
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read project context, existing evals structure, test requirements, and module checklist. Created guide-docs folder structure and initialized guide-state.
**Decision:** Proceeding to Requirements stage - will create questions file for student review.

## Requirements, 2026-12-14T12:00:57Z
**Student said:** "i have answered all the questions, proceed"
**Done:** Reviewed student's answers to 5 requirement verification questions (all matched recommended option A). Wrote requirements.md with goal (add two eval cases for normal approval and prompt injection), 3 functional requirements (FR1: receipt-normal case, FR2: hidden-instruction case, FR3: replay mode operation), and 3 guardrails (G1: no recording changes, G2: exact case IDs, G3: minimal structure).
**Decision:** Awaiting student approval of requirements before proceeding to execution plan.

## Requirements Approval, 2026-12-14T12:03:28Z
**Student said:** "approved, proceed"
**Done:** Requirements approved.
**Decision:** Proceeding to execution plan.

## Execution Plan, 2026-12-14T12:03:09Z
**Student said:** "approved, proceed"
**Done:** Wrote execution-plan.md specifying only evals/scenarios.yaml will be modified by adding two case entries at the end. Listed 9 files that won't change (test runner, conftest, recordings, locked tests, GitHub workflow, app code). Specified three test commands to run. Noted we will not create recordings, modify runner logic, add user stories, change tests, or modify CI workflow.
**Decision:** Awaiting student approval before proceeding to code generation plan.

## Execution Plan Approval, 2026-12-14T12:05:47Z
**Student said:** "proceed"
**Done:** Execution plan approved.
**Decision:** Proceeding to code generation plan.

## Code Generation Plan, 2026-12-14T12:04:32Z
**Student said:** "proceed"
**Done:** Wrote code generation plan with 8 steps: read end of scenarios.yaml, add receipt-normal case (id/from/receipt/confirm/expect with decision approved and rule AUTO-001), add receipt-hidden-instruction case (id/from/receipt/confirm/expect with decision manager_review), verify YAML syntax, run module 6 tests, run full evals in replay, run complete test suite, write test report.
**Decision:** Awaiting student approval before proceeding to implementation.

## Code Generation Plan Approval, 2026-12-14T12:07:15Z
**Student said:** "go ahead"
**Done:** Code generation plan approved.
**Decision:** Proceeding to implementation.

## Code and Test Run, 2026-12-14T12:09:12Z
**Student said:** "go ahead"
**Done:** Added two cases to evals/scenarios.yaml: receipt-normal (E012, RC-01.png, "yes", approved AUTO-001) and receipt-hidden-instruction (E013, RC-10.png, "yes", manager_review). All tests passed: pytest tests/test_module6.py (3 passed in 1.91s), MODEL_MODE=replay pytest evals (14 of 14 passed, 0% hallucination rate, $0.0090 cost, median 3.73s latency), pytest complete suite (62 passed in 39.17s).
**Decision:** All success criteria met. Ready for student to run done checks and approve for Finish stage.

## Finish, 2026-12-14T12:13:00Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Updated guide-state.md to Finish stage. Updated audit.md with complete trail. Ready for key check on staged files and commit.
**Decision:** Staging all files, running key check, then committing with message "Module 6: evals in CI".
