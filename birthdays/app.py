import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request

# Configure application
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "cs50-birthdays-dev-key")

# Ensure templates are auto-reloaded
app.config["TEMPLATES_AUTO_RELOAD"] = True

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///birthdays.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        month_raw = request.form.get("month")
        day_raw = request.form.get("day")

        if not name or not month_raw or not day_raw:
            flash("Please provide a name, month, and day.")
            return redirect("/")

        try:
            month = int(month_raw)
            day = int(day_raw)
        except ValueError:
            flash("Month and day must be numbers.")
            return redirect("/")

        if month < 1 or month > 12 or day < 1 or day > 31:
            flash("Month must be between 1 and 12, and day between 1 and 31.")
            return redirect("/")

        db.execute(
            "INSERT INTO birthdays (name, month, day) VALUES(?, ?, ?)",
            name,
            month,
            day,
        )
        return redirect("/")

    else:
        birthdays = db.execute("SELECT id, name, month, day FROM birthdays ORDER BY month, day, name")
        return render_template("index.html", birthdays=birthdays)

