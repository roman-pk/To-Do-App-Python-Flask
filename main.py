import os
import random
import string

import pandas as pd
from flask import Flask, abort, redirect, render_template, request, url_for

DATA_FILE = "to_do_list.csv"
COLUMNS = ["task", "created_date", "due_date", "status", "task_id", "due_status"]


def load_todos():
    """Load tasks from the CSV file, creating an empty list on first run."""
    if not os.path.exists(DATA_FILE):
        return pd.DataFrame(columns=COLUMNS)
    return pd.read_csv(DATA_FILE, dtype=str, keep_default_na=False)


def save_todos():
    todos.to_csv(DATA_FILE, index=False)


todos = load_todos()


def assign_taskid():
    task_ids = set(todos["task_id"])
    id_length = 5
    characters = string.ascii_lowercase + string.digits
    while True:
        new_id = "t" + "".join(random.choice(characters) for _ in range(id_length))
        if new_id not in task_ids:
            return new_id


def due_status(due_date):
    # Dates are stored as YYYY-MM-DD strings, so they compare correctly as text
    if not due_date:
        return "No due date"
    today = pd.Timestamp.now().strftime("%Y-%m-%d")
    if due_date == today:
        return "Due today"
    if due_date > today:
        return "On time"
    return "Past due"


app = Flask(__name__)


@app.route("/")
def index():
    # Update tasks' due_status whenever the user visits the home page
    todos["due_status"] = todos["due_date"].apply(due_status)
    return render_template("index.html", todos=todos.to_dict(orient="records"))


@app.route("/add_task", methods=["POST"])
def add_task():
    task = request.form.get("task", "").strip()
    due_date = request.form.get("due_date", "").strip()
    if not task or not due_date:
        return redirect(url_for("index"))

    todos.loc[len(todos)] = {
        "task": task,
        "created_date": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
        "due_date": due_date,
        "status": "open",
        "task_id": assign_taskid(),
        "due_status": "",
    }
    save_todos()
    return redirect(url_for("index"))


@app.route("/update_todo", methods=["POST"])
def update_todo():
    matches = todos.index[todos["task_id"] == request.form.get("task_id")]
    if len(matches) == 0:
        abort(404)
    task_index = matches[0]

    button_pushed = request.form.get("update_todo")
    if button_pushed == "update":
        task = request.form.get("task", "").strip()
        due_date = request.form.get("due_date", "").strip()
        if task:
            todos.at[task_index, "task"] = task
        if due_date:
            todos.at[task_index, "due_date"] = due_date
    elif button_pushed == "complete":
        todos.at[task_index, "status"] = "complete"
    save_todos()
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Set FLASK_DEBUG=1 to turn on the debugger and auto-reload while developing
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
