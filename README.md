# Spec Kit Example Mapping Extension

Adds [Example Mapping](https://cucumber.io/blog/bdd/example-mapping-introduction/)
to Spec Kit. You keep using `/speckit.specify`, `/speckit.plan`, `/speckit.tasks`, and
`/speckit.implement`. The extension replaces their templates and checks the result
through hooks.

## Install

Requires Spec Kit 0.3.2 or later, and Python 3.9 or later on `PATH`.

```bash
# From a local checkout
specify extension add --dev /path/to/speckit-example-mapping

# From a release archive
specify extension add example-mapping --from <release ZIP URL>
```

## Project setup

After `/speckit.constitution` and before the first `/speckit.specify`, run:

```text
/speckit.example-mapping.personas
```

Skill-based integrations use `/speckit-example-mapping-personas` instead.

Define the project's personas with the agent. The command writes the shared
`.specify/memory/personas.md` file alongside the constitution, with distinct,
human-readable aliases such as `Returning Shopper`. Run this setup once per project;
revisit the command to refine personas with the user's agreement as the project
evolves. Keep aliases stable across specifications; if an alias changes, update its
existing references as well.

Each specification reads the shared file and references the relevant persona aliases
in each Story rather than copying the persona definitions. If a persona is missing
or does not fit, resolve that with the user before writing the feature.

## Artifacts

| Artifact | ID | Meaning |
|----------|----|---------|
| Story | `US1` (`User Story 1`) | A prioritized slice of user value |
| Persona | `Returning Shopper` | A shared representation of a person or role served by the project |
| Rule | `FR-001` | A durable system obligation, not a rewritten Story or Example |
| Example | `EX-001` | An acceptance scenario with real-world data |
| Question | `QU-001` | An ambiguity that only the user can settle |

Stories and Rules use Spec Kit's own IDs, so core commands such as `/speckit.tasks` and
`/speckit.analyze` understand them.

### Story cohesion

Each Story contains its own Rules, Examples, Questions, edge cases, and applicable
entities, outcomes, and assumptions. Only cross-Story concerns belong in the epic-level
sections. Examples are the independent tests: define a shared Example once under one of
its Stories, list all its Stories in its `Stories` field, and reference its ID from the
others. Include affected Story IDs in each Question's `Affects` field.

The plan separates shared technical design from a subsection for each Story. Each
Story's design identifies its Rules and Examples; its tasks include its own design,
implementation, fixtures, and Example tests. Shared setup and foundational tasks are
reserved for cross-Story work.

## What happens in each phase

| Phase | Before | After |
|-------|--------|-------|
| `/speckit.specify` | Reads shared personas and lists existing Examples for reuse | Checks the mapping and asks you every open Question |
| `/speckit.clarify` | | Copies your answers into the Questions and checks again |
| `/speckit.plan` | Blocks until every Question is resolved | Checks that every Story, Rule, and Example is planned |
| `/speckit.tasks` | Blocks until the plan is complete | Checks that each Story tests every one of its Examples |
| `/speckit.implement` | Blocks until all of the above pass | Runs the tests and writes `example-test-report.md` |

Spec Kit hooks are instructions to the coding agent. The checks are deterministic, but
an agent that ignores its hooks can skip them. To enforce them, also run the script
in CI. Persona setup and Story references are agent instructions, not checks performed
by the script.

### Questions

A Question is `OPEN` until you answer it (`ANSWERED`) or accept a proposed default
(`ASSUMPTION`). Any other status blocks planning.

### Reusing Examples

Example IDs are unique across the project, so all Examples together form one test
dataset. Each Example declares its **Dataset** status:

- `NEW`: first use of this ID.
- `REUSED`: an earlier feature's Example with the same Data.
- `EXTENDED`: an earlier feature's Example with more Data.

### Test evidence

The report reads JUnit XML, which most test runners can write. A test covers an Example
when its name or class contains the ID: `test_ex_001_total`, `testEx001Total`, or
`"EX-001 total"`.

An Example passes when at least one covering test passed, none failed, and its test tasks
are checked off. The report passes only when every Example does.

## Script

The hooks run this script. You can also run it yourself, from the project root:

```bash
SCRIPT=.specify/extensions/example-mapping/scripts/example_mapping.py

python $SCRIPT dataset
python $SCRIPT gate tasks --feature-dir specs/001-checkout
python $SCRIPT report --feature-dir specs/001-checkout --junit "results/*.xml"
python $SCRIPT report --story US1 --junit "results/*.xml"
```

`gate` takes `spec`, `plan`, or `tasks`, and also checks the earlier artifacts. Without
`--feature-dir`, the script uses the active Spec Kit feature. `report --story` prints one
Story's result without writing the report file.

| Exit code | Meaning |
|-----------|---------|
| 0 | Passed |
| 1 | The gate or report failed |
| 2 | The check could not run |

Some findings are warnings, because only a person or agent can judge them: a Rule that
reads like a Story or Example, Rules that map one-to-one to Examples, a Rule with no Example,
repeated Examples, synthetic data such as "foo", and potentially misplaced Rules,
Questions, or Examples. Scope warnings use explicit Story references and Example links;
they are hints, not proof that a Rule or Question is cross-Story. They do not fail the
gate. The plan gate requires separate shared and per-Story design sections, a Design
description for each Story, and references to its local Rules and linked Examples and
Rules.

## Compatibility

The extension uses only standard extension commands, hooks, and templates.

- It replaces the core `spec`, `plan`, and `tasks` templates. Project overrides in
  `.specify/templates/overrides/` and presets take precedence over it. If you use
  either, keep the sections and IDs above, or the gates will fail.
- Some older releases have no `after_clarify` hook. The `before_plan` gate then picks up
  the clarified answers.
- Specifications written before the extension was installed have no Examples, so they
  fail the gates until you add them.
- Existing projects should run `/speckit.example-mapping.personas` before their next
  specification. Existing specifications are not automatically updated.
- Existing plans need a `Shared Technical Design` section and a `Story Technical
  Design` section with a `User Story N` subsection for each Story. Reference shared
  Rules in the shared section and each Story's Rules and Examples in its subsection.
  Write `None` for shared design when there are no shared concerns.

## Manage

```bash
specify extension disable example-mapping
specify extension enable example-mapping
specify extension remove example-mapping
```

## Develop

```bash
python -m unittest discover -s tests
```
