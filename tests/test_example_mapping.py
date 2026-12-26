import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.example_mapping import TEMPLATE_DIR, dataset, main, report, validate

SPEC = """# Feature Specification: Checkout

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Pay for a basket (Priority: P1)

A returning shopper completes a purchase without contacting support.

**Acceptance Scenarios**: EX-001

### User Story 2 - Keep a receipt (Priority: P2)

A shopper proves the purchase to an employer.

**Acceptance Scenarios**: EX-001, EX-002

#### Functional Requirements

- **FR-003**: System MUST make settled receipts available for reprinting

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST calculate VAT from the delivery country
- **FR-002**: System MUST keep order totals immutable once payment settles

## Examples *(mandatory)*

### EX-001 - Ada buys two books in Berlin

- **Stories**: US1, US2
- **Rules**: FR-001, FR-002
- **Dataset**: NEW
- **Data**:

```text
### EX-999 - looks like a heading, but is data
Ada Lovelace, Berlin, 2 books at 12.50 EUR, 7% VAT, 2026-01-15
```

- **Given**: Ada has two books in her basket
- **When**: she pays by card
- **Then**: the receipt shows 26.75 EUR

### EX-002 - Kenji reprints an old receipt

- **Stories**: US2
- **Rules**: FR-002, FR-003
- **Dataset**: NEW
- **Data**: Kenji Sato, order 88121, 3400 JPY, paid 2025-11-02
- **Given**: the book price rose to 3900 JPY afterwards
- **When**: Kenji opens order 88121
- **Then**: the receipt still shows 3400 JPY

## Questions

### QU-001 - Is VAT rounded per line or per order?

- **Status**: ANSWERED
- **Affects**: US1, US2, FR-001
- **Answer**: Per order
"""

PLAN = """# Implementation Plan: Checkout

| Example | Stories | Rules executed |
|---------|---------|----------------|
| EX-001 | US1, US2 | FR-001, FR-002 |
| EX-002 | US2 | FR-002, FR-003 |

## Shared Technical Design

FR-001 and FR-002 are implemented in the shared order service.

## Story Technical Design

### User Story 1 - Pay

**Design**: FR-001, FR-002 and EX-001 use the payment flow.

### User Story 2 - Receipt

**Design**: FR-001, FR-002, FR-003, EX-001 and EX-002 use the receipt flow.
"""

TASKS = """# Tasks: Checkout

- [X] T001 [US1] Write the EX-001 test in tests/test_checkout.py
- [X] T002 [US2] Extend the EX-001 test in tests/test_receipt.py
- [X] T003 [US2] Write the EX-002 test in tests/test_receipt.py
"""

JUNIT = """<testsuites><testsuite name="pytest">
<testcase classname="tests.test_checkout" name="test_ex_001_total"/>
<testcase classname="tests.test_receipt" name="test_ex_002_reprint">{ex_002}</testcase>
</testsuite></testsuites>
"""


class ExampleMappingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.feature = self.root / "specs" / "001-checkout"
        self.write()

    def write(self, spec=SPEC, plan=PLAN, tasks=TASKS, feature=None):
        folder = feature or self.feature
        folder.mkdir(parents=True, exist_ok=True)
        for name, text in (("spec", spec), ("plan", plan), ("tasks", tasks)):
            path = folder / f"{name}.md"
            path.unlink(missing_ok=True)
            if text is not None:
                path.write_text(text, encoding="utf-8")

    def write_junit(self, ex_002=""):
        path = self.root / "results.xml"
        path.write_text(JUNIT.format(ex_002=ex_002), encoding="utf-8")
        return [str(path)]

    def edit_spec(self, old, new):
        self.assertIn(old, SPEC)
        self.write(spec=SPEC.replace(old, new))

    def assert_error(self, expected, level="tasks", feature=None):
        errors = validate(feature or self.feature, level).errors
        self.assertTrue(any(expected in e for e in errors), f"{expected!r} not in {errors}")

    def test_complete_mapping_passes_cleanly(self):
        findings = validate(self.feature)
        self.assertEqual((findings.errors, findings.warnings), ([], []))

    def test_spec_gate_does_not_need_later_artifacts(self):
        self.write(plan=None, tasks=None)
        self.assertEqual(validate(self.feature, "spec").errors, [])
        self.assert_error("missing", "plan")

    def test_shipped_templates_are_parsed_and_rejected_until_filled(self):
        text = {
            name: (TEMPLATE_DIR / f"{name}-template.md").read_text(encoding="utf-8")
            for name in ("spec", "plan", "tasks")
        }
        self.write(**text)
        errors = validate(self.feature).errors
        unfilled = [e for e in errors if "template text" in e]
        for name in text:
            self.assertTrue(any(e.startswith(f"{name}.md") for e in unfilled), name)
        # Anything else here means the templates and the validator have drifted apart.
        self.assertEqual(
            [e for e in errors if e not in unfilled],
            [
                "spec.md contains an unresolved NEEDS CLARIFICATION marker",
                "QU-001 is unresolved (OPEN): [Question title]",
            ],
        )

    def test_unresolved_questions_block_planning(self):
        for status in ("OPEN", "BLOCKING", "", "OPEN | ANSWERED | ASSUMPTION"):
            with self.subTest(status=status):
                self.edit_spec("**Status**: ANSWERED", f"**Status**: {status}")
                self.assert_error("QU-001 is unresolved", "spec")
        self.edit_spec("**Answer**: Per order", "**Answer**:")
        self.assert_error("QU-001 is ANSWERED but has no Answer", "spec")
        self.edit_spec("from the delivery country", "from [NEEDS CLARIFICATION: which country?]")
        self.assert_error("NEEDS CLARIFICATION", "spec")

    def test_broken_mappings_are_rejected(self):
        cases = {
            "EX-001 links to undefined Rule FR-009": ("FR-001, FR-002\n- **Dataset", "FR-009\n- **Dataset"),
            "EX-002 links to no Rule": ("- **Rules**: FR-002, FR-003", "- **Rules**:"),
            "EX-002 links to undefined Story US7": ("- **Stories**: US2", "- **Stories**: US7"),
            "EX-002 has no Data": ("Kenji Sato, order 88121, 3400 JPY, paid 2025-11-02", ""),
            "EX-002 has no Then": ("the receipt still shows 3400 JPY", ""),
            "US1 has no (Priority": ("basket (Priority: P1)", "basket"),
            "Example EX-001 is defined more than once": ("### EX-002", "### EX-001"),
            "US1 lists EX-002": ("**Acceptance Scenarios**: EX-001\n", "**Acceptance Scenarios**: EX-002\n"),
        }
        for expected, (old, new) in cases.items():
            with self.subTest(expected):
                self.edit_spec(old, new)
                self.assert_error(expected, "spec")

    def test_ids_match_exactly(self):
        self.write(plan=PLAN.replace("EX-002", "EX-0020"))
        self.assert_error("EX-002 is missing from plan.md", "plan")

    def test_story_and_shared_design_must_cover_their_own_concerns(self):
        cases = (
            (PLAN.replace("## Shared Technical Design", "## Architecture"), "no Shared Technical Design"),
            (PLAN.replace("FR-001 and FR-002 are implemented", "FR-001 is implemented"),
             "FR-002 is missing from Shared Technical Design"),
            (PLAN.replace("## Story Technical Design", "## Design"), "no Story Technical Design"),
            (PLAN.replace("### User Story 2 - Receipt", "### Receipt"),
             "US2 has no Story Technical Design subsection"),
            (PLAN.replace("FR-001, FR-002, FR-003, EX-001 and EX-002 use", "FR-001, FR-002, EX-001 and EX-002 use"),
             "FR-003 is missing from US2 Story Technical Design"),
            (PLAN.replace("FR-001, FR-002 and EX-001 use", "FR-001 and FR-002 use"),
             "EX-001 is missing from US1 Story Technical Design"),
            (PLAN.replace("**Design**: FR-001, FR-002 and EX-001 use the payment flow.",
                          "FR-001, FR-002 and EX-001"), "US1 has no Design description"),
        )
        for plan, expected in cases:
            with self.subTest(expected=expected):
                self.write(plan=plan)
                self.assert_error(expected, "plan")

    def test_story_scope_uses_explicit_mappings_for_warnings(self):
        spec = SPEC.replace("**Affects**: US1, US2, FR-001", "**Affects**: US1, FR-001")
        self.write(spec=spec)
        self.assertIn("QU-001 affects only US1", " ".join(validate(self.feature, "spec").warnings))

        spec = spec.replace("## Questions\n\n### QU-001", "#### Questions\n\n##### QU-001")
        # Put the Question under US2 while retaining its explicit US1 scope.
        question = spec[spec.index("#### Questions\n\n##### QU-001"):]
        spec = spec[:spec.index("#### Questions\n\n##### QU-001")]
        spec = spec.replace("## Requirements *(mandatory)*", question + "\n## Requirements *(mandatory)*")
        self.write(spec=spec)
        self.assertIn("QU-001 is under US2", " ".join(validate(self.feature, "spec").warnings))

        spec = SPEC.replace("- **Rules**: FR-002, FR-003", "- **Rules**: FR-002")
        spec = spec.replace("- **Rules**: FR-001, FR-002", "- **Rules**: FR-001, FR-002, FR-003")
        self.write(spec=spec)
        self.assertIn("FR-003 is under US2", " ".join(validate(self.feature, "spec").warnings))

    def test_questions_without_story_references_are_reviewable(self):
        self.edit_spec("**Affects**: US1, US2, FR-001", "**Affects**: FR-001")
        self.assertIn("QU-001 has no Story IDs", " ".join(validate(self.feature, "spec").warnings))
        self.edit_spec("**Affects**: US1, US2, FR-001", "**Affects**: US9, FR-001")
        self.assert_error("QU-001 affects undefined Story US9", "spec")

    def test_local_rule_without_example_is_still_required_in_story_design(self):
        spec = SPEC.replace("- **Rules**: FR-002, FR-003", "- **Rules**: FR-002")
        plan = PLAN.replace("FR-001, FR-002, FR-003, EX-001 and EX-002 use",
                            "FR-001, FR-002, EX-001 and EX-002 use")
        self.write(spec=spec, plan=plan)
        self.assert_error("FR-003 is missing from US2 Story Technical Design", "plan")

    def test_nested_examples_and_questions_are_parsed(self):
        spec = SPEC.replace("## Examples *(mandatory)*\n\n### EX-001", "#### Examples\n\n##### EX-001")
        spec = spec.replace("### EX-002", "##### EX-002")
        # Move the Examples and Question into US2 while keeping global Rules.
        start = spec.index("#### Examples\n\n##### EX-001")
        nested = spec[start:]
        nested = nested.replace("## Questions\n\n### QU-001", "#### Questions\n\n##### QU-001")
        spec = spec[:start].replace("## Requirements *(mandatory)*", nested + "\n## Requirements *(mandatory)*")
        self.write(spec=spec)
        self.assertEqual(validate(self.feature, "spec").errors, [])

    def test_every_story_phase_needs_a_test_task_for_its_examples(self):
        self.write(tasks=TASKS.replace("T002 [US2] Extend the EX-001 test", "T002 [US2] Render"))
        self.assert_error("no [US2] test task for EX-001")
        self.write(tasks=TASKS.replace("Write the EX-002 test in tests/test_receipt.py", "Implement EX-002"))
        self.assert_error("no [US2] test task for EX-002")

    def test_rules_that_copy_stories_or_examples_are_flagged(self):
        self.edit_spec(
            "keep order totals immutable once payment settles",
            "still show 3400 JPY on the receipt",
        )
        self.assertIn("FR-002 reads like a rewrite of EX-002", validate(self.feature).warnings)
        spec = SPEC.replace("- **FR-003**: System MUST make settled receipts available for reprinting\n", "")
        spec = spec.replace("- **Rules**: FR-001, FR-002", "- **Rules**: FR-001")
        spec = spec.replace("- **Rules**: FR-002, FR-003", "- **Rules**: FR-002")
        self.write(spec=spec)
        self.assertTrue(any("one-to-one to Examples" in w for w in validate(self.feature).warnings))

    def test_dataset_status_is_checked_across_features(self):
        later = self.root / "specs" / "002-refunds"
        reused = SPEC.replace("**Dataset**: NEW", "**Dataset**: REUSED")

        self.write(feature=later)
        self.assert_error("001-checkout already defines it", feature=later)

        self.write(spec=reused, feature=later)
        self.assertEqual(validate(later).errors, [])
        self.assertEqual(validate(self.feature).errors, [])

        self.write(spec=reused.replace("3400 JPY, paid", "9900 JPY, paid"), feature=later)
        self.assert_error("EX-002 is marked REUSED but its Data differs", feature=later)

        self.write(spec=reused.replace("EX-002", "EX-050"), feature=later)
        self.assert_error("EX-050 is marked REUSED but no other", feature=later)

        listing = dataset(self.root / "specs")
        self.assertIn("Next unused Example ID: EX-051", listing)
        self.assertIn("Used by: 001-checkout, 002-refunds", listing)

    def test_report_passes_only_with_test_evidence(self):
        text, ok = report(self.feature, self.write_junit())
        self.assertTrue(ok, text)
        self.assertIn("tests.test_checkout::test_ex_001_total", text)

        for child, status in (("<failure/>", "FAIL"), ("<error/>", "FAIL"), ("<skipped/>", "SKIPPED")):
            with self.subTest(child):
                text, ok = report(self.feature, self.write_junit(child))
                self.assertFalse(ok)
                self.assertRegex(text, rf"EX-002 .*\| {status} \|")

        text, ok = report(self.feature, [])
        self.assertFalse(ok)
        self.assertEqual(text.count("NO TEST RESULT"), 2)

        self.write(tasks=TASKS.replace("- [X] T003", "- [ ] T003"))
        text, ok = report(self.feature, self.write_junit())
        self.assertFalse(ok)
        self.assertIn("TASK OPEN", text)

    def test_story_report_ignores_other_stories(self):
        self.write(tasks=TASKS.replace("- [X] T002", "- [ ] T002").replace("- [X] T003", "- [ ] T003"))
        text, ok = report(self.feature, self.write_junit("<failure/>"), "US1")
        self.assertTrue(ok, text)
        self.assertNotIn("EX-002", text)

    def test_report_matches_common_test_naming_styles(self):
        names = {
            "EX-001 totals": True,
            "test_ex_001": True,
            "testEx001Total": True,
            "test[EX-001]": True,
            "test_ex_0010": False,
            "regex_001": False,
            "INDEX_001": False,
        }
        path = self.root / "names.xml"
        for name, matches in names.items():
            with self.subTest(name):
                path.write_text(f'<testsuite><testcase name="{name}"/></testsuite>', encoding="utf-8")
                text, _ = report(self.feature, [str(path)], "US1")
                self.assertEqual("NO TEST RESULT" not in text, matches)

    def test_cli_finds_active_feature_and_returns_exit_codes(self):
        (self.root / ".specify").mkdir()
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.root)
        environment = mock.patch.dict(os.environ)
        environment.start()
        self.addCleanup(environment.stop)
        os.environ.pop("SPECIFY_FEATURE_DIRECTORY", None)

        def run(*args):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return main(list(args))

        self.assertEqual(run("gate", "before_plan"), 2)
        (self.root / ".specify" / "feature.json").write_text(
            '{"feature_directory": "specs/001-checkout"}', encoding="utf-8"
        )
        self.assertEqual(run("gate", "before_plan"), 0)
        self.edit_spec("**Status**: ANSWERED", "**Status**: OPEN")
        self.assertEqual(run("gate", "before_plan"), 1)
        self.assertEqual(run("report", "--junit", "missing/*.xml"), 2)
        self.assertEqual(run("report", "--junit", self.write_junit()[0]), 0)
        self.assertTrue((self.feature / "example-test-report.md").is_file())


if __name__ == "__main__":
    unittest.main()
