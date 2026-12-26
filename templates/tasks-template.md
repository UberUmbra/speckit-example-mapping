---

description: "Task list template for feature implementation with mandatory Example tests"
---

# Tasks: [FEATURE NAME]

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md, and research.md, data-model.md, contracts/ if present

**Tests**: MANDATORY. The specification explicitly requests a test for every Example.

**Organization**: Tasks are grouped by user story, so each story can be implemented and tested on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: The user story the task belongs to (US1, US2, US3)
- Include exact file paths in descriptions
- Example test tasks name the Example ID, and so does the test itself

<!--
  The tasks below are SAMPLES. Replace them with real tasks.

  Rules for Example tests:
  - Put Story-specific design, implementation, fixture, and test work in that
    Story's phase. Shared phases contain only genuine cross-Story prerequisites.
  - Every story phase has a test task for EVERY Example linked to that story.
  - If an Example was already tested in an earlier story or feature, the task extends
    or re-runs that test with the same fixture. It does not copy the data.
  - Every story phase ends with a phase gate task. The phase is not complete, and the
    next one does not start, until its gate passes.
-->

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 [Project initialization task with file path]
- [ ] T002 Configure the test runner to write JUnit XML to [JUnit XML output path]

## Phase 2: Foundational (Blocking Prerequisites)

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T003 [Create shared Example dataset infrastructure in file path, if needed by multiple Stories]
- [ ] T004 [Foundational task with file path]

## Phase 3: User Story 1 - [Story Title] (Priority: P1) 🎯 MVP

**Goal**: [What this story delivers]

### Example Tests for User Story 1

> Write these tests FIRST and confirm they FAIL before implementation

- [ ] T005 [P] [US1] Add the EX-001 fixture in [fixture file path] and write its test in [test file path]

### Implementation for User Story 1

- [ ] T006 [US1] Implement FR-001 in [source file path]

### Phase Gate for User Story 1

- [ ] T007 [US1] Run the suite, then `python .specify/extensions/example-mapping/scripts/example_mapping.py report --story US1 --junit <JUnit XML path>`, and fix failures until it reports PASS

[Add one phase per remaining user story, in priority order, with the same three parts]

## Phase N: Polish & Cross-Cutting Concerns

- [ ] T008 [Cross-cutting task with file path]
- [ ] T009 Run the full suite and write the closing report with `python .specify/extensions/example-mapping/scripts/example_mapping.py report --junit <JUnit XML path>`, listing every Example, its tests, and pass evidence

## Dependencies & Execution Order

- **Setup** → **Foundational** → **User Stories** in priority order → **Polish**
- Within a story: Example tests → implementation → phase gate
- [Dependencies between stories, if any]

## Parallel Opportunities

- [Tasks marked P that can run together, per story]

## Implementation Strategy

- [MVP scope and the order of incremental delivery]
