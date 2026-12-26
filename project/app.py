# Final Project: Personal Expense & Budget Tracker (CS50x)
# Built with assistance from Gemini for boilerplate structure and debugging.

import csv
import io
import os
from datetime import date

from cs50 import SQL
from flask import Flask, Response, flash, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-expense-tracker-key")

db = SQL("sqlite:///expenses.db")

CATEGORIES = [
    "Food",
    "Transport",
    "Rent & Bills",
    "Shopping",
    "Health",
    "Education",
    "Entertainment",
    "Other",
]


def init_db():
    """Create tables if they do not exist."""
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL UNIQUE,
            monthly_limit NUMERIC NOT NULL CHECK (monthly_limit > 0)
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount NUMERIC NOT NULL CHECK (amount > 0),
            category TEXT NOT NULL,
            note TEXT DEFAULT '',
            spent_on TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.execute("CREATE INDEX IF NOT EXISTS idx_expenses_spent_on ON expenses (spent_on)")
    db.execute("CREATE INDEX IF NOT EXISTS idx_expenses_category ON expenses (category)")


init_db()


def format_inr(value):
    """Format a number in Indian Rupee style."""
    try:
        amount = float(value)
    except (TypeError, ValueError):
        amount = 0.0
    return f"₹{amount:,.2f}"


app.jinja_env.filters["inr"] = format_inr


def valid_month(month_str):
    """Validate YYYY-MM format."""
    if not month_str or len(month_str) != 7 or month_str[4] != "-":
        return False
    year, mon = month_str[:4], month_str[5:]
    if not (year.isdigit() and mon.isdigit()):
        return False
    return 1 <= int(mon) <= 12


@app.route("/")
def index():
    """Dashboard with monthly budget summary, filters, and expenses table."""
    selected_month = request.args.get("month") or date.today().strftime("%Y-%m")
    if not valid_month(selected_month):
        selected_month = date.today().strftime("%Y-%m")

    selected_category = request.args.get("category", "")

    if selected_category and selected_category in CATEGORIES:
        expenses = db.execute(
            """
            SELECT id, amount, category, note, spent_on, created_at
            FROM expenses
            WHERE strftime('%Y-%m', spent_on) = ? AND category = ?
            ORDER BY spent_on DESC, id DESC
            """,
            selected_month,
            selected_category,
        )
    else:
        selected_category = ""
        expenses = db.execute(
            """
            SELECT id, amount, category, note, spent_on, created_at
            FROM expenses
            WHERE strftime('%Y-%m', spent_on) = ?
            ORDER BY spent_on DESC, id DESC
            """,
            selected_month,
        )

    total_row = db.execute(
        """
        SELECT COALESCE(SUM(amount), 0) AS total
        FROM expenses
        WHERE strftime('%Y-%m', spent_on) = ?
        """,
        selected_month,
    )
    total_spent = float(total_row[0]["total"])

    budget_rows = db.execute(
        "SELECT monthly_limit FROM budgets WHERE month = ?",
        selected_month,
    )
    monthly_limit = float(budget_rows[0]["monthly_limit"]) if budget_rows else None
    remaining = (monthly_limit - total_spent) if monthly_limit is not None else None

    category_rows = db.execute(
        """
        SELECT category, COALESCE(SUM(amount), 0) AS total
        FROM expenses
        WHERE strftime('%Y-%m', spent_on) = ?
        GROUP BY category
        ORDER BY total DESC
        """,
        selected_month,
    )

    return render_template(
        "index.html",
        expenses=expenses,
        categories=CATEGORIES,
        selected_month=selected_month,
        selected_category=selected_category,
        total_spent=total_spent,
        monthly_limit=monthly_limit,
        remaining=remaining,
        category_rows=category_rows,
        today=date.today().isoformat(),
    )


@app.route("/add", methods=["POST"])
def add_expense():
    """Add a new expense."""
    amount_raw = (request.form.get("amount") or "").strip()
    category = (request.form.get("category") or "").strip()
    note = (request.form.get("note") or "").strip()
    spent_on = (request.form.get("spent_on") or date.today().isoformat()).strip()

    try:
        amount = float(amount_raw)
    except ValueError:
        flash("Amount must be a valid number.", "danger")
        return redirect(url_for("index"))

    if amount <= 0:
        flash("Amount must be greater than zero.", "danger")
        return redirect(url_for("index"))

    if category not in CATEGORIES:
        flash("Please choose a valid category.", "danger")
        return redirect(url_for("index"))

    db.execute(
        """
        INSERT INTO expenses (amount, category, note, spent_on)
        VALUES (?, ?, ?, ?)
        """,
        amount,
        category,
        note,
        spent_on,
    )
    flash("Expense added.", "success")
    month = spent_on[:7] if valid_month(spent_on[:7]) else date.today().strftime("%Y-%m")
    return redirect(url_for("index", month=month))


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    """Delete an expense by ID."""
    month = request.form.get("month") or date.today().strftime("%Y-%m")
    db.execute("DELETE FROM expenses WHERE id = ?", expense_id)
    flash("Expense deleted.", "info")
    return redirect(url_for("index", month=month))


@app.route("/budget", methods=["POST"])
def set_budget():
    """Create or update the monthly budget limit."""
    month = (request.form.get("month") or date.today().strftime("%Y-%m")).strip()
    limit_raw = (request.form.get("monthly_limit") or "").strip()

    if not valid_month(month):
        flash("Invalid month format.", "danger")
        return redirect(url_for("index"))

    try:
        monthly_limit = float(limit_raw)
    except ValueError:
        flash("Budget must be a valid number.", "danger")
        return redirect(url_for("index", month=month))

    if monthly_limit <= 0:
        flash("Budget must be greater than zero.", "danger")
        return redirect(url_for("index", month=month))

    existing = db.execute("SELECT id FROM budgets WHERE month = ?", month)
    if existing:
        db.execute(
            "UPDATE budgets SET monthly_limit = ? WHERE month = ?",
            monthly_limit,
            month,
        )
    else:
        db.execute(
            "INSERT INTO budgets (month, monthly_limit) VALUES (?, ?)",
            month,
            monthly_limit,
        )

    flash(f"Budget for {month} saved.", "success")
    return redirect(url_for("index", month=month))


@app.route("/api/summary")
def api_summary():
    """Return category totals as JSON for Chart.js."""
    month = request.args.get("month") or date.today().strftime("%Y-%m")
    if not valid_month(month):
        month = date.today().strftime("%Y-%m")

    rows = db.execute(
        """
        SELECT category, COALESCE(SUM(amount), 0) AS total
        FROM expenses
        WHERE strftime('%Y-%m', spent_on) = ?
        GROUP BY category
        ORDER BY total DESC
        """,
        month,
    )
    return jsonify(
        {
            "month": month,
            "labels": [r["category"] for r in rows],
            "values": [float(r["total"]) for r in rows],
        }
    )


@app.route("/export.csv")
def export_csv():
    """Download filtered expenses as CSV."""
    month = request.args.get("month") or date.today().strftime("%Y-%m")
    if not valid_month(month):
        month = date.today().strftime("%Y-%m")

    rows = db.execute(
        """
        SELECT id, spent_on, category, note, amount
        FROM expenses
        WHERE strftime('%Y-%m', spent_on) = ?
        ORDER BY spent_on ASC, id ASC
        """,
        month,
    )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "date", "category", "note", "amount"])
    for r in rows:
        writer.writerow([r["id"], r["spent_on"], r["category"], r["note"], r["amount"]])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=expenses-{month}.csv"},
    )
