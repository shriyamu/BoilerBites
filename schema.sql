-- Purdue Dining Halls database schema (SQLite)
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS ItemAllergens;
DROP TABLE IF EXISTS MenuItems;
DROP TABLE IF EXISTS Allergens;
DROP TABLE IF EXISTS Stations;
DROP TABLE IF EXISTS DiningCourts;

-- A dining court on campus (Earhart, Ford, Hillenbrand, Wiley, Windsor)
CREATE TABLE DiningCourts (
    court_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL UNIQUE,
    location   TEXT NOT NULL,
    open_time  TEXT NOT NULL,   -- 'HH:MM'
    close_time TEXT NOT NULL
);

-- A serving station inside a dining court (Grill, Pizza, Deli, ...)
CREATE TABLE Stations (
    station_id INTEGER PRIMARY KEY AUTOINCREMENT,
    court_id   INTEGER NOT NULL,
    name       TEXT NOT NULL,
    FOREIGN KEY (court_id) REFERENCES DiningCourts(court_id) ON DELETE CASCADE,
    UNIQUE (court_id, name)
);

-- Lookup list of allergens
CREATE TABLE Allergens (
    allergen_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE
);

-- MAIN TABLE (Requirement 1): a dish served at a station
CREATE TABLE MenuItems (
    item_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    station_id    INTEGER NOT NULL,
    meal_period   TEXT NOT NULL CHECK (meal_period IN ('Breakfast','Lunch','Dinner')),
    calories      INTEGER NOT NULL CHECK (calories >= 0),
    protein_g     REAL    NOT NULL CHECK (protein_g >= 0),
    is_vegetarian INTEGER NOT NULL DEFAULT 0 CHECK (is_vegetarian IN (0,1)),
    rating        REAL CHECK (rating BETWEEN 1 AND 5),
    FOREIGN KEY (station_id) REFERENCES Stations(station_id) ON DELETE CASCADE
);

-- SUPPORTING TABLE (many-to-many): which allergens each item contains
CREATE TABLE ItemAllergens (
    item_id     INTEGER NOT NULL,
    allergen_id INTEGER NOT NULL,
    PRIMARY KEY (item_id, allergen_id),
    FOREIGN KEY (item_id)     REFERENCES MenuItems(item_id)   ON DELETE CASCADE,
    FOREIGN KEY (allergen_id) REFERENCES Allergens(allergen_id) ON DELETE CASCADE
);

-- Indexes that support the report filters (useful for Stage 3)
CREATE INDEX idx_items_station  ON MenuItems(station_id);
CREATE INDEX idx_items_calories ON MenuItems(calories);
CREATE INDEX idx_items_period   ON MenuItems(meal_period);
CREATE INDEX idx_stations_court ON Stations(court_id);
