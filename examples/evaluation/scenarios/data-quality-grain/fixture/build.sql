CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, region TEXT NOT NULL);
CREATE TABLE orders (order_id INTEGER, customer_id INTEGER, order_date TEXT, total_cents INTEGER);
CREATE TABLE order_lines (line_id INTEGER PRIMARY KEY, order_id INTEGER, product TEXT, quantity INTEGER, line_cents INTEGER);
INSERT INTO customers VALUES (1, 'south'), (2, 'north'), (3, 'north');
INSERT INTO orders VALUES
 (100, 1, '2026-11-25', 3000), (101, 2, '2026-11-26', 1500),
 (102, 3, '2026-11-27', 4000), (102, 3, '2026-11-27', 4000),
 (103, 1, '2026-11-27', 2500);
INSERT INTO order_lines VALUES
 (1, 100, 'A', 1, 1000), (2, 100, 'B', 2, 2000),
 (3, 101, 'A', 1, 1500),
 (4, 102, 'C', 2, 4000),
 (5, 103, 'A', 1, 1000), (6, 103, 'B', -1, 1500),
 (7, 999, 'C', 1, 2000);
