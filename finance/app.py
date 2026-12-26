import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""
    user_id = session["user_id"]

    rows = db.execute(
        """
        SELECT symbol, SUM(shares) AS shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING shares > 0
        ORDER BY symbol
        """,
        user_id,
    )

    holdings = []
    stocks_total = 0.0

    for row in rows:
        quote_data = lookup(row["symbol"])
        if quote_data is None:
            continue
        price = float(quote_data["price"])
        total = price * row["shares"]
        stocks_total += total
        holdings.append(
            {
                "symbol": row["symbol"],
                "shares": row["shares"],
                "price": price,
                "total": total,
            }
        )

    user_rows = db.execute("SELECT cash FROM users WHERE id = ?", user_id)
    cash = float(user_rows[0]["cash"]) if user_rows else 0.0
    grand_total = stocks_total + cash

    return render_template(
        "index.html",
        holdings=holdings,
        cash=cash,
        grand_total=grand_total,
    )


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "POST":
        symbol = (request.form.get("symbol") or "").strip().upper()
        shares_raw = (request.form.get("shares") or "").strip()

        if not symbol:
            return apology("must provide symbol", 400)

        quote_data = lookup(symbol)
        if quote_data is None:
            return apology("invalid symbol", 400)

        try:
            shares = int(shares_raw)
        except ValueError:
            return apology("shares must be a positive integer", 400)

        if shares <= 0 or str(shares) != shares_raw:
            return apology("shares must be a positive integer", 400)

        price = float(quote_data["price"])
        cost = price * shares
        user_id = session["user_id"]

        user_rows = db.execute("SELECT cash FROM users WHERE id = ?", user_id)
        cash = float(user_rows[0]["cash"])

        if cash < cost:
            return apology("can't afford", 400)

        db.execute(
            "UPDATE users SET cash = cash - ? WHERE id = ?",
            cost,
            user_id,
        )
        db.execute(
            """
            INSERT INTO transactions (user_id, symbol, shares, price)
            VALUES (?, ?, ?, ?)
            """,
            user_id,
            quote_data["symbol"],
            shares,
            price,
        )

        flash(f"Bought {shares} of {quote_data['symbol']}!")
        return redirect("/")

    return render_template("buy.html")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""
    user_id = session["user_id"]
    transactions = db.execute(
        """
        SELECT symbol, shares, price, transacted
        FROM transactions
        WHERE user_id = ?
        ORDER BY transacted DESC, id DESC
        """,
        user_id,
    )
    return render_template("history.html", transactions=transactions)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""
    if request.method == "POST":
        symbol = (request.form.get("symbol") or "").strip().upper()
        if not symbol:
            return apology("must provide symbol", 400)

        quote_data = lookup(symbol)
        if quote_data is None:
            return apology("invalid symbol", 400)

        return render_template("quoted.html", quote=quote_data)

    return render_template("quote.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        confirmation = request.form.get("confirmation") or ""

        if not username:
            return apology("must provide username", 400)
        if not password:
            return apology("must provide password", 400)
        if password != confirmation:
            return apology("passwords do not match", 400)

        password_hash = generate_password_hash(password)

        try:
            user_id = db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                username,
                password_hash,
            )
        except (ValueError, RuntimeError):
            return apology("username already exists", 400)

        if not user_id:
            return apology("registration failed", 400)

        session["user_id"] = user_id
        flash("Registered!")
        return redirect("/")

    return render_template("register.html")


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""
    user_id = session["user_id"]

    owned_rows = db.execute(
        """
        SELECT symbol, SUM(shares) AS shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING shares > 0
        ORDER BY symbol
        """,
        user_id,
    )
    owned_map = {row["symbol"]: row["shares"] for row in owned_rows}

    if request.method == "POST":
        symbol = (request.form.get("symbol") or "").strip().upper()
        shares_raw = (request.form.get("shares") or "").strip()

        if not symbol or symbol not in owned_map:
            return apology("must select an owned stock", 400)

        try:
            shares = int(shares_raw)
        except ValueError:
            return apology("shares must be a positive integer", 400)

        if shares <= 0 or str(shares) != shares_raw:
            return apology("shares must be a positive integer", 400)

        if shares > owned_map[symbol]:
            return apology("too many shares", 400)

        quote_data = lookup(symbol)
        if quote_data is None:
            return apology("unable to fetch quote", 400)

        price = float(quote_data["price"])
        proceeds = price * shares

        db.execute(
            "UPDATE users SET cash = cash + ? WHERE id = ?",
            proceeds,
            user_id,
        )
        db.execute(
            """
            INSERT INTO transactions (user_id, symbol, shares, price)
            VALUES (?, ?, ?, ?)
            """,
            user_id,
            symbol,
            -shares,
            price,
        )

        flash(f"Sold {shares} of {symbol}!")
        return redirect("/")

    return render_template("sell.html", stocks=owned_rows)


@app.route("/add_cash", methods=["GET", "POST"])
@login_required
def add_cash():
    """Add additional cash to user account"""
    if request.method == "POST":
        amount_raw = (request.form.get("amount") or "").strip()
        try:
            amount = float(amount_raw)
        except ValueError:
            return apology("amount must be a positive number", 400)

        if amount <= 0:
            return apology("amount must be a positive number", 400)

        db.execute(
            "UPDATE users SET cash = cash + ? WHERE id = ?",
            amount,
            session["user_id"],
        )
        flash(f"Added {usd(amount)}!")
        return redirect("/")

    return render_template("add_cash.html")
