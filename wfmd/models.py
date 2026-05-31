"""Data models for parsed workflow tasks."""

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
from datetime import datetime


class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"

    @classmethod
    def from_marker(cls, marker: str) -> "TaskStatus":
        mapping = {
            " ": TaskStatus.PENDING,
            "-": TaskStatus.PENDING,
            "x": TaskStatus.COMPLETED,
            "/": TaskStatus.IN_PROGRESS,
            "!": TaskStatus.BLOCKED,
        }
        return mapping.get(marker.strip().lower(), TaskStatus.PENDING)


class Priority(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

    @classmethod
    def from_tag(cls, tag: str) -> "Priority":
        mapping = {
            "high": Priority.HIGH,
            "urgent": Priority.HIGH,
            "critical": Priority.HIGH,
            "medium": Priority.MEDIUM,
            "normal": Priority.MEDIUM,
            "low": Priority.LOW,
            "minor": Priority.LOW,
        }
        return mapping.get(tag.strip().lower(), Priority.MEDIUM)


@dataclass
class Task:
    """A single task parsed from markdown."""

    title: str
    status: TaskStatus = TaskStatus.PENDING
    priority: Priority = Priority.MEDIUM
    assignee: Optional[str] = None
    tags: list[str] = field(default_factory=list)
    phase: Optional[str] = None
    line_number: int = 0

    @property
    def is_done(self) -> bool:
        return self.status == TaskStatus.COMPLETED

    @property
    def status_emoji(self) -> str:
        mapping = {
            TaskStatus.PENDING: "⬜",
            TaskStatus.IN_PROGRESS: "🔄",
            TaskStatus.COMPLETED: "✅",
            TaskStatus.BLOCKED: "🚫",
            TaskStatus.CANCELLED: "❌",
        }
        return mapping.get(self.status, "⬜")


@dataclass
class Workflow:
    """A parsed workflow document containing phases and tasks."""

    title: str = ""
    phases: list["Phase"] = field(default_factory=list)
    source_file: Optional[str] = None
    parsed_at: str = field(default_factory=lambda: datetime.now().isoformat())

    @property
    def total_tasks(self) -> int:
        return sum(len(p.tasks) for p in self.phases)

    @property
    def completed_tasks(self) -> int:
        return sum(1 for p in self.phases for t in p.tasks if t.is_done)

    @property
    def progress_pct(self) -> float:
        if self.total_tasks == 0:
            return 0.0
        return round(self.completed_tasks / self.total_tasks * 100, 1)


@dataclass
class Phase:
    """A phase/section containing related tasks."""

    name: str
    tasks: list[Task] = field(default_factory=list)
    level: int = 2  # heading level
