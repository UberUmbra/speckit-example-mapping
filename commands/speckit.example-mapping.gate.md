---
description: "Check Stories, Rules, Examples, and Questions before the next phase starts"
---

# Example Mapping Gate

## Execution

Determine the event name from the hook that triggered this command (for example
`after_specify` or `before_plan`). If the user ran it directly, use the latest phase
that has an artifact: `spec`, `plan`, or `tasks`.

From the project root, run (use `python3` if `python` is unavailable):

```bash
python .specify/extensions/example-mapping/scripts/example_mapping.py gate <event_name>
```

The script finds the active feature through `SPECIFY_FEATURE_DIRECTORY` or
`.specify/feature.json`. If it reports no active feature, add
`--feature-dir <feature directory>`.

## Handle the result

**Unresolved Questions.** Only the user can resolve these:

1. Ask the user every `OPEN` Question, with a proposed default for each. Wait for answers.
2. Set the status to `ANSWERED` and record the answer, or to `ASSUMPTION` if the user
   accepted the default. Never set either one without the user's reply.
3. Replace the matching `[NEEDS CLARIFICATION]` marker, and update every Story, Rule,
   and Example the answer affects.

Before asking, copy any answers already recorded under `## Clarifications` into the
matching Questions.

**Other errors.** Fix the artifact that caused them. Do not delete an Example, a Rule, or
a Question to make the gate pass.

**Warnings.** Review each one:

- "reads like a rewrite" or "one-to-one": restate the Rule as a durable obligation, or
  merge or split Rules. Keep it only if it is a genuine obligation, and tell the user why.
- "executed by no Example": link an existing Example or add one. If neither makes sense,
  list the Rule in the plan with how it will be verified.
- "repeats": reuse the named Example.
- "use realistic real-world values": replace the synthetic value, unless it is genuine.
- Scope warnings: review whether the Rule, Question, or Example belongs under a Story
  or spans Stories. Example links are evidence, not proof, of a Rule's scope.

Re-run the script after each round of fixes.

**STOP on failure.** While the script exits non-zero, do not start or continue the next
phase. For `before_plan`, `before_tasks`, and `before_implement`, end the core command
here and report what blocks it. If the script cannot run (exit code 2, or no Python),
report that the gate was not checked. Do not report it as passed.

## After `before_tasks` passes

Older Spec Kit releases read the core tasks template from a fixed path. If the core
command does not get its tasks template from its setup script, use
`.specify/extensions/example-mapping/templates/tasks-template.md` as the structure for
`tasks.md`, unless `.specify/templates/overrides/tasks-template.md` exists.
