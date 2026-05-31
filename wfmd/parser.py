"""Markdown workflow parser.

Parses structured markdown documents containing checklists and headings
into Workflow/Phase/Task data models.

Input format example:

```markdown
# Project Title

## Phase 1: Planning
- [x] Task 1 (high) @user #tag
- [ ] Task 2 (medium)
- [/] Task 3 in progress

## Phase 2: Development
- [ ] Task 4 (low) @dev #backend
- [!] Blocked task
```
"""

import re
from pathlib import Path

from .models import Task, TaskStatus, Priority, Phase, Workflow


class WorkflowParser:
    """Parses markdown content into a Workflow object."""

    HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$")
    TASK_RE = re.compile(
        r"^\s*[\-\*]\s*\[([ x\/!\-])\]\s*(.+)$"
    )
    TAG_RE = re.compile(r"#(\S+)")
    ASSIGNEE_RE = re.compile(r"@(\S+)")
    PRIORITY_RE = re.compile(r"\((\w+)\)")
    PHASE_TAG_RE = re.compile(r"\{(\w+)\}")

    def parse(self, content: str, source_file: str | None = None) -> Workflow:
        """Parse markdown string into Workflow object."""
        lines = content.split("\n")
        workflow = Workflow(source_file=source_file)
        current_phase: Phase | None = None

        for i, line in enumerate(lines):
            line_num = i + 1

            # Check for heading (new phase)
            heading_match = self.HEADING_RE.match(line)
            if heading_match:
                level = len(heading_match.group(1))
                name = heading_match.group(2).strip()

                # First heading is the workflow title
                if level == 1 and not workflow.title:
                    workflow.title = name
                    continue

                # h2/h3 headings are phases
                if level >= 2:
                    current_phase = Phase(name=name, level=level)
                    workflow.phases.append(current_phase)
                    continue

            # Check for task item
            task_match = self.TASK_RE.match(line)
            if task_match and current_phase is not None:
                marker = task_match.group(1)
                content_after = task_match.group(2)

                task = self._parse_task(content_after, marker, line_num)
                current_phase.tasks.append(task)

        # Fallback title if no h1 heading found
        if not workflow.title and workflow.phases:
            workflow.title = workflow.phases[0].name
        elif not workflow.title:
            workflow.title = "Untitled"

        return workflow

    def _parse_task(self, text: str, marker: str, line_num: int) -> Task:
        """Parse a single task line into a Task object."""
        status = TaskStatus.from_marker(marker)
        priority = Priority.MEDIUM

        # Extract priority from (high)/(medium)/(low)
        prio_match = self.PRIORITY_RE.search(text)
        if prio_match:
            priority = Priority.from_tag(prio_match.group(1))
            text = self.PRIORITY_RE.sub("", text).strip()

        # Extract assignee
        assignee = None
        assignee_match = self.ASSIGNEE_RE.search(text)
        if assignee_match:
            assignee = assignee_match.group(1)
            text = self.ASSIGNEE_RE.sub("", text).strip()

        # Extract tags
        tags = self.TAG_RE.findall(text)
        text = self.TAG_RE.sub("", text).strip()

        # Extract phase tag
        phase = None
        phase_match = self.PHASE_TAG_RE.search(text)
        if phase_match:
            phase = phase_match.group(1)
            text = self.PHASE_TAG_RE.sub("", text).strip()

        title = text.strip().strip("-").strip()

        return Task(
            title=title,
            status=status,
            priority=priority,
            assignee=assignee,
            tags=tags,
            phase=phase,
            line_number=line_num,
        )

    def parse_file(self, filepath: str) -> Workflow:
        """Parse a markdown file into a Workflow object."""
        path = Path(filepath)
        content = path.read_text(encoding="utf-8")
        return self.parse(content, source_file=str(path))
