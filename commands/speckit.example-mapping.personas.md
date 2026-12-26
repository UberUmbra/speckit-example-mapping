---
description: "Define the project's shared personas before writing specifications"
---

# Project Personas

Create `.specify/memory/personas.md` once per project, alongside the constitution.
This command does not create a feature branch or a feature specification.

## Execution

1. Read the user's input, `.specify/memory/constitution.md` if it exists, and
   `.specify/memory/personas.md` if it already exists.
2. Ask the user about the people or roles the project serves, their goals, relevant
   context, and any accessibility needs that affect requirements. Ask about unknowns
   instead of inventing facts. Use only information the user provides or confirms.
3. If the file does not exist, use
   `.specify/extensions/example-mapping/templates/personas-template.md` as its
   structure and create `.specify/memory/personas.md`. Replace all sample text.
   Give each persona a distinct, human-readable project-wide alias, such as
   `Returning Shopper`, and use it consistently rather than a numbered ID.
4. If the file already exists, preserve its personas and aliases. Propose changes
   based on the user's input and apply them only after the user confirms them. Do
   not discard existing personas. If a numbered ID needs replacing, or an alias
   needs renaming, get the user's agreement and update its references in existing
   `specs/*/spec.md` files as well.
5. Summarize the resulting personas and tell the user to run `/speckit.specify`
   (or `/speckit-specify` for skill-based integrations) for their first feature.

Personas are shared project context, not feature-specific copies. They may be refined
later with the user's agreement as the project learns more.
