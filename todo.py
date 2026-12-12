
"""
To-Do Manager with File Storage
A command-line task manager using JSON persistence.
"""

import json
from datetime import datetime
from pathlib import Path

TASK_FILE = Path(__file__).with_name("tasks.json")


def load_tasks():
    """Load tasks from JSON. Recover safely if the file is missing or damaged."""
    if not TASK_FILE.exists():
        print("Warning: tasks.json not found. Starting with an empty task list.")
        return []

    try:
        with TASK_FILE.open("r", encoding="utf-8") as file:
            tasks = json.load(file)

        if not isinstance(tasks, list):
            raise ValueError("JSON must contain a list of tasks.")

        for task in tasks:
            if not isinstance(task, dict):
                raise ValueError("Invalid task format.")
            if not all(key in task for key in ("id", "title", "due_date", "done")):
                raise ValueError("A task is missing required fields.")
            if not isinstance(task["id"], int) or isinstance(task["id"], bool):
                raise ValueError("Task ID must be an integer.")
            if not isinstance(task["title"], str) or not task["title"].strip():
                raise ValueError("Task title must not be empty.")
            if not isinstance(task["done"], bool):
                raise ValueError("Task done status must be true or false.")

            due_date = task["due_date"]
            if due_date is not None:
                validate_date(due_date)

        return tasks

    except (json.JSONDecodeError, OSError, ValueError, TypeError) as error:
        print(f"Warning: Could not load tasks ({error}). Starting fresh.")
        return []


def save_tasks(tasks):
    """Save all tasks to the JSON file."""
    try:
        with TASK_FILE.open("w", encoding="utf-8") as file:
            json.dump(tasks, file, indent=4)
        return True
    except OSError as error:
        print(f"Error saving tasks: {error}")
        return False


def validate_date(date_text):
    """Validate a date using the YYYY-MM-DD format."""
    try:
        parsed = datetime.strptime(date_text, "%Y-%m-%d")
        if parsed.strftime("%Y-%m-%d") != date_text:
            raise ValueError
        return date_text
    except (ValueError, TypeError):
        raise ValueError("Invalid date! Use YYYY-MM-DD format.")


def add_task(tasks):
    """Create and save a new task."""
    title = input("Enter task title: ").strip()

    if not title:
        print("Task title cannot be empty.")
        return

    due_date = input("Enter due date (YYYY-MM-DD) or press Enter to skip: ").strip()

    if due_date:
        try:
            validate_date(due_date)
        except ValueError as error:
            print(error)
            return
    else:
        due_date = None

    next_id = max((task["id"] for task in tasks), default=0) + 1

    task = {
        "id": next_id,
        "title": title,
        "due_date": due_date,
        "done": False
    }

    tasks.append(task)

    if save_tasks(tasks):
        print(f"Task added successfully! ID: {next_id}")
    else:
        tasks.remove(task)


def list_tasks(tasks):
    """Display tasks with pending tasks first, sorted by due date."""
    if not tasks:
        print("No tasks available.")
        return

    sorted_tasks = sorted(
        tasks,
        key=lambda task: (
            task["done"],
            task["due_date"] is None,
            task["due_date"] or ""
        )
    )

    print("\n========== YOUR TASKS ==========")

    for task in sorted_tasks:
        status = "Done" if task["done"] else "Pending"
        due = task["due_date"] or "No due date"

        print(f"ID: {task['id']}")
        print(f"Title: {task['title']}")
        print(f"Due Date: {due}")
        print(f"Status: {status}")
        print("-" * 30)


def mark_done(tasks):
    """Mark a task as completed using its ID."""
    try:
        task_id = int(input("Enter task ID to mark as done: "))
    except ValueError:
        print("Invalid ID! Please enter a number.")
        return

    for task in tasks:
        if task["id"] == task_id:
            if task["done"]:
                print("This task is already completed.")
                return

            task["done"] = True

            if save_tasks(tasks):
                print("Task marked as completed!")
            else:
                task["done"] = False
            return

    print(f"Task with ID {task_id} does not exist.")


def delete_task(tasks):
    """Delete a task using its ID."""
    try:
        task_id = int(input("Enter task ID to delete: "))
    except ValueError:
        print("Invalid ID! Please enter a number.")
        return

    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)

            if save_tasks(tasks):
                print("Task deleted successfully!")
            else:
                tasks.append(task)
            return

    print(f"Task with ID {task_id} does not exist.")


def main():
    """Run the interactive To-Do Manager."""
    tasks = load_tasks()

    print("\n========== TO-DO MANAGER ==========")

    while True:
        print("\nCommands:")
        print("add       - Add a new task")
        print("list      - Display all tasks")
        print("done <id> - Mark a task as completed")
        print("delete <id> - Delete a task")
        print("quit      - Exit the application")

        command = input("\nEnter command: ").strip().lower()

        if command == "add":
            add_task(tasks)

        elif command == "list":
            list_tasks(tasks)

        elif command.startswith("done "):
            parts = command.split()
            if len(parts) == 2:
                try:
                    task_id = int(parts[1])
                    original_input = input
                    # Reuse the mark_done function.
                    import builtins
                    builtins.input = lambda prompt="": str(task_id)
                    mark_done(tasks)
                except ValueError:
                    print("Invalid command! Use: done <id>")
                finally:
                    builtins.input = original_input
            else:
                print("Usage: done <id>")

        elif command.startswith("delete "):
            parts = command.split()
            if len(parts) == 2:
                try:
                    task_id = int(parts[1])
                    original_input = input
                    import builtins
                    builtins.input = lambda prompt="": str(task_id)
                    delete_task(tasks)
                except ValueError:
                    print("Invalid command! Use: delete <id>")
                finally:
                    builtins.input = original_input
            else:
                print("Usage: delete <id>")

        elif command == "quit":
            print("Tasks saved. Goodbye!")
            break

        elif command == "":
            continue

        else:
            print("Unknown command! Please try again.")


if __name__ == "__main__":
    main()
