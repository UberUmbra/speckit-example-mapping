---
description: "List the project's existing Examples so a new specification can reuse them"
---

# Example Dataset

Runs as the `before_specify` hook. It prepares context for the specification and does
not create a branch, a directory, or a file.

## Shared personas

Before creating a feature, read `.specify/memory/personas.md`. If it is missing, stop
the current `/speckit.specify` command and ask the user to run
`/speckit.example-mapping.personas` first (or `/speckit-example-mapping-personas`
when the integration uses skill names). Do not create personas from assumptions.

Use the shared personas when identifying who benefits from each Story. Reference their
human-readable aliases in the Story's **Personas** field, exactly as defined in the
shared file; do not copy their definitions into the feature specification. If no
existing persona fits, ask the user to clarify or confirm an update to the shared
file before proceeding.

## Execution

From the project root, run (use `python3` if `python` is unavailable):

```bash
python .specify/extensions/example-mapping/scripts/example_mapping.py dataset
```

If Python is unavailable, read the Examples throughout every `specs/*/spec.md`
instead, and tell the user that the Example Mapping gates cannot run.

## Use the result while writing the specification

- Keep each Story's Rules, Examples, Questions, and edge cases together. Put only
  cross-Story Rules and Questions in epic-level sections. Preserve the Example
  Mapping structure even if the core template does not list it.
- **Reuse first.** If an existing Example fits, copy its subsection with the same ID and
  the same Data, set **Dataset** to `REUSED`, and link it to this feature's own Stories
  and Rules. If it needs more Data, keep the ID and set `EXTENDED`. Define it once
  under one of its Stories and reference it by ID from the others.
- Otherwise start new IDs from the printed "Next unused Example ID" and set `NEW`.
- Take real-world data from the user's description where possible. Never use synthetic
  values such as "foo" or "user1".
- Write Rules (`FR-###`) as obligations that hold beyond the Examples. Never rewrite a
  Story or an Example as a Rule.
- Record every ambiguity as an `OPEN` Question. Do not settle it silently with a guess.
  When the limit on `[NEEDS CLARIFICATION]` markers is reached, record the remaining
  ones as `OPEN` Questions with a proposed default. Include affected Story IDs.
