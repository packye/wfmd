"""Tests for wfmd reporters."""

from wfmd.models import Task, TaskStatus, Priority, Phase, Workflow
from wfmd.reporter import TextReporter, JsonReporter, MarkdownReporter


def _sample_workflow() -> Workflow:
    wf = Workflow(title="Test Project")
    phase1 = Phase(name="Planning")
    phase1.tasks = [
        Task("Plan A", status=TaskStatus.COMPLETED),
        Task("Plan B", status=TaskStatus.PENDING, priority=Priority.HIGH),
    ]
    phase2 = Phase(name="Coding")
    phase2.tasks = [
        Task("Code X", status=TaskStatus.IN_PROGRESS, assignee="dev"),
        Task("Code Y", status=TaskStatus.BLOCKED),
    ]
    wf.phases = [phase1, phase2]
    return wf


def test_text_reporter():
    wf = _sample_workflow()
    reporter = TextReporter()
    report = reporter.report(wf)
    assert "Test Project" in report
    assert "Planning" in report
    assert "Coding" in report
    assert "✅" in report
    assert "🚫" in report
    assert "1/2" in report or "2/4" in report


def test_text_summary():
    wf = _sample_workflow()
    reporter = TextReporter()
    summary = reporter.summary(wf)
    assert "Test Project" in summary
    assert "25.0%" in summary or "25%" in summary
    assert "Planning: 1/2" in summary
    assert "Coding: 0/2" in summary


def test_json_reporter():
    wf = _sample_workflow()
    reporter = JsonReporter()
    output = reporter.report(wf)
    assert '"title": "Test Project"' in output
    assert '"total_tasks": 4' in output
    assert '"completed_tasks": 1' in output


def test_markdown_reporter():
    wf = _sample_workflow()
    reporter = MarkdownReporter()
    report = reporter.report(wf)
    assert "# Test Project" in report
    assert "25" in report  # 25%
    assert "## Planning" in report
    assert "## Coding" in report


def test_empty_workflow():
    wf = Workflow(title="Empty")
    text = TextReporter().report(wf)
    assert "Empty" in text
    assert "0/0" in text or "100" in text or "0.0" in text
