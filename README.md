# Boiler Bites – Purdue Dining Halls

Boiler Bites is a Flask web app for browsing and managing menu items across Purdue dining courts. It was built for CS348 using Python, SQLite, and HTML/CSS.

Install Flask and run the app:

```bash
pip install flask
python app.py
```

Open http://127.0.0.1:5000 in your browser.

The database (`dining.db`) is created and populated automatically on the first run using `schema.sql` and `seed.sql`.

## Database Design

The database includes five tables:

- **DiningCourts** – Stores dining court information.
- **Stations** – Stores stations within each dining court.
- **MenuItems** – Stores menu item details, including nutrition, meal period, and ratings.
- **Allergens** – Stores available allergens.
- **ItemAllergens** – Connects menu items to their allergens through a many-to-many relationship.

Primary keys, foreign keys, constraints, and indexes are used to keep the data organized and consistent.

## Features

**Menu Management**
- Add, edit, and delete menu items.
- Assign allergens to each item.
- Update item details such as calories, protein, meal period, and rating.

**Nutrition Report**
- Filter by dining court, station, meal period, and calorie range.
- Show only vegetarian options.
- Exclude items containing selected allergens.
- View summary statistics, including average calories, protein, and ratings.

**Dynamic UI**
- Dining court, station, and allergen options are loaded directly from the database.
- Adding a new allergen to the database automatically makes it available in the form and report.