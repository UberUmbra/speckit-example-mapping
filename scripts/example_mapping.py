"""Example Mapping gates, dataset listing, and test report for Spec Kit features.

Uses the standard library only, so it needs nothing beyond Python itself.

Exit codes: 0 = passed, 1 = gate or report failed, 2 = could not run.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

LEVELS = ("spec", "plan", "tasks")
EVENT_LEVELS = {
    "after_specify": "spec",
    "after_clarify": "spec",
    "before_plan": "spec",
    "after_plan": "plan",
    "before_tasks": "plan",
    "after_tasks": "tasks",
    "before_implement": "tasks",
}
RESOLVED_STATUSES = {"ANSWERED", "ASSUMPTION"}
DATASET_STATUSES = {"NEW", "REUSED", "EXTENDED"}
REPORT_NAME = "example-test-report.md"
TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"

HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*$", re.MULTILINE)
STORY_HEADING = re.compile(r"User Story (\d+)\b\s*[-–—:]?\s*(.*)", re.IGNORECASE)
PRIORITY = re.compile(r"\(Priority:\s*P\d+\)", re.IGNORECASE)
ARTIFACT_HEADING = re.compile(r"((?:EX|QU)-\d{3,})\b\s*[-–—:]?\s*(.*)")
RULE = re.compile(
    r"^[ \t]*[-*][ \t]+\*\*(FR-\d+[a-z]?)(?::\*\*|\*\*[ \t]*:?)[ \t]*(.*(?:\n[ \t]+\S.*)*)",
    re.MULTILINE,
)
FIELD = re.compile(
    r"^[ \t]*(?:[-*][ \t]+)?\*\*([A-Za-z][A-Za-z ]*?)(?::\*\*|\*\*[ \t]*:?)[ \t]*",
    re.MULTILINE,
)
TASK = re.compile(r"^[ \t]*[-*][ \t]+\[([ xX])\][ \t]+(T\d+)\b(.*)$", re.MULTILINE)
TEST_WORD = re.compile(r"test|\bspec\b", re.IGNORECASE)
EXAMPLE_ID = re.compile(r"\bEX-\d{3,}\b")
RULE_ID = re.compile(r"\bFR-\d+[a-z]?\b")
STORY_REF = re.compile(r"\b(?:US-?|User Story )(\d+)\b", re.IGNORECASE)
UNCLARIFIED = re.compile(r"\[NEEDS CLARIFICATION|:[ \t]*NEEDS CLARIFICATION")
# Bracketed prose such as "[Concrete action]", but not links, labels, or checkboxes.
PLACEHOLDER = re.compile(r"\[(?!NEEDS CLARIFICATION)[^\[\]\n]*\w[^\[\]\n]*\s[^\[\]\n]*\w[^\[\]\n]*\](?!\()")
SYNTHETIC_DATA = re.compile(
    r"\b(?:foo|bar|baz|lorem|ipsum|asdf|tbd|todo|placeholder)\b", re.IGNORECASE
)
# Identifiers cannot contain hyphens, so test_ex_001 and testEx001 count as EX-001.
TEST_NAME_ID = re.compile(r"(?:(?<![A-Z])EX|Ex|(?<![A-Za-z])ex)[-_ ]?(\d{3,})(?!\d)")
STOP_WORDS = set(
    "a an and are as at be by can for from given has have in is it must of on or shall "
    "should system that the then their they to user users want when will with".split()
)


class UsageError(Exception):
    pass


@dataclass
class Story:
    id: str
    title: str
    body: str


@dataclass
class Example:
    id: str
    title: str
    fields: dict[str, str]
    stories: set[str]
    rules: set[str]
    owner: str | None


@dataclass
class Question:
    id: str
    title: str
    status: str
    answer: str
    stories: set[str]
    owner: str | None


@dataclass
class Task:
    id: str
    done: bool
    text: str
    stories: set[str]
    examples: set[str]


@dataclass
class Spec:
    stories: list[Story]
    rules: list[tuple[str, str]]
    examples: list[Example]
    questions: list[Question]
    rule_owners: dict[str, str | None]


@dataclass
class Findings:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class TestCase:
    name: str
    outcome: str
    source: str


class Document:
    """Markdown text plus a same-length copy with fences and comments blanked.

    Structure is matched on `masked`, so example data or template guidance that
    happens to look like a heading or an ID is never parsed as one. Values are
    read from `raw` using the same offsets.
    """

    def __init__(self, text: str) -> None:
        masked = _blank_fences(text)
        for comment in list(re.finditer(r"<!--.*?-->", masked, re.DOTALL)):
            blank = _blank(comment.group())
            text = text[: comment.start()] + blank + text[comment.end() :]
            masked = masked[: comment.start()] + blank + masked[comment.end() :]
        self.raw = text
        self.masked = masked
        self.headings = list(HEADING.finditer(masked))

    @classmethod
    def load(cls, path: Path) -> Document:
        return cls(path.read_text(encoding="utf-8-sig"))

    def span(self, index: int) -> tuple[int, int]:
        heading = self.headings[index]
        for following in self.headings[index + 1 :]:
            if len(following.group(1)) <= len(heading.group(1)):
                return heading.end(), following.start()
        return heading.end(), len(self.raw)

    def section(self, title: str) -> tuple[int, int] | None:
        for index, heading in enumerate(self.headings):
            if heading.group(2).lower().startswith(title.lower()):
                return self.span(index)
        return None

    def fields(self, start: int, end: int) -> dict[str, str]:
        matches = list(FIELD.finditer(self.masked, start, end))
        values: dict[str, str] = {}
        for index, match in enumerate(matches):
            stop = matches[index + 1].start() if index + 1 < len(matches) else end
            value = re.sub(r"(?m)^[ \t]*(?:`{3,}|~{3,}).*$", "", self.raw[match.end() : stop])
            values.setdefault(match.group(1).strip().lower(), value.strip())
        return values


def _blank(text: str) -> str:
    return re.sub(r"[^\n]", " ", text)


def _blank_fences(text: str) -> str:
    lines = []
    fence = ""
    for line in text.splitlines(keepends=True):
        marker = re.match(r"\s*(`{3,}|~{3,})", line)
        if fence:
            if marker and marker.group(1).startswith(fence) and line.strip() == marker.group(1):
                fence = ""
                lines.append(line)
            else:
                lines.append(_blank(line))
        else:
            if marker:
                fence = marker.group(1)
            lines.append(line)
    return "".join(lines)


def story_refs(text: str) -> set[str]:
    return {f"US{int(number)}" for number in STORY_REF.findall(text)}


def parse_spec(doc: Document) -> Spec:
    stories, examples, questions = [], [], []
    story_spans = []
    for index, heading in enumerate(doc.headings):
        if match := STORY_HEADING.match(heading.group(2)):
            start, end = doc.span(index)
            story_spans.append((start, end, f"US{int(match.group(1))}"))

    def owner_at(position: int) -> str | None:
        return next((story for start, end, story in story_spans if start <= position < end), None)

    for index, heading in enumerate(doc.headings):
        start, end = doc.span(index)
        title = heading.group(2)
        if match := STORY_HEADING.match(title):
            direct_end = doc.headings[index + 1].start() if index + 1 < len(doc.headings) else end
            stories.append(Story(f"US{int(match.group(1))}", match.group(2), doc.raw[start:direct_end]))
        elif match := ARTIFACT_HEADING.match(title):
            fields = doc.fields(start, end)
            if match.group(1).startswith("EX-"):
                examples.append(
                    Example(
                        match.group(1),
                        match.group(2),
                        fields,
                        story_refs(fields.get("stories", "")),
                        set(RULE_ID.findall(fields.get("rules", ""))),
                        owner_at(heading.start()),
                    )
                )
            else:
                questions.append(
                    Question(
                        match.group(1),
                        match.group(2),
                        fields.get("status", "").upper(),
                        fields.get("answer", ""),
                        story_refs(fields.get("affects", "")),
                        owner_at(heading.start()),
                    )
                )
    matches = list(RULE.finditer(doc.masked))
    rules = [(m.group(1), m.group(2)) for m in matches]
    return Spec(stories, rules, examples, questions, {m.group(1): owner_at(m.start()) for m in matches})


def parse_tasks(doc: Document) -> list[Task]:
    return [
        Task(
            match.group(2),
            match.group(1) != " ",
            match.group(3),
            {f"US{int(n)}" for n in re.findall(r"\[US-?(\d+)\]", match.group(3))},
            set(EXAMPLE_ID.findall(match.group(3))),
        )
        for match in TASK.finditer(doc.masked)
    ]


def template_placeholders(name: str) -> set[str]:
    path = TEMPLATE_DIR / name
    if not path.is_file():
        return set()
    return set(PLACEHOLDER.findall(Document.load(path).raw))


def check_text(doc: Document, filename: str, template: str, findings: Findings) -> None:
    for placeholder in sorted(template_placeholders(template)):
        if placeholder in doc.raw:
            findings.errors.append(f"{filename} still contains template text: {placeholder}")
    if UNCLARIFIED.search(doc.masked):
        findings.errors.append(f"{filename} contains an unresolved NEEDS CLARIFICATION marker")


def duplicates(ids: list[str]) -> list[str]:
    return sorted({value for value in ids if ids.count(value) > 1})


def feature_examples(specs_dir: Path, exclude: Path | None = None) -> list[tuple[str, Example]]:
    found = []
    for path in sorted(specs_dir.glob("*/spec.md")):
        if exclude and path.parent.resolve() == exclude.resolve():
            continue
        found += [(path.parent.name, example) for example in parse_spec(Document.load(path)).examples]
    return found


def same_values(left: Example, right: Example, *names: str) -> bool:
    def normalized(example: Example, name: str) -> str:
        return " ".join(example.fields.get(name, "").split()).lower()

    return all(normalized(left, name) == normalized(right, name) for name in names)


def check_example(
    example: Example, spec: Spec, others: list[tuple[str, Example]], findings: Findings
) -> None:
    errors = findings.errors
    for label, refs, known in (
        ("Story", example.stories, {story.id for story in spec.stories}),
        ("Rule", example.rules, {rule_id for rule_id, _ in spec.rules}),
    ):
        if not refs:
            errors.append(f"{example.id} links to no {label}")
        for ref in sorted(refs - known):
            errors.append(f"{example.id} links to undefined {label} {ref}")

    for name in ("data", "given", "when", "then"):
        if not example.fields.get(name):
            errors.append(f"{example.id} has no {name.capitalize()}")
    if match := SYNTHETIC_DATA.search(example.fields.get("data", "")):
        findings.warnings.append(
            f"{example.id} Data contains '{match.group()}'; use realistic real-world values"
        )

    status = example.fields.get("dataset", "").upper()
    if status not in DATASET_STATUSES:
        errors.append(f"{example.id} Dataset must be one of NEW, REUSED, EXTENDED")
        return
    same_id = [(feature, other) for feature, other in others if other.id == example.id]
    if status == "NEW":
        for feature, other in same_id:
            if other.fields.get("dataset", "").upper() == "NEW":
                errors.append(
                    f"{example.id} is marked NEW but {feature} already defines it; "
                    "use an unused ID, or mark it REUSED or EXTENDED"
                )
        for feature, other in others:
            if other.id != example.id and same_values(example, other, "data", "when"):
                findings.warnings.append(
                    f"{example.id} repeats {other.id} from {feature}; reuse {other.id} instead"
                )
    elif not same_id:
        errors.append(f"{example.id} is marked {status} but no other feature defines it")
    elif status == "REUSED" and not any(same_values(example, other, "data") for _, other in same_id):
        errors.append(
            f"{example.id} is marked REUSED but its Data differs from {same_id[0][0]}; "
            "restore the Data or mark it EXTENDED"
        )


def content_words(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.lower())) - STOP_WORDS


def is_rewrite(left: str, right: str) -> bool:
    a, b = content_words(left), content_words(right)
    return min(len(a), len(b)) >= 3 and len(a & b) / len(a | b) >= 0.6


def is_one_to_one(pairs: set[tuple[str, str]], left: set[str], right: set[str]) -> bool:
    return (
        len(left) >= 2
        and len(pairs) == len(left) == len(right)
        and {a for a, _ in pairs} == left
        and {b for _, b in pairs} == right
    )


def check_rule_independence(spec: Spec, findings: Findings) -> None:
    """Warn, not fail: wording and shape only hint that a Rule adds nothing."""
    for rule_id, statement in spec.rules:
        for story in spec.stories:
            description = story.body.strip().split("\n\n", 1)[0]
            title = PRIORITY.sub("", story.title)
            if is_rewrite(statement, title) or is_rewrite(statement, description):
                findings.warnings.append(f"{rule_id} reads like a rewrite of Story {story.id}")
        for example in spec.examples:
            outcome = example.fields.get("then", "")
            action = f"{example.fields.get('when', '')} {outcome}"
            if any(is_rewrite(statement, text) for text in (example.title, outcome, action)):
                findings.warnings.append(f"{rule_id} reads like a rewrite of {example.id}")

    rules = {rule_id for rule_id, _ in spec.rules}
    examples = {example.id for example in spec.examples}
    by_example = {(e.id, rule) for e in spec.examples for rule in e.rules}
    if is_one_to_one(by_example, examples, rules):
        findings.warnings.append(
            "Rules map one-to-one to Examples; check that each is a durable obligation"
        )


def check_spec(doc: Document, spec: Spec, feature_dir: Path, findings: Findings) -> None:
    errors = findings.errors
    check_text(doc, "spec.md", "spec-template.md", findings)

    for label, ids in (
        ("Story", [story.id for story in spec.stories]),
        ("Rule", [rule_id for rule_id, _ in spec.rules]),
        ("Example", [example.id for example in spec.examples]),
        ("Question", [question.id for question in spec.questions]),
    ):
        if not ids and label != "Question":
            errors.append(f"spec.md defines no {label}")
        errors += [f"{label} {value} is defined more than once" for value in duplicates(ids)]

    examples = {example.id: example for example in spec.examples}
    for story in spec.stories:
        if not PRIORITY.search(story.title):
            errors.append(f"{story.id} has no (Priority: P#) in its heading")
        if not any(story.id in example.stories for example in spec.examples):
            errors.append(f"{story.id} is illustrated by no Example")
        for ref in sorted(set(EXAMPLE_ID.findall(story.body))):
            if ref not in examples:
                errors.append(f"{story.id} refers to undefined Example {ref}")
            elif story.id not in examples[ref].stories:
                errors.append(f"{story.id} lists {ref}, but {ref} does not list {story.id}")

    executed = {rule for example in spec.examples for rule in example.rules}
    for rule_id, _ in spec.rules:
        if rule_id not in executed:
            findings.warnings.append(f"{rule_id} is executed by no Example")

    others = feature_examples(feature_dir.parent, exclude=feature_dir)
    for example in spec.examples:
        check_example(example, spec, others, findings)
        if example.owner and example.owner not in example.stories:
            findings.warnings.append(
                f"{example.id} is under {example.owner} but does not list that Story"
            )

    for question in spec.questions:
        if question.status not in RESOLVED_STATUSES:
            status = question.status or "no Status"
            errors.append(f"{question.id} is unresolved ({status}): {question.title}")
        elif not question.answer:
            errors.append(f"{question.id} is {question.status} but has no Answer")
        for ref in sorted(question.stories - {story.id for story in spec.stories}):
            errors.append(f"{question.id} affects undefined Story {ref}")
        if not question.stories:
            findings.warnings.append(f"{question.id} has no Story IDs in Affects; review its scope")
        if question.owner and question.stories and question.stories != {question.owner}:
            findings.warnings.append(
                f"{question.id} is under {question.owner} but Affects lists "
                f"{', '.join(sorted(question.stories))}; review its scope"
            )
        elif not question.owner and len(question.stories) == 1:
            findings.warnings.append(
                f"{question.id} affects only {next(iter(question.stories))}; consider moving it under that Story"
            )

    for rule_id, _ in spec.rules:
        linked_stories = {story for example in spec.examples if rule_id in example.rules for story in example.stories}
        owner = spec.rule_owners[rule_id]
        if owner and linked_stories - {owner}:
            findings.warnings.append(
                f"{rule_id} is under {owner} but linked Examples cover other Stories; review its scope"
            )
        elif not owner and len(linked_stories) == 1:
            findings.warnings.append(
                f"{rule_id} is linked only to {next(iter(linked_stories))}; consider moving it under that Story"
            )

    check_rule_independence(spec, findings)


def check_plan(doc: Document, spec: Spec, findings: Findings) -> None:
    check_text(doc, "plan.md", "plan-template.md", findings)
    present = set(EXAMPLE_ID.findall(doc.masked)) | set(RULE_ID.findall(doc.masked))
    present |= story_refs(doc.masked)
    required = [s.id for s in spec.stories] + [r for r, _ in spec.rules] + [e.id for e in spec.examples]
    findings.errors += [f"{value} is missing from plan.md" for value in required if value not in present]
    shared = doc.section("Shared Technical Design")
    if not shared or not doc.masked[slice(*shared)].strip():
        findings.errors.append("plan.md has no Shared Technical Design (write None if not needed)")
    else:
        shared_rules = set(RULE_ID.findall(doc.masked[slice(*shared)]))
        for rule_id, _ in spec.rules:
            if spec.rule_owners[rule_id] is None and rule_id not in shared_rules:
                findings.errors.append(f"{rule_id} is missing from Shared Technical Design")

    section = doc.section("Story Technical Design")
    if not section:
        findings.errors.append("plan.md has no Story Technical Design section")
        return
    story_designs = {}
    for index, heading in enumerate(doc.headings):
        if section[0] <= heading.start() < section[1] and (match := STORY_HEADING.match(heading.group(2))):
            story_designs[f"US{int(match.group(1))}"] = doc.span(index)
    for story in spec.stories:
        if story.id not in story_designs:
            findings.errors.append(f"{story.id} has no Story Technical Design subsection")
            continue
        start, end = story_designs[story.id]
        content = doc.masked[start:end]
        if not doc.fields(start, end).get("design"):
            findings.errors.append(f"{story.id} has no Design description in Story Technical Design")
        expected_examples = {example.id for example in spec.examples if story.id in example.stories}
        expected_rules = {rule for rule, owner in spec.rule_owners.items() if owner == story.id}
        expected_rules |= {rule for example in spec.examples if story.id in example.stories for rule in example.rules}
        for value in sorted(expected_examples - set(EXAMPLE_ID.findall(content))):
            findings.errors.append(f"{value} is missing from {story.id} Story Technical Design")
        for value in sorted(expected_rules - set(RULE_ID.findall(content))):
            findings.errors.append(f"{value} is missing from {story.id} Story Technical Design")


def example_test_tasks(example_id: str, tasks: list[Task]) -> list[Task]:
    return [task for task in tasks if example_id in task.examples and TEST_WORD.search(task.text)]


def check_tasks(doc: Document, spec: Spec, findings: Findings) -> None:
    check_text(doc, "tasks.md", "tasks-template.md", findings)
    tasks = parse_tasks(doc)
    defined = {example.id for example in spec.examples}
    for example in spec.examples:
        covered = {story for t in example_test_tasks(example.id, tasks) for story in t.stories}
        for story in sorted(example.stories - covered):
            findings.errors.append(f"tasks.md has no [{story}] test task for {example.id}")
    for task in tasks:
        for ref in sorted(task.examples - defined):
            findings.errors.append(f"{task.id} refers to undefined Example {ref}")


def validate(feature_dir: Path, level: str = "tasks") -> Findings:
    findings = Findings()
    documents = {}
    for name in LEVELS[: LEVELS.index(level) + 1]:
        path = feature_dir / f"{name}.md"
        if path.is_file():
            documents[name] = Document.load(path)
        else:
            findings.errors.append(f"missing {path}")
    if "spec" not in documents:
        return findings

    spec = parse_spec(documents["spec"])
    check_spec(documents["spec"], spec, feature_dir, findings)
    if "plan" in documents:
        check_plan(documents["plan"], spec, findings)
    if "tasks" in documents:
        check_tasks(documents["tasks"], spec, findings)
    return findings


def load_junit(patterns: list[str]) -> dict[str, list[TestCase]]:
    """Map Example numbers to the JUnit test cases whose name or class cites them."""
    results: dict[str, list[TestCase]] = {}
    for pattern in patterns:
        paths = sorted(p for p in glob.glob(pattern, recursive=True) if os.path.isfile(p))
        if not paths:
            raise UsageError(f"no JUnit XML matches {pattern}")
        for path in paths:
            try:
                root = ET.parse(path).getroot()
            except ET.ParseError as error:
                raise UsageError(f"{path} is not valid XML: {error}") from error
            ran_at = datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M")
            source = f"{Path(path).name}, {ran_at}"
            for case in root.iter("testcase"):
                name = case.get("name", "")
                classname = case.get("classname", "")
                children = {child.tag for child in case}
                if children & {"failure", "error"}:
                    outcome = "failed"
                elif "skipped" in children:
                    outcome = "skipped"
                else:
                    outcome = "passed"
                full_name = f"{classname}::{name}" if classname else name
                for number in set(TEST_NAME_ID.findall(f"{classname} {name}")):
                    results.setdefault(number, []).append(TestCase(full_name, outcome, source))
    return results


def report(feature_dir: Path, junit: list[str], story: str | None = None) -> tuple[str, bool]:
    spec_path = feature_dir / "spec.md"
    if not spec_path.is_file():
        raise UsageError(f"missing {spec_path}")
    spec = parse_spec(Document.load(spec_path))
    if story and story not in {s.id for s in spec.stories}:
        raise UsageError(f"{story} is not a Story in {spec_path}")
    tasks_path = feature_dir / "tasks.md"
    tasks = parse_tasks(Document.load(tasks_path)) if tasks_path.is_file() else []
    results = load_junit(junit)
    examples = [e for e in spec.examples if not story or story in e.stories]

    rows = []
    passed = 0
    for example in examples:
        test_tasks = [
            t for t in example_test_tasks(example.id, tasks) if not story or story in t.stories
        ]
        cases = results.get(example.id[3:], [])
        counts = {o: sum(c.outcome == o for c in cases) for o in ("passed", "failed", "skipped")}
        if not cases:
            status = "NO TEST RESULT"
        elif counts["failed"]:
            status = "FAIL"
        elif not counts["passed"]:
            status = "SKIPPED"
        elif not test_tasks:
            status = "NO TEST TASK"
        elif not all(t.done for t in test_tasks):
            status = "TASK OPEN"
        else:
            status = "PASS"
            passed += 1
        evidence = ", ".join(f"{count} {outcome}" for outcome, count in counts.items() if count)
        sources = "; ".join(sorted({c.source for c in cases}))
        rows.append(
            [
                f"{example.id} - {example.title}",
                ", ".join(sorted(example.stories)),
                ", ".join(f"{t.id} ({'done' if t.done else 'open'})" for t in test_tasks) or "none",
                "<br>".join(dict.fromkeys(c.name for c in cases)) or "none",
                f"{evidence} ({sources})" if cases else "none",
                status,
            ]
        )

    ok = bool(examples) and passed == len(examples)
    lines = [
        "# Example Test Report",
        "",
        f"**Feature**: {feature_dir.name}",
        "",
        f"**Scope**: {story or 'all Stories'}",
        "",
        f"**Result**: {'PASS' if ok else 'FAIL'} - {passed} of {len(examples)} Examples pass",
        "",
        "| Example | Stories | Test tasks | Covering tests | Evidence | Status |",
        "|---------|---------|------------|----------------|----------|--------|",
    ]
    lines += ["| " + " | ".join(cell.replace("|", "\\|") for cell in row) + " |" for row in rows]
    return "\n".join(lines) + "\n", ok


def dataset(specs_dir: Path) -> str:
    entries: dict[str, tuple[list[str], Example]] = {}
    for feature, example in feature_examples(specs_dir):
        features = entries[example.id][0] if example.id in entries else []
        entries[example.id] = (features + [feature], example)

    highest = max((int(example_id[3:]) for example_id in entries), default=0)
    lines = [f"Next unused Example ID: EX-{highest + 1:03d}", ""]
    if not entries:
        lines.append("No Examples exist yet.")
    for example_id, (features, example) in sorted(entries.items()):
        lines += [f"## {example_id} - {example.title}", f"Used by: {', '.join(features)}"]
        lines += [
            f"{name.capitalize()}: {example.fields.get(name, '')}"
            for name in ("data", "given", "when", "then")
        ]
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def project_root() -> Path:
    for start in (Path.cwd(), Path(__file__).resolve().parent):
        for candidate in (start, *start.parents):
            if (candidate / ".specify").is_dir():
                return candidate
    return Path.cwd()


def resolve_feature_dir(explicit: Path | None) -> Path:
    if explicit:
        path = explicit
    else:
        root = project_root()
        value = os.environ.get("SPECIFY_FEATURE_DIRECTORY", "")
        pointer = root / ".specify" / "feature.json"
        if not value and pointer.is_file():
            try:
                data = json.loads(pointer.read_text(encoding="utf-8-sig"))
            except json.JSONDecodeError as error:
                raise UsageError(f"{pointer} is not valid JSON: {error}") from error
            value = data.get("feature_directory", "") if isinstance(data, dict) else ""
        if not value:
            raise UsageError("no active feature found; pass --feature-dir specs/<feature>")
        path = root / value
    if not path.is_dir():
        raise UsageError(f"feature directory not found: {path}")
    return path.resolve()


def run_gate(args: argparse.Namespace) -> int:
    level = EVENT_LEVELS.get(args.phase, args.phase)
    feature_dir = resolve_feature_dir(args.feature_dir)
    findings = validate(feature_dir, level)
    for warning in findings.warnings:
        print(f"WARNING: {warning}")
    for error in findings.errors:
        print(f"ERROR: {error}")
    print(f"Example Mapping {level} gate {'FAILED' if findings.errors else 'passed'}: {feature_dir}")
    return 1 if findings.errors else 0


def run_report(args: argparse.Namespace) -> int:
    feature_dir = resolve_feature_dir(args.feature_dir)
    story = args.story.upper() if args.story else None
    text, ok = report(feature_dir, args.junit, story)
    print(text)
    # A single-Story checkpoint must not overwrite the feature's closing report.
    output = args.output or (None if story else feature_dir / REPORT_NAME)
    if output:
        output.write_text(text, encoding="utf-8")
        print(f"Wrote {output}")
    return 0 if ok else 1


def run_dataset(args: argparse.Namespace) -> int:
    print(dataset(args.specs_dir or project_root() / "specs"), end="")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Example Mapping checks for Spec Kit features")
    commands = parser.add_subparsers(dest="action", required=True)

    gate = commands.add_parser("gate", help="check artifacts up to a phase")
    gate.add_argument("phase", choices=[*LEVELS, *EVENT_LEVELS], help="phase or hook event name")
    gate.add_argument("--feature-dir", type=Path)
    gate.set_defaults(run=run_gate)

    report_parser = commands.add_parser("report", help="report test evidence for every Example")
    report_parser.add_argument("--feature-dir", type=Path)
    report_parser.add_argument(
        "--junit", action="append", default=[], metavar="PATH", help="JUnit XML path or glob; repeatable"
    )
    report_parser.add_argument("--story", help="limit to one Story, for example US1")
    report_parser.add_argument("--output", type=Path)
    report_parser.set_defaults(run=run_report)

    dataset_parser = commands.add_parser("dataset", help="list every Example already in the project")
    dataset_parser.add_argument("--specs-dir", type=Path)
    dataset_parser.set_defaults(run=run_dataset)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    try:
        return args.run(args)
    except (UsageError, OSError, UnicodeDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
