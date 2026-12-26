# Feature Specification: [FEATURE NAME]

**Feature Branch**: `[###-feature-name]`

**Created**: [DATE]

**Status**: Draft

**Input**: User description: "$ARGUMENTS"

**Tests**: Explicitly requested. Every Example below MUST have an automated test.

## User Scenarios & Testing *(mandatory)*

<!--
  A Story is a prioritized slice of user value (P1 is the most critical). Each one
  must be deliverable and testable on its own.
  Read the shared personas in .specify/memory/personas.md and link each Story to
  the relevant persona aliases as written there. Do not duplicate persona definitions
  in this file.
  Keep each Story's Rules, Examples, Questions, and story-specific edge cases
  under that Story. Use the epic-level sections only for concerns spanning
  multiple Stories. Describe the value separately from its Rules and Examples.
-->

### User Story 1 - [Brief Title] (Priority: P1)

[Describe this user journey and the value it delivers, in plain language]

**Personas**: [Human-readable persona alias]

**Why this priority**: [Explain the value and why it has this priority level]

**Acceptance Scenarios**: EX-001

#### Functional Requirements

<!--
  A Rule is a durable system obligation, not a restatement of a Story or Example.
  It must hold beyond the Examples written today. Put cross-Story constraints in
  the epic-level Functional Requirements section instead.
-->

- **FR-001**: System MUST [specific durable obligation]

#### Examples

##### EX-001 - [Example title]

- **Stories**: US1
- **Rules**: FR-001
- **Dataset**: NEW
- **Data**:

```text
[Realistic named entities, inputs, states, and expected values]
```

- **Given**: [Concrete initial state]
- **When**: [Concrete action]
- **Then**: [Concrete observable result]

#### Questions

<!--
  A Question is an ambiguity only the user can settle. Planning cannot start until
  every Question is resolved. Remove the sample entry if there are none.
  - OPEN: unresolved. Put a [NEEDS CLARIFICATION: ...] marker in Answer. If the
    marker limit is reached, put a proposed default there and keep the status OPEN.
  - ANSWERED: the user answered. Record the answer and update what it affects.
  - ASSUMPTION: the user accepted a proposed default. Also list it in Assumptions.
  - Include affected Story IDs in Affects. Place Questions spanning multiple Stories
    in the epic-level Questions section.
-->

##### QU-001 - [Question title]

- **Status**: OPEN
- **Affects**: US1, FR-001, EX-001
- **Answer**: [NEEDS CLARIFICATION: specific question]

#### Story Details *(if applicable)*

<!-- Keep story-specific entities, measurable outcomes, and assumptions here. -->

<!--
  Add each remaining Story in the same form. Examples are independent tests:
  include normal and edge cases as Examples, not separate Independent Test prose.
  IDs are project-wide. Define each Example once, under a Story it illustrates;
  other Stories cite its ID in Acceptance Scenarios, and its Stories field lists
  all of them. Reuse an existing Example before adding a similar one.
  Dataset is NEW, REUSED (same Data as an earlier feature), or EXTENDED (more Data).
  Use realistic names, amounts, dates, and states, not synthetic values.
-->

## Epic-Level Concerns

<!-- Only concerns that span multiple Stories belong here; omit empty sections. -->

### Functional Requirements

<!-- List cross-Story Rules here, with unique FR IDs. -->

### Questions

<!-- List cross-Story Questions here, with unique QU IDs and affected Story IDs. -->

### Key Entities *(include if feature involves shared data)*

- **[Entity Name]**: [What it represents and its key attributes, without implementation]

### Success Criteria

<!-- Record epic-wide measurable outcomes here; keep Story outcomes in that Story. -->

- **SC-001**: [Measurable, technology-agnostic outcome]

### Assumptions

- [Cross-Story assumption or dependency, with the Question it settles if there is one]
