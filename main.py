
from flask import Flask, render_template, request, redirect, url_for
import json
import os
import uuid

app = Flask(__name__)

FILE_NAME = "tasks.json"


# Load tasks from JSON
def load_tasks():
    if not os.path.exists(FILE_NAME):
        return []

    try:
        with open(FILE_NAME, "r") as file:
            data = json.load(file)

            if isinstance(data, list):
                return data

            return []

    except (json.JSONDecodeError, OSError):
        return []


# Save tasks into JSON
def save_tasks():
    with open(FILE_NAME, "w") as file:
        json.dump(tasks, file, indent=4)


# Store all tasks
tasks = load_tasks()


# Home page
@app.route("/")

def home():
    total_tasks = len(tasks)

    completed_tasks = sum(
        1 for task in tasks if task["completed"]
    )

    pending_tasks = total_tasks - completed_tasks

    if total_tasks > 0:
        progress = round(
            (completed_tasks / total_tasks) * 100
        )
    else:
        progress = 0

    filter_type = request.args.get("filter", "all")

    if filter_type == "completed":
        displayed_tasks = [
            task for task in tasks if task["completed"]
        ]

    elif filter_type == "pending":
        displayed_tasks = [
            task for task in tasks if not task["completed"]
        ]

    else:
        displayed_tasks = tasks

    return render_template(
        "index.html",
        tasks=displayed_tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        progress=progress,
        filter_type=filter_type
    )


# Add a new task
@app.route("/add", methods=["POST"])
def add_task():
    task_name = request.form.get("task", "").strip()

    if task_name:
        task = {
            "id": str(uuid.uuid4()),
            "name": task_name,
            "completed": False
        }

        tasks.append(task)
        save_tasks()

    return redirect(url_for("home"))


# Complete or undo a task
@app.route("/complete/<task_id>", methods=["POST"])
def complete_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = not task["completed"]
            save_tasks()
            break

    return redirect(url_for("home"))


# Delete a task
@app.route("/delete/<task_id>", methods=["POST"])
def delete_task(task_id):
    global tasks

    tasks = [task for task in tasks if task["id"] != task_id]
    save_tasks()

    return redirect(url_for("home"))


# Start application
if __name__ == "__main__":
    app.run(debug=True)
