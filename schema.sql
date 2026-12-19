CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL,
    year SMALLINT NOT NULL,
    quarter SMALLINT NOT NULL,
    month SMALLINT NOT NULL,
    day_of_month SMALLINT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_person (
    person_key INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    full_name VARCHAR NOT NULL,
    branch VARCHAR NOT NULL,
    city VARCHAR NOT NULL,
    segment VARCHAR NOT NULL,
    valid_from DATE NOT NULL,
    valid_to DATE NOT NULL,
    is_current BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_item (
    item_id VARCHAR PRIMARY KEY,
    item_name VARCHAR NOT NULL,
    category VARCHAR NOT NULL,
    base_price DECIMAL(12, 2) NOT NULL CHECK (base_price >= 0)
);

CREATE TABLE IF NOT EXISTS fact_events (
    event_id INTEGER PRIMARY KEY,
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    person_key INTEGER NOT NULL REFERENCES dim_person(person_key),
    item_id VARCHAR NOT NULL REFERENCES dim_item(item_id),
    branch VARCHAR NOT NULL,
    event_date DATE NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    amount DECIMAL(12, 2) NOT NULL CHECK (amount >= 0)
);