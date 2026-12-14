"""
Boiler Bites - Purdue Dining Halls app (CS348 Project)
Stack: Python 3 + Flask + SQLite

Run:
    pip install flask
    python app.py           # creates dining.db on first run
    open http://127.0.0.1:5000
"""
import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "dining.db")
MEAL_PERIODS = ["Breakfast", "Lunch", "Dinner"]  # fixed by a CHECK constraint, not a table

app = Flask(__name__)
app.secret_key = "cs348-dev-key"


# ---------------------------------------------------------------- database
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create tables and load sample data if the database doesn't exist yet."""
    if os.path.exists(DB_PATH):
        return
    con = sqlite3.connect(DB_PATH)
    with open(os.path.join(BASE_DIR, "schema.sql")) as f:
        con.executescript(f.read())
    with open(os.path.join(BASE_DIR, "seed.sql")) as f:
        con.executescript(f.read())
    con.commit()
    con.close()


# Lookup queries used to build dropdowns / checkboxes dynamically (Requirement 2c)
def all_courts():
    return get_db().execute(
        "SELECT court_id, name FROM DiningCourts ORDER BY name").fetchall()


def all_stations():
    return get_db().execute(
        """SELECT s.station_id, s.name, c.name AS court_name
           FROM Stations s JOIN DiningCourts c ON c.court_id = s.court_id
           ORDER BY c.name, s.name""").fetchall()


def all_allergens():
    return get_db().execute(
        "SELECT allergen_id, name FROM Allergens ORDER BY name").fetchall()


# ---------------------------------------------------------------- Stage 1
@app.route("/hello")
def hello():
    return render_template("hello.html")


@app.route("/")
def home():
    return render_template("home.html")


# ---------------------------------------------------------------- Requirement 1: CRUD on MenuItems
@app.route("/items")
def list_items():
    items = get_db().execute(
        """SELECT m.item_id, m.name, m.meal_period, m.calories, m.protein_g,
                  m.is_vegetarian, m.rating,
                  s.name AS station_name, c.name AS court_name,
                  (SELECT GROUP_CONCAT(a.name, ', ')
                     FROM ItemAllergens ia JOIN Allergens a ON a.allergen_id = ia.allergen_id
                    WHERE ia.item_id = m.item_id) AS allergens
           FROM MenuItems m
           JOIN Stations s     ON s.station_id = m.station_id
           JOIN DiningCourts c ON c.court_id   = s.court_id
           ORDER BY c.name, s.name, m.name""").fetchall()
    return render_template("items.html", items=items)


def read_item_form():
    """Pull and validate form fields. Returns (data dict, allergen id list, error or None)."""
    f = request.form
    try:
        data = {
            "name": f["name"].strip(),
            "station_id": int(f["station_id"]),
            "meal_period": f["meal_period"],
            "calories": int(f["calories"]),
            "protein_g": float(f["protein_g"]),
            "is_vegetarian": 1 if f.get("is_vegetarian") else 0,
            "rating": float(f["rating"]) if f.get("rating") else None,
        }
    except (KeyError, ValueError):
        return None, [], "Please fill in every field with a valid value."
    if not data["name"]:
        return None, [], "Name is required."
    if data["meal_period"] not in MEAL_PERIODS:
        return None, [], "Invalid meal period."
    allergen_ids = [int(a) for a in f.getlist("allergens")]
    return data, allergen_ids, None


def save_allergens(db, item_id, allergen_ids):
    """Replace the rows in the supporting table ItemAllergens for one item."""
    db.execute("DELETE FROM ItemAllergens WHERE item_id = ?", (item_id,))
    db.executemany(
        "INSERT INTO ItemAllergens (item_id, allergen_id) VALUES (?, ?)",
        [(item_id, a) for a in allergen_ids])


@app.route("/items/new", methods=["GET", "POST"])
def create_item():
    if request.method == "POST":
        data, allergen_ids, err = read_item_form()
        if err:
            flash(err, "error")
        else:
            db = get_db()
            try:
                # one transaction: main table row + supporting table rows
                cur = db.execute(
                    """INSERT INTO MenuItems
                         (name, station_id, meal_period, calories, protein_g, is_vegetarian, rating)
                       VALUES (:name, :station_id, :meal_period, :calories, :protein_g,
                               :is_vegetarian, :rating)""", data)
                save_allergens(db, cur.lastrowid, allergen_ids)
                db.commit()
                flash(f"Added '{data['name']}'.", "ok")
                return redirect(url_for("list_items"))
            except sqlite3.Error as e:
                db.rollback()
                flash(f"Database error: {e}", "error")
    return render_template("item_form.html", item=None, item_allergens=[],
                           stations=all_stations(), allergens=all_allergens(),
                           periods=MEAL_PERIODS)


@app.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
def edit_item(item_id):
    db = get_db()
    item = db.execute("SELECT * FROM MenuItems WHERE item_id = ?", (item_id,)).fetchone()
    if item is None:
        flash("Item not found.", "error")
        return redirect(url_for("list_items"))

    if request.method == "POST":
        data, allergen_ids, err = read_item_form()
        if err:
            flash(err, "error")
        else:
            data["item_id"] = item_id
            try:
                db.execute(
                    """UPDATE MenuItems
                          SET name = :name, station_id = :station_id, meal_period = :meal_period,
                              calories = :calories, protein_g = :protein_g,
                              is_vegetarian = :is_vegetarian, rating = :rating
                        WHERE item_id = :item_id""", data)
                save_allergens(db, item_id, allergen_ids)
                db.commit()
                flash(f"Updated '{data['name']}'.", "ok")
                return redirect(url_for("list_items"))
            except sqlite3.Error as e:
                db.rollback()
                flash(f"Database error: {e}", "error")

    item_allergens = [r["allergen_id"] for r in db.execute(
        "SELECT allergen_id FROM ItemAllergens WHERE item_id = ?", (item_id,))]
    return render_template("item_form.html", item=item, item_allergens=item_allergens,
                           stations=all_stations(), allergens=all_allergens(),
                           periods=MEAL_PERIODS)


@app.route("/items/<int:item_id>/delete", methods=["POST"])
def delete_item(item_id):
    db = get_db()
    # ItemAllergens rows are removed automatically by ON DELETE CASCADE
    db.execute("DELETE FROM MenuItems WHERE item_id = ?", (item_id,))
    db.commit()
    flash("Item deleted.", "ok")
    return redirect(url_for("list_items"))


# ---------------------------------------------------------------- Requirement 2: filtered report
@app.route("/report")
def report():
    args = request.args
    court_id = args.get("court_id", type=int)
    station_id = args.get("station_id", type=int)
    period = args.get("meal_period", "")
    min_cal = args.get("min_cal", type=int)
    max_cal = args.get("max_cal", type=int)
    veg_only = bool(args.get("veg_only"))
    exclude = [int(a) for a in args.getlist("exclude")]

    # Build the WHERE clause from whichever filters the user picked.
    # Values always go in as ? parameters (no string formatting -> no SQL injection).
    where, params = [], []
    if court_id:
        where.append("c.court_id = ?"); params.append(court_id)
    if station_id:
        where.append("s.station_id = ?"); params.append(station_id)
    if period in MEAL_PERIODS:
        where.append("m.meal_period = ?"); params.append(period)
    if min_cal is not None:
        where.append("m.calories >= ?"); params.append(min_cal)
    if max_cal is not None:
        where.append("m.calories <= ?"); params.append(max_cal)
    if veg_only:
        where.append("m.is_vegetarian = 1")
    if exclude:
        marks = ",".join("?" * len(exclude))
        where.append(f"""NOT EXISTS (SELECT 1 FROM ItemAllergens ia
                                     WHERE ia.item_id = m.item_id
                                       AND ia.allergen_id IN ({marks}))""")
        params.extend(exclude)
    where_sql = ("WHERE " + " AND ".join(where)) if where else ""

    base_from = """FROM MenuItems m
                   JOIN Stations s     ON s.station_id = m.station_id
                   JOIN DiningCourts c ON c.court_id   = s.court_id"""
    db = get_db()
    rows = db.execute(
        f"""SELECT m.name, m.meal_period, m.calories, m.protein_g, m.is_vegetarian, m.rating,
                   s.name AS station_name, c.name AS court_name
            {base_from} {where_sql}
            ORDER BY c.name, m.calories""", params).fetchall()
    stats = db.execute(
        f"""SELECT COUNT(*)                          AS n,
                   ROUND(AVG(m.calories), 1)         AS avg_cal,
                   ROUND(AVG(m.protein_g), 1)        AS avg_protein,
                   ROUND(AVG(m.rating), 2)           AS avg_rating,
                   ROUND(100.0 * AVG(m.is_vegetarian), 1) AS pct_veg,
                   ROUND(SUM(m.protein_g) * 4 * 100.0 / NULLIF(SUM(m.calories), 0), 1)
                                                     AS pct_cal_from_protein
            {base_from} {where_sql}""", params).fetchone()

    return render_template("report.html", rows=rows, stats=stats,
                           courts=all_courts(), stations=all_stations(),
                           allergens=all_allergens(), periods=MEAL_PERIODS,
                           f={"court_id": court_id, "station_id": station_id,
                              "meal_period": period, "min_cal": min_cal, "max_cal": max_cal,
                              "veg_only": veg_only, "exclude": exclude})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
