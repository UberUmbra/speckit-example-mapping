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
  Describe the value only. Obligations belong in Functional Requirements, and
  concrete scenarios belong in Examples.
-->

### User Story 1 - [Brief Title] (Priority: P1)

[Describe this user journey and the value it delivers, in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this story can be verified on its own]

**Acceptance Scenarios**: EX-001

### Edge Cases

<!-- Give every edge case that matters its own Example, and cite its ID here. -->

- [Boundary condition or error scenario, with the Example that covers it]

## Requirements *(mandatory)*

### Functional Requirements

<!--
  A Rule is a durable system obligation, written as a functional requirement.
  It must stay true for data and stories that nobody has written down yet.
  Do NOT restate a Story ("System MUST let users check out") or an Example
  ("System MUST show 42.50 EUR for Ada's order"). One Rule normally serves several
  Examples, and one Example normally executes several Rules.
-->

- **FR-001**: System MUST [specific durable obligation]

### Key Entities *(include if feature involves data)*

- **[Entity Name]**: [What it represents and its key attributes, without implementation]

## Examples *(mandatory)*

<!--
  An Example is a concrete acceptance scenario with real-world data. Together the
  Examples are the project's testing dataset, so keep them few and reusable.
  - IDs are unique across the whole project, not only within this feature.
  - Prefer linking one Example to several Stories over writing a similar one.
  - Dataset is NEW (first use of this ID), REUSED (an earlier feature's Example with
    unchanged Data), or EXTENDED (an earlier Example whose Data grows here).
  - Data holds realistic names, amounts, dates, and states. Never "foo" or "user1".
-->

### EX-001 - [Example title]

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

## Questions

<!--
  A Question is an ambiguity only the user can settle. Planning cannot start until
  every Question is resolved. Remove the sample entry if there are none.
  - OPEN: unresolved. Put a [NEEDS CLARIFICATION: ...] marker in Answer. If the
    marker limit is reached, put a proposed default there and keep the status OPEN.
  - ANSWERED: the user answered. Record the answer and update what it affects.
  - ASSUMPTION: the user accepted a proposed default. Also list it in Assumptions.
-->

### QU-001 - [Question title]

- **Status**: OPEN
- **Affects**: US1, FR-001, EX-001
- **Answer**: [NEEDS CLARIFICATION: specific question]

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: [Measurable, technology-agnostic outcome]

## Assumptions

- [Assumption or dependency, with the Question it settles if there is one]
