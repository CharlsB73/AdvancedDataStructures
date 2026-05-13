"""
App: Task Scheduler
Uses: PriorityQueue (MinHeap)

Simulates a hospital triage / OS task scheduler where tasks are processed
in priority order, not arrival order.
"""

import sys
import os

from Classes.heap import PriorityQueue
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Task:
    name: str
    priority: int          # 1 = urgent, 10 = low
    description: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    estimated_minutes: int = 5

    def __str__(self):
        return (f"[P{self.priority}] {self.name} "
                f"(~{self.estimated_minutes}min) — {self.description}")


class TaskScheduler:
    """
    Priority-based task scheduler.
    Tasks with lower priority numbers are processed first.
    """

    def __init__(self, name: str = "Scheduler"):
        self.name = name
        self._queue: PriorityQueue = PriorityQueue()
        self._completed: list[Task] = []
        self._total_minutes: int = 0

    def add_task(self, name: str, priority: int, description: str = "",
                 estimated_minutes: int = 5):
        """Enqueue a new task."""
        if not 1 <= priority <= 10:
            raise ValueError("Priority must be between 1 (urgent) and 10 (low)")
        task = Task(name, priority, description, estimated_minutes=estimated_minutes)
        self._queue.enqueue(task, priority)
        print(f"  ✓ Added: {task}")

    def process_next(self) -> Optional[Task]:
        """Process the highest-priority task."""
        if not self._queue:
            print("  ✗ No tasks in queue.")
            return None
        task, priority = self._queue.dequeue()
        self._completed.append(task)
        self._total_minutes += task.estimated_minutes
        print(f"  ▶ Processing: {task}")
        return task

    def process_all(self):
        """Process every task in priority order."""
        print(f"\n{'═'*50}")
        print(f"  {self.name} — Processing {len(self._queue)} tasks")
        print(f"{'═'*50}")
        while self._queue:
            self.process_next()
        print(f"{'─'*50}")
        print(f"  ✅ Done. Total time: ~{self._total_minutes} min")

    def peek_next(self):
        """See the next task without processing it."""
        if not self._queue:
            return None
        task, _ = self._queue.peek()
        return task

    def summary(self):
        print(f"\n── Completed Tasks ({len(self._completed)}) ──")
        for i, task in enumerate(self._completed, 1):
            print(f"  {i}. {task}")
        print(f"  Total estimated time: {self._total_minutes} min")

    def __len__(self):
        return len(self._queue)


# ── demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    scheduler = TaskScheduler("Hospital Triage")

    print("Adding patients...")
    scheduler.add_task("Patient A - Chest Pain",    priority=1,  description="Acute MI suspected",         estimated_minutes=30)
    scheduler.add_task("Patient B - Broken Arm",    priority=4,  description="Stable fracture",            estimated_minutes=60)
    scheduler.add_task("Patient C - Headache",      priority=7,  description="Mild, no other symptoms",    estimated_minutes=15)
    scheduler.add_task("Patient D - Anaphylaxis",   priority=1,  description="Severe allergic reaction",   estimated_minutes=20)
    scheduler.add_task("Patient E - Sprained Ankle",priority=6,  description="Minor injury",               estimated_minutes=20)
    scheduler.add_task("Patient F - High Fever",    priority=3,  description="39.5°C, child",              estimated_minutes=25)

    print(f"\nNext up: {scheduler.peek_next()}")
    scheduler.process_all()
    scheduler.summary()
