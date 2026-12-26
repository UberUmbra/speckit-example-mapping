---
description: "Report every Example with its covering tests and pass evidence"
---

# Example Test Report

Implementation is complete only when this report says `PASS`.

## Execution

1. Read the test command and the JUnit XML path from the Example Mapping section of the
   feature's `plan.md`.
2. Delete old JUnit XML results, then run the full test suite. Evidence must come from
   this run.
3. From the project root, run (use `python3` if `python` is unavailable):

```bash
python .specify/extensions/example-mapping/scripts/example_mapping.py report --junit <JUnit XML path or glob>
```

Repeat `--junit` for each result file. The script writes `example-test-report.md` to the
feature directory. If it reports no active feature, add `--feature-dir <feature directory>`.

## Handle the result

| Status | Action |
|--------|--------|
| `FAIL` | Fix the implementation. Change a test only if it contradicts its Example. |
| `NO TEST RESULT` | Write the test, or put the Example ID in its name (`test_ex_001_...`). |
| `SKIPPED` | Enable the test. |
| `NO TEST TASK` | Add a test task for the Example to `tasks.md`. |
| `TASK OPEN` | Finish the task, then mark it `[X]`. |

Repeat from step 2 until the result is `PASS`. If you cannot reach it, tell the user that
implementation is NOT complete and which Examples lack evidence. Never edit the report or
the JUnit XML by hand.

Show the final report table to the user in the completion summary.
