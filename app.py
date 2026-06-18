from flask import Flask, render_template, request,redirect,url_for
from datetime import datetime
import calendar
import sqlite3

app = Flask(__name__)


# -----------------------------
# SAVE TASK TO DATABASE
# -----------------------------
def save_task(task_name, task_date):

    conn = sqlite3.connect("calendar.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO tasks (task_name, task_date)
        VALUES (?, ?)
        """,
        (task_name, task_date)
    )

    conn.commit()
    conn.close()


# -----------------------------
# LOAD TASKS FOR MONTH
# -----------------------------
def get_tasks_for_month(year, month):

    conn = sqlite3.connect("calendar.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT task_name, task_date
        FROM tasks
        WHERE task_date LIKE ?
        """,
        (f"{year}-{month}-%",)
    )

    rows = cursor.fetchall()

    conn.close()

    calendar_events = {}

    for task_name, task_date in rows:

        day = int(task_date.split("-")[2])

        if day not in calendar_events:
            calendar_events[day] = []

        calendar_events[day].append(task_name)

    return calendar_events


# -----------------------------
# HOME PAGE
# -----------------------------
@app.route("/")
def home():

    month = request.args.get("month", type=int)
    year = request.args.get("year", type=int)

    now = datetime.now()

    if month is None:
        month = now.month

    if year is None:
        year = now.year

    today_day = now.day
    today_month = now.month
    today_year = now.year

    # Previous month
    if month == 1:
        prev_month = 12
        prev_year = year - 1
    else:
        prev_month = month - 1
        prev_year = year

    # Next month
    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year

    month_name = calendar.month_name[month]

    cal = calendar.monthcalendar(year, month)

    # Load tasks from SQLite
    calendar_events = get_tasks_for_month(year, month)

    return render_template(
        "calendar.html",
        month=month_name,
        month_num=month,
        year=year,
        cal=cal,
        events=calendar_events,
        prev_month=prev_month,
        prev_year=prev_year,
        next_month=next_month,
        next_year=next_year,
        today_day=today_day,
        today_month=today_month,
        today_year=today_year
    )


# -----------------------------
# ADD TASK
# -----------------------------
@app.route("/add-task", methods=["GET", "POST"])
def add_task():

    day = request.args.get("day", type=int)
    month = request.args.get("month", type=int)
    year = request.args.get("year", type=int)

    if request.method == "POST":

        task = request.form.get("task")

        date_key = f"{year}-{month}-{day}"

        save_task(task, date_key)

        return redirect(
            url_for(
                "home",
                month=month,
                year=year
            )
        )

    return render_template(
        "add_task.html",
        day=day,
        month=month,
        year=year
    )


# -----------------------------
# RUN APP
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)