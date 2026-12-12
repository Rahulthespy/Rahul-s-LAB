from __future__ import annotations

import argparse
from pathlib import Path

from src.tracker import TaskTracker


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Lab Task Tracker")
    parser.add_argument(
        "--db",
        default=".lab/tasks.json",
        help="Path to the tracker JSON file (default: .lab/tasks.json)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title", help="Task title")

    subparsers.add_parser("list", help="List tasks")

    done_parser = subparsers.add_parser("done", help="Mark task as completed")
    done_parser.add_argument("id", type=int, help="Task id")

    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("id", type=int, help="Task id")

    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    tracker = TaskTracker(Path(args.db))

    if args.command == "add":
        task = tracker.add_task(args.title)
        print(f"Added task #{task.id}: {task.title}")
    elif args.command == "list":
        tasks = tracker.list_tasks()
        if not tasks:
            print("No tasks yet.")
            return

        for task in tasks:
            status = "✅" if task.done else "⬜"
            print(f"{status} [{task.id}] {task.title}")
    elif args.command == "done":
        task = tracker.complete_task(args.id)
        print(f"Completed task #{task.id}: {task.title}")
    elif args.command == "delete":
        tracker.delete_task(args.id)
        print(f"Deleted task #{args.id}")


if __name__ == "__main__":
    main()
