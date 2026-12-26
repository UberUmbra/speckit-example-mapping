# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [spec.md](./spec.md)

## Summary

[Primary requirement and the technical approach chosen in research]

## Technical Context

**Language/Version**: [Language and version, or NEEDS CLARIFICATION]

**Primary Dependencies**: [Frameworks and libraries, or NEEDS CLARIFICATION]

**Storage**: [Storage technology, or N/A]

**Testing**: [Test framework, or NEEDS CLARIFICATION]

**Target Platform**: [Target platform, or NEEDS CLARIFICATION]

**Project Type**: [Library, CLI, web service, or other project type]

**Performance Goals**: [Domain-specific goals, or N/A]

**Constraints**: [Domain-specific constraints, or N/A]

**Scale/Scope**: [Expected scale and scope]

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

[Gates determined based on constitution file]

## Shared Technical Design *(mandatory)*

<!--
  Describe only technical decisions and infrastructure needed by multiple Stories
  or by an epic-wide constraint. Name the cross-Story Rule IDs they implement.
  For any such Rule without an Example, describe how it will be verified here.
  State "None" if there are no shared concerns; do not move a single Story's design
  here merely because it uses shared infrastructure.
-->

[Shared design and cross-Story Rule IDs, or None]

## Example Mapping *(mandatory)*

*GATE: Every Question in spec.md is ANSWERED or ASSUMPTION before research starts.*

**Test dataset location**: [Shared fixture path that holds the Example data]

**Example test command**: [Command that runs the tests and writes JUnit XML]

**JUnit XML path**: [Path or glob of the JUnit XML results]

<!--
  Keep one shared fixture per Example, keyed by its ID, and load it from every test
  that needs it. For REUSED and EXTENDED Examples, use the existing fixture.
  Put the ID in each test name: "EX-001 ...", test_ex_001_..., or testEx001...
-->

| Example | Stories | Rules executed | Dataset | Fixture | Test location |
|---------|---------|----------------|---------|---------|---------------|
| EX-001 | US1 | FR-001 | NEW | [fixture file path] | [test file path] |

## Story Technical Design *(mandatory)*

<!--
  Add one subsection per Story. Describe the design and concrete files, contracts,
  data changes, and dependencies needed for that Story. Cite every local Rule and
  every Example linked to the Story, plus shared Rules the Story implements.
  Refer to shared design rather than duplicating it. These sections drive story tasks.
-->

### User Story 1 - [Story title]

- **Rules**: FR-001
- **Examples**: EX-001
- **Design**: [Story-specific technical approach and affected files]
<!-- For each local Rule without an Example, describe how it will be verified here. -->

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
├── tasks.md
└── example-test-report.md   # Written when implementation closes
```

### Source Code (repository root)

```text
[Concrete source, test, and fixture directories for this feature]
```

**Structure Decision**: [Selected structure and the real directories above]

<!-- This is an index; explain Story-specific changes in the corresponding design. -->

## Complexity Tracking

<!-- Fill ONLY if Constitution Check has violations. Otherwise remove this section. -->

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [Constitution violation found] | [Current need for it] | [Why the simpler option fails] |
