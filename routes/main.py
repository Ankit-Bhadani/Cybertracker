from flask import Blueprint, render_template
from models import Log, Task, Output

bp = Blueprint('main', __name__)

@bp.route("/")
def index():
    return render_template("index.html")

@bp.route("/dashboard")
def dashboard():
    logs = Log.query.all()
    tasks = Task.query.all()
    outputs = Output.query.all()

    return render_template(
        "dashboard.html",
        logs=logs,
        tasks=tasks,
        outputs=outputs
    )