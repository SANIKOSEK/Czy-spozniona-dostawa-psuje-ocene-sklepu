-- =====================================================================
-- Schemat bazy olist.db
-- Każda tabela ma klucz główny (PRIMARY KEY), a powiązania między
-- tabelami są zapisane jako klucze obce (FOREIGN KEY). Dzięki temu baza
-- sama pilnuje, żeby np. pozycja zamówienia nie wskazywała na produkt,
-- którego nie ma w tabeli produktów.
-- Daty trzymamy jako tekst w formacie 'RRRR-MM-DD GG:MM:SS' – to standard
-- w SQLite i działają na nim funkcje date(), julianday(), strftime().
-- =====================================================================

PRAGMA foreign_keys = ON;

-- Słowniki -------------------------------------------------------------

CREATE TABLE states (
    state_code   TEXT PRIMARY KEY,          -- skrót stanu, np. 'SP'
    state_name   TEXT NOT NULL,             -- pełna nazwa, np. 'São Paulo'
    region       TEXT NOT NULL,             -- region Brazylii (oryginalna nazwa)
    region_pl    TEXT NOT NULL,             -- region po polsku
    lat          REAL,                      -- środek stanu (z tabeli geolocation)
    lng          REAL
);

CREATE TABLE categories (
    product_category_name  TEXT PRIMARY KEY, -- nazwa portugalska (klucz z pliku Olist)
    category_en            TEXT NOT NULL,
    category_pl            TEXT NOT NULL
);

-- Wymiary --------------------------------------------------------------

CREATE TABLE customers (
    customer_id               TEXT PRIMARY KEY,  -- id klienta W DANYM zamówieniu
    customer_unique_id        TEXT NOT NULL,     -- id osoby (ta sama osoba = ten sam id)
    customer_zip_code_prefix  TEXT NOT NULL,     -- 5 cyfr, z zerem wiodącym
    customer_city             TEXT,
    customer_state            TEXT NOT NULL REFERENCES states(state_code)
);

CREATE TABLE sellers (
    seller_id               TEXT PRIMARY KEY,
    seller_zip_code_prefix  TEXT NOT NULL,
    seller_city             TEXT,
    seller_state            TEXT NOT NULL REFERENCES states(state_code)
);

CREATE TABLE products (
    product_id                  TEXT PRIMARY KEY,
    product_category_name       TEXT NOT NULL REFERENCES categories(product_category_name),
    product_name_length         INTEGER,
    product_description_length  INTEGER,
    product_photos_qty          INTEGER,
    product_weight_g            REAL,
    product_length_cm           REAL,
    product_height_cm           REAL,
    product_width_cm            REAL
);

CREATE TABLE geolocation (
    zip_code_prefix  TEXT PRIMARY KEY,   -- po czyszczeniu: jeden wiersz na kod
    lat              REAL NOT NULL,
    lng              REAL NOT NULL,
    city             TEXT,
    state            TEXT,
    n_points         INTEGER NOT NULL    -- z ilu punktów policzono środek
);

-- Fakty ----------------------------------------------------------------

CREATE TABLE orders (
    order_id                       TEXT PRIMARY KEY,
    customer_id                    TEXT NOT NULL UNIQUE REFERENCES customers(customer_id),
    order_status                   TEXT NOT NULL,
    order_purchase_timestamp       TEXT NOT NULL,  -- zakup
    order_approved_at              TEXT,           -- zatwierdzenie płatności
    order_delivered_carrier_date   TEXT,           -- przekazanie paczki przewoźnikowi
    order_delivered_customer_date  TEXT,           -- doręczenie klientowi
    order_estimated_delivery_date  TEXT NOT NULL   -- termin obiecany klientowi
);

CREATE TABLE order_items (
    order_id             TEXT    NOT NULL REFERENCES orders(order_id),
    order_item_id        INTEGER NOT NULL,          -- numer pozycji w zamówieniu
    product_id           TEXT    NOT NULL REFERENCES products(product_id),
    seller_id            TEXT    NOT NULL REFERENCES sellers(seller_id),
    shipping_limit_date  TEXT    NOT NULL,          -- termin, do kiedy sprzedawca ma nadać paczkę
    price                REAL    NOT NULL CHECK (price > 0),
    freight_value        REAL    NOT NULL CHECK (freight_value >= 0),
    PRIMARY KEY (order_id, order_item_id)
);

CREATE TABLE order_payments (
    order_id              TEXT    NOT NULL REFERENCES orders(order_id),
    payment_sequential    INTEGER NOT NULL,
    payment_type          TEXT    NOT NULL,
    payment_installments  INTEGER NOT NULL CHECK (payment_installments >= 1),
    payment_value         REAL    NOT NULL CHECK (payment_value >= 0),
    PRIMARY KEY (order_id, payment_sequential)
);

CREATE TABLE order_reviews (
    order_id                 TEXT PRIMARY KEY REFERENCES orders(order_id), -- po czyszczeniu: 1 opinia na zamówienie
    review_id                TEXT NOT NULL,
    review_score             INTEGER NOT NULL CHECK (review_score BETWEEN 1 AND 5),
    review_comment_title     TEXT,
    review_comment_message   TEXT,
    review_creation_date     TEXT NOT NULL,  -- dzień wysłania ankiety do klienta
    review_answer_timestamp  TEXT NOT NULL   -- moment, w którym klient odpowiedział
);

-- Indeksy na kolumnach, po których często łączymy tabele (JOIN) ---------

CREATE INDEX idx_orders_customer   ON orders(customer_id);
CREATE INDEX idx_items_product     ON order_items(product_id);
CREATE INDEX idx_items_seller      ON order_items(seller_id);
CREATE INDEX idx_customers_state   ON customers(customer_state);
CREATE INDEX idx_customers_unique  ON customers(customer_unique_id);
