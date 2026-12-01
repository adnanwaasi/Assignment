-- Sample shop database for testing /data-health.
-- It deliberately contains each of the three issue types the skill checks for.
-- Load it with:  psql "$DB_CONNECTION_STRING" -f seed.sql

DROP TABLE IF EXISTS order_items, orders, customers, products CASCADE;

CREATE TABLE customers (
  id          SERIAL PRIMARY KEY,
  name        TEXT,
  email       TEXT,            -- should be unique and required, but nothing enforces it
  created_at  TIMESTAMP DEFAULT now()
);

CREATE TABLE products (
  id          SERIAL PRIMARY KEY,
  sku         TEXT,            -- should be unique, but nothing enforces it
  name        TEXT NOT NULL,
  unit_price  NUMERIC(10,2)
);

CREATE TABLE orders (
  id            SERIAL PRIMARY KEY,
  order_number  TEXT,          -- should be unique, but nothing enforces it
  customer_id   INTEGER REFERENCES customers(id),
  status        TEXT,
  subtotal      NUMERIC(10,2),
  tax           NUMERIC(10,2),
  total         NUMERIC(10,2), -- should equal subtotal + tax
  created_at    TIMESTAMP DEFAULT now()
);

CREATE TABLE order_items (
  id          SERIAL PRIMARY KEY,
  order_id    INTEGER REFERENCES orders(id),
  product_id  INTEGER REFERENCES products(id),
  quantity    INTEGER,
  unit_price  NUMERIC(10,2),
  line_total  NUMERIC(10,2)    -- should equal quantity * unit_price
);

INSERT INTO customers (name, email) VALUES
  ('Asha Rao',     'asha@example.com'),
  ('Ben Carter',   'ben@example.com'),
  ('Chen Li',      NULL),                 -- NULL in a required column
  ('Asha R.',      'asha@example.com'),   -- duplicate email
  ('Dev Patel',    'dev@example.com');

INSERT INTO products (sku, name, unit_price) VALUES
  ('SKU-100', 'Notebook', 120.00),
  ('SKU-200', 'Pen',       25.00),
  ('SKU-100', 'Notebook (old listing)', 120.00),  -- duplicate SKU
  ('SKU-300', 'Bag',      899.00);

INSERT INTO orders (order_number, customer_id, status, subtotal, tax, total) VALUES
  ('ORD-1001', 1,    'paid',    290.00, 52.20, 342.20),
  ('ORD-1002', 2,    'paid',    899.00, 161.82, 1060.82),
  ('ORD-1003', NULL, 'pending',  50.00,  9.00,   59.00),  -- NULL customer_id
  ('ORD-1004', 5,    NULL,      120.00, 21.60,  150.00),  -- NULL status; total != subtotal + tax
  ('ORD-1002', 2,    'paid',    899.00, 161.82, 1060.82); -- duplicate order_number

INSERT INTO order_items (order_id, product_id, quantity, unit_price, line_total) VALUES
  (1, 1, 2, 120.00, 240.00),
  (1, 2, 2,  25.00,  50.00),
  (2, 4, 1, 899.00, 899.00),
  (3, 2, 2,  25.00,  45.00),   -- line_total != quantity * unit_price
  (4, 1, 1, 120.00, 120.00),
  (5, 4, 1, 899.00, 899.00);
