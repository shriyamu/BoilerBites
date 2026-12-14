# Boiler Bites — Purdue Dining Halls (CS348 Project)

A database-backed web app for browsing and managing menu items across Purdue's dining courts.

**Stack:** Python 3 · Flask · SQLite (Jinja2 templates, plain CSS)

## Setup & run

```bash
pip install flask
python app.py
```

Open http://127.0.0.1:5000. On first run `dining.db` is created from `schema.sql` and filled with `seed.sql`.
To reset the data, delete `dining.db` and run again.

| Page | URL |
|---|---|
| Stage 1 hello world | `/hello` |
| Requirement 1 (add / edit / delete) | `/items`, `/items/new`, `/items/<id>/edit` |
| Requirement 2 (report) | `/report` |

---

## Database design (Stage 2 deliverable 1)

```
DiningCourts(court_id PK, name UNIQUE, location, open_time, close_time)
Stations(station_id PK, court_id FK→DiningCourts, name)            UNIQUE(court_id, name)
Allergens(allergen_id PK, name UNIQUE)
MenuItems(item_id PK, name, station_id FK→Stations, meal_period,
          calories, protein_g, is_vegetarian, rating)              ← main table
ItemAllergens(item_id FK→MenuItems, allergen_id FK→Allergens)     PK(item_id, allergen_id)
```

- **DiningCourts → Stations** is one-to-many (Ford has a Grill, Comfort, Salad Bar…).
- **Stations → MenuItems** is one-to-many.
- **MenuItems ↔ Allergens** is many-to-many through **ItemAllergens** (the supporting table, like
  `MeetingOrganizers` in the sample app).
- Foreign keys use `ON DELETE CASCADE`, so deleting a menu item also deletes its `ItemAllergens` rows.
- `CHECK` constraints keep data valid: `meal_period IN ('Breakfast','Lunch','Dinner')`, calories ≥ 0,
  rating between 1 and 5, `is_vegetarian` is 0 or 1.
- Indexes on `MenuItems(station_id)`, `MenuItems(calories)`, `MenuItems(meal_period)` and
  `Stations(court_id)` support the report's filters (ready for the Stage 3 indexing discussion).

---

## Requirement 1 — Add / Edit / Delete menu items

Main table: **MenuItems**. Supporting table: **ItemAllergens**.

- **Add** (`create_item` in `app.py`): `INSERT INTO MenuItems …`, then inserts one `ItemAllergens` row
  for each checked allergen. Both happen in one transaction, with `commit()` on success and `rollback()` on error.
- **Edit** (`edit_item`): `UPDATE MenuItems … WHERE item_id = ?`, then `save_allergens()` deletes the
  item's old allergen rows and inserts the new ones.
- **Delete** (`delete_item`): `DELETE FROM MenuItems WHERE item_id = ?`. The cascade removes its allergen rows.
- All SQL uses `?` / `:name` parameters. User input is never pasted into SQL strings, so there's no SQL injection.

## Requirement 2 — Nutrition report

Filters: dining court, station, meal period, calorie range, vegetarian only, and **exclude allergens**.

`report()` adds a `WHERE` condition only for the filters the user filled in. Allergen exclusion uses:
```sql
NOT EXISTS (SELECT 1 FROM ItemAllergens ia
            WHERE ia.item_id = m.item_id AND ia.allergen_id IN (?, ?, ...))
```
Statistics from a second aggregate query with the same `WHERE`: item count, average calories,
average protein, average rating, % vegetarian, and % of calories from protein.

## Dynamic UI (point c)

No dropdown or checkbox list is hard-coded. They come from these queries in `app.py`:

| UI element | Query |
|---|---|
| Dining Court dropdown | `all_courts()` → `SELECT court_id, name FROM DiningCourts ORDER BY name` |
| Station dropdown | `all_stations()` → `Stations JOIN DiningCourts` |
| Allergen checkboxes | `all_allergens()` → `SELECT allergen_id, name FROM Allergens ORDER BY name` |

(Meal period is the one fixed list, because it's enforced by a `CHECK` constraint rather than a table.)
To prove it in the demo, run
`sqlite3 dining.db "INSERT INTO Allergens(name) VALUES ('Gluten');"` and refresh. The new checkbox appears.

---

## Demo scripts

### Stage 1 (1–2 min)
1. Terminal: `python --version`, `pip show flask` to show the install.
2. Open `app.py` and point at the `/hello` route plus `templates/hello.html`.
3. Run `python app.py`, open `http://127.0.0.1:5000/hello`.

### Stage 2 (5–15 min)
1. **Design (~2 min):** walk through `schema.sql`: tables, PKs, FKs, the many-to-many table.
2. **Requirement 2 "before" (~2 min):** `/report`, pick Earhart and Lunch, then run. Note the stats.
3. **Requirement 1 (~4 min):**
   - Add "Boiler Burrito" at Earhart – Grill, Lunch, 700 cal, allergens Milk + Wheat.
   - Edit it: change calories to 600, add Soy.
   - Show the code for `create_item` / `edit_item` / `save_allergens` / `delete_item`.
4. **Requirement 2 "after" (~2 min):** re-run the same report. The burrito appears and the averages change.
   Then check "exclude Wheat" and it disappears. Delete the burrito and run the report again.
   Show the code for `report()`.
5. **Dynamic UI (~1 min):** show `all_courts()` / `all_stations()` / `all_allergens()` and the Jinja `{% for %}`
   loops in `report.html`. Insert a new allergen with sqlite3 and refresh to show it appear.
