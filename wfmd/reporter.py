"""Report generators for parsed workflows."""

import json
from .models import Workflow, TaskStatus


class TextReporter:
    """Generates human-readable text/bubble reports."""

    def report(self, workflow: Workflow) -> str:
        """Generate a full progress report."""
        lines = []
        lines.append(f"📋 {workflow.title}")
        lines.append(f"{'=' * 50}")
        lines.append(f"进度: {workflow.completed_tasks}/{workflow.total_tasks} ({workflow.progress_pct}%)")
        lines.append("")

        for phase in workflow.phases:
            done = sum(1 for t in phase.tasks if t.is_done)
            lines.append(f"## {phase.name}  [{done}/{len(phase.tasks)}]")

            if not phase.tasks:
                lines.append("  (空)")
                lines.append("")
                continue

            for task in phase.tasks:
                prefix = task.status_emoji
                prio_tag = f"({task.priority.value})" if task.priority.value != "medium" else ""
                assignee = f" @{task.assignee}" if task.assignee else ""
                tags = f" {' '.join('#' + t for t in task.tags)}" if task.tags else ""
                lines.append(f"  {prefix} {task.title}{prio_tag}{assignee}{tags}")

            lines.append("")

        if workflow.phases:
            lines.append(f"{'=' * 50}")
            lines.append(f"来源: {workflow.source_file or 'stdin'}")
            lines.append(f"解析时间: {workflow.parsed_at}")

        return "\n".join(lines)

    def summary(self, workflow: Workflow) -> str:
        """Generate a one-line summary."""
        title = workflow.title or "Untitled"
        phase_summaries = []
        for p in workflow.phases:
            done = sum(1 for t in p.tasks if t.is_done)
            phase_summaries.append(f"{p.name}: {done}/{len(p.tasks)}")
        return (
            f"📊 {title} — {workflow.progress_pct}% "
            f"({workflow.completed_tasks}/{workflow.total_tasks}) "
            f"| {' | '.join(phase_summaries)}"
        )


class JsonReporter:
    """Generates JSON output for programmatic use."""

    def report(self, workflow: Workflow) -> str:
        """Generate a JSON report."""
        data = {
            "title": workflow.title,
            "total_tasks": workflow.total_tasks,
            "completed_tasks": workflow.completed_tasks,
            "progress_pct": workflow.progress_pct,
            "source_file": workflow.source_file,
            "parsed_at": workflow.parsed_at,
            "phases": [
                {
                    "name": p.name,
                    "level": p.level,
                    "total": len(p.tasks),
                    "completed": sum(1 for t in p.tasks if t.is_done),
                    "tasks": [
                        {
                            "title": t.title,
                            "status": t.status.value,
                            "priority": t.priority.value,
                            "assignee": t.assignee,
                            "tags": t.tags,
                            "phase": t.phase,
                            "line": t.line_number,
                        }
                        for t in p.tasks
                    ],
                }
                for p in workflow.phases
            ],
        }
        return json.dumps(data, indent=2, ensure_ascii=False)


class MarkdownReporter:
    """Generates markdown report that can be committed back."""

    def report(self, workflow: Workflow) -> str:
        """Generate a markdown report."""
        lines = []
        lines.append(f"# {workflow.title} — 进度报告")
        lines.append("")
        lines.append(f"> 总进度: **{workflow.progress_pct}%** ({workflow.completed_tasks}/{workflow.total_tasks})")
        lines.append("")

        # Progress bar
        bar_len = 30
        filled = int(bar_len * workflow.progress_pct / 100)
        bar = f"[{'█' * filled}{'░' * (bar_len - filled)}]"
        lines.append(f"{bar} {workflow.progress_pct}%")
        lines.append("")

        for phase in workflow.phases:
            done = sum(1 for t in phase.tasks if t.is_done)
            blocked = sum(1 for t in phase.tasks if t.status == TaskStatus.BLOCKED)
            phase_pct = round(done / len(phase.tasks) * 100, 1) if phase.tasks else 0

            lines.append(f"## {phase.name}")
            lines.append("")
            lines.append(f"- 进度: **{phase_pct}%** ({done}/{len(phase.tasks)})")
            if blocked:
                lines.append(f"- 🚫 阻塞: {blocked} 个任务")
            lines.append("")

            for task in phase.tasks:
                icon = task.status_emoji
                prio = f" `[{task.priority.value}]`" if task.priority.value != "medium" else ""
                who = f" `@{task.assignee}`" if task.assignee else ""
                tg = f" {' '.join(f'`#{t}`' for t in task.tags)}" if task.tags else ""
                lines.append(f"- {icon} {task.title}{prio}{who}{tg}")

            lines.append("")

        lines.append("---")
        lines.append(f"由 wfmd v0.1.0 自动生成 · {workflow.parsed_at}")
        return "\n".join(lines)
