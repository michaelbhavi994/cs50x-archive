# Personal Expense & Budget Tracker
#### Video Demo:  <https://youtu.be/C4cf9om66zc> 
#### Description:
A web-based personal expense and monthly budget tracker built with Python, Flask, SQLite (via the CS50 SQL library), HTML, Bootstrap 5, and Chart.js. The application allows users to record daily expenses with categories, dates, and notes, set and update monthly spending limits, monitor remaining balances in real time, filter records by month and category, visualize category breakdowns, delete entries, and export monthly data to CSV.

## Motivation & Problem Solved
After completing CS50x's C$50 Finance problem set, I wanted to build a practical everyday tool that avoids external market-API dependencies while still exercising full-stack persistence, validation, and data presentation. Tracking personal cash expenses—especially in Indian Rupees (₹)—is often harder when records are scattered across notes apps or chat messages. This project gives a single local dashboard for answering three questions: how much was spent this month, where it went, and how much budget remains.

## Project Structure & File Breakdown
- `app.py`: Core Flask application. Initializes the SQLite database (`expenses.db`) with `budgets` and `expenses` tables plus indexes, registers a custom `inr` Jinja filter, validates form inputs, handles CRUD routes (`/`, `/add`, `/delete/<id>`, `/budget`), serves JSON category totals (`/api/summary`) for Chart.js, and streams CSV exports (`/export.csv`).
- `expenses.db`: SQLite database storing `budgets` (unique `month` in `YYYY-MM` format and `monthly_limit`) and `expenses` (`id`, `amount`, `category`, `note`, `spent_on`, `created_at`).
- `templates/layout.html`: Base Jinja template providing the navigation bar, CSV export link, Bootstrap 5 alert banners, and Chart.js script hooks.
- `templates/index.html`: Main dashboard with summary KPI cards (Spent, Monthly Budget, Remaining), Add Expense form, Set Monthly Budget form, Chart.js doughnut chart, month/category filter controls, and the expenses table with per-row delete actions.
- `static/styles.css`: Lightweight visual polish for rounded cards and header borders.
- `requirements.txt`: Lists Python dependencies (`flask` and `cs50`).
- `README.md`: Project documentation, architecture notes, and demo link.

## Design Choices & Trade-Offs
- **SQLite + `cs50.SQL` without user authentication:** I chose a single-user local SQLite setup instead of multi-user accounts so the core budgeting workflow, filtering, charting, and CSV export stay focused and reliable during a 3-minute live demo. The trade-off is that it is intended for personal/local use rather than multi-tenant hosting.
- **Server-side validation & `YYYY-MM` filtering:** Form inputs are validated on the server (positive numeric amounts, allow-listed categories, valid `YYYY-MM` months) so bad requests cannot corrupt totals. Using `strftime('%Y-%m', spent_on)` keeps monthly rollups simple without extra ORM migrations.
- **Chart.js via JSON endpoint:** Fetching `/api/summary` keeps initial HTML rendering fast and separates chart data from table rendering.
- **AI Attribution:** Assistance from Gemini was used for boilerplate scaffolding, layout ideas, and debugging during development; all final integration, testing, and documentation were reviewed by me.

## How to Run
1. Navigate to the `project` directory.
2. Install dependencies from `requirements.txt` if needed (`pip install -r requirements.txt`).
3. Run `flask run --debug` and open the forwarded port in your browser.
