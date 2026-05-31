"""Tests for wfmd models and parser."""

import pytest
from wfmd.models import Task, TaskStatus, Priority, Phase, Workflow
from wfmd.parser import WorkflowParser


def test_parse_simple_tasks():
    content = """# My Project

## Phase 1
- [x] Done task
- [ ] Pending task
- [/] In progress
"""
    parser = WorkflowParser()
    wf = parser.parse(content)

    assert wf.title == "My Project"
    assert len(wf.phases) == 1
    assert wf.phases[0].name == "Phase 1"

    tasks = wf.phases[0].tasks
    assert len(tasks) == 3
    assert tasks[0].status == TaskStatus.COMPLETED
    assert tasks[1].status == TaskStatus.PENDING
    assert tasks[2].status == TaskStatus.IN_PROGRESS


def test_parse_with_metadata():
    content = """# Project

## Dev
- [ ] Write code (high) @alice #backend
- [x] Fix bug (low) @bob #frontend #urgent
- [ ] Review (medium)
"""
    parser = WorkflowParser()
    wf = parser.parse(content)

    tasks = wf.phases[0].tasks
    assert tasks[0].priority == Priority.HIGH
    assert tasks[0].assignee == "alice"
    assert tasks[0].tags == ["backend"]

    assert tasks[1].priority == Priority.LOW
    assert tasks[1].assignee == "bob"
    assert tasks[1].tags == ["frontend", "urgent"]

    assert tasks[2].priority == Priority.MEDIUM


def test_parse_empty():
    content = "# Empty\n\nNothing here."
    parser = WorkflowParser()
    wf = parser.parse(content)
    assert wf.title == "Empty"
    assert len(wf.phases) == 0


def test_parse_blocked():
    content = "# Test\n\n## Phase\n- [!] Blocked task"
    parser = WorkflowParser()
    wf = parser.parse(content)
    assert wf.phases[0].tasks[0].status == TaskStatus.BLOCKED


def test_workflow_progress():
    content = """# Progress

## Phase
- [x] A
- [x] B
- [ ] C
"""
    parser = WorkflowParser()
    wf = parser.parse(content)
    assert wf.total_tasks == 3
    assert wf.completed_tasks == 2
    assert wf.progress_pct == 66.7


def test_file_not_found(tmp_path):
    parser = WorkflowParser()
    with pytest.raises(FileNotFoundError):
        parser.parse_file(str(tmp_path / "nonexistent.md"))


def test_parse_real_file(tmp_path):
    md_file = tmp_path / "tasks.md"
    md_file.write_text("""# Sprint 1

## Backend
- [x] API done
- [ ] Tests
""", encoding="utf-8")

    parser = WorkflowParser()
    wf = parser.parse_file(str(md_file))
    assert wf.title == "Sprint 1"
    assert wf.source_file == str(md_file)
