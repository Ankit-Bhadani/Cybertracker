from flask import Blueprint, request, redirect
from models import db, Task, Log, Output
import datetime

bp = Blueprint('tasks', __name__)

@bp.route("/add_task", methods=["POST"])
def add_task():
    task = request.form.get("task")
    new_task = Task(task=task)
    db.session.add(new_task)
    db.session.commit()
    return redirect("/dashboard")

@bp.route("/complete_task/<int:id>")
def complete_task(id):
    task = Task.query.get(id)
    task.completed = True
    db.session.commit()
    return redirect("/dashboard")

@bp.route("/log_day", methods=["POST"])
def log_day():
    log = Log(
        date=str(datetime.date.today()),
        learned=request.form.get("learned"),
        practiced=request.form.get("practiced"),
        difficulty=int(request.form.get("difficulty"))
    )
    db.session.add(log)
    db.session.commit()
    return redirect("/dashboard")

@bp.route("/add_output", methods=["POST"])
def add_output():
    output = Output(
        type=request.form.get("type"),
        name=request.form.get("name")
    )
    db.session.add(output)
    db.session.commit()
    return redirect("/dashboard")