
from datetime import date


def sort_tasks(tasks):
    return sorted(
        tasks,
        key=lambda task: (
            date.fromisoformat(task["deadline"]),
            task.get("priority", 1)
        )
    )
