-- Sample data for the five Purdue dining courts
INSERT INTO DiningCourts (name, location, open_time, close_time) VALUES
 ('Earhart',     '1275 First St',        '07:00', '21:00'),
 ('Ford',        '1122 W Stadium Ave',   '07:00', '21:00'),
 ('Hillenbrand', '1301 Third St',        '07:00', '21:00'),
 ('Wiley',       '498 S Martin Jischke', '07:00', '21:00'),
 ('Windsor',     '205 N Russell St',     '10:30', '20:00');

INSERT INTO Stations (court_id, name) VALUES
 (1,'Grill'),(1,'Pizza'),(1,'Deli'),
 (2,'Grill'),(2,'Comfort'),(2,'Salad Bar'),
 (3,'Wok'),(3,'Pasta'),
 (4,'Grill'),(4,'Desserts'),
 (5,'Vegetarian'),(5,'Soup');

INSERT INTO Allergens (name) VALUES
 ('Milk'),('Eggs'),('Wheat'),('Soy'),('Peanuts'),('Tree Nuts'),('Fish'),('Shellfish'),('Sesame');

INSERT INTO MenuItems (name, station_id, meal_period, calories, protein_g, is_vegetarian, rating) VALUES
 ('Cheeseburger',            1, 'Lunch',     650, 32, 0, 4.2),
 ('Pepperoni Pizza Slice',   2, 'Dinner',    310, 13, 0, 3.9),
 ('Turkey Club Sandwich',    3, 'Lunch',     520, 30, 0, 3.7),
 ('Pancakes',                4, 'Breakfast', 420,  9, 1, 4.0),
 ('Mac and Cheese',          5, 'Dinner',    480, 18, 1, 4.5),
 ('Garden Salad',            6, 'Lunch',     150,  4, 1, 3.3),
 ('Chicken Fried Rice',      7, 'Dinner',    560, 24, 0, 4.1),
 ('Vegetable Lo Mein',       7, 'Lunch',     430, 11, 1, 3.8),
 ('Spaghetti Marinara',      8, 'Dinner',    390, 12, 1, 3.6),
 ('Grilled Chicken Breast',  9, 'Lunch',     280, 42, 0, 4.0),
 ('Chocolate Chip Cookie',  10, 'Dinner',    210,  2, 1, 4.7),
 ('Tofu Stir Fry',          11, 'Lunch',     340, 19, 1, 3.9),
 ('Tomato Basil Soup',      12, 'Lunch',     180,  4, 1, 4.1),
 ('Scrambled Eggs',          1, 'Breakfast', 220, 14, 1, 3.5);

INSERT INTO ItemAllergens (item_id, allergen_id) VALUES
 (1,1),(1,3),(1,9),
 (2,1),(2,3),
 (3,2),(3,3),
 (4,1),(4,2),(4,3),
 (5,1),(5,3),
 (7,2),(7,4),
 (8,3),(8,4),
 (9,3),
 (11,1),(11,2),(11,3),
 (12,4),(12,9),
 (13,1),
 (14,1),(14,2);
