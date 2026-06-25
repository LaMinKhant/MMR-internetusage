-- Schemas
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS clean;
CREATE SCHEMA IF NOT EXISTS mart;

-- RAW table
CREATE TABLE IF NOT EXISTS raw.wb_indicators (
    id             SERIAL PRIMARY KEY,
    country_code   TEXT,
    indicator_code TEXT,
    indicator_name TEXT,
    year           TEXT,
    value          TEXT,
    raw_json       JSONB,
    _loaded_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_raw_wb_unique
    ON raw.wb_indicators (country_code, indicator_code, year);

-- CLEAN table
CREATE TABLE IF NOT EXISTS clean.wb_indicators (
    id             SERIAL PRIMARY KEY,
    country_code   CHAR(3)     NOT NULL,
    country_name   TEXT        NOT NULL,
    indicator_code TEXT        NOT NULL,
    indicator_name TEXT        NOT NULL,
    year           SMALLINT    NOT NULL,
    value          NUMERIC(10, 4),
    _loaded_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_clean_wb_unique
    ON clean.wb_indicators (country_code, indicator_code, year);

-- MART table
CREATE TABLE IF NOT EXISTS mart.myanmar_internet_trends (
    year                   SMALLINT PRIMARY KEY,
    internet_users_pct     NUMERIC(6, 2),
    mobile_broadband_pct   NUMERIC(6, 2),
    fixed_broadband_per100 NUMERIC(6, 2),
    internet_yoy_change_pp NUMERIC(6, 2),
    _refreshed_at          TIMESTAMPTZ DEFAULT NOW()
);


----
-- View 1: Trend
CREATE OR REPLACE VIEW mart.v_internet_trend AS
SELECT
    year,
    internet_users_pct,
    internet_users_pct - LAG(internet_users_pct)
        OVER (ORDER BY year) AS yoy_change
FROM mart.myanmar_internet_trends
WHERE internet_users_pct IS NOT NULL
ORDER BY year;

-- View 2: YoY Max (အမြန်ဆုံးတိုးတဲ့နှစ်)
CREATE OR REPLACE VIEW mart.v_fastest_Internet_usage AS
WITH yoy AS (
    SELECT
        year,
        internet_users_pct,
        internet_users_pct - LAG(internet_users_pct)
            OVER (ORDER BY year) AS yoy_change
    FROM mart.myanmar_internet_trends
    WHERE internet_users_pct IS NOT NULL
)
SELECT *
FROM yoy
ORDER BY yoy_change DESC
LIMIT 1;

--Internet users 10% and 30 % ကျော်တဲ့နှစ် ဘယ်နှစ်?
CREATE OR REPLACE VIEW mart.v_MMR_Internet_users_exceeded AS
SELECT
    year,
    internet_users_pct,
    CASE WHEN internet_users_pct >= 10 THEN TRUE ELSE FALSE END AS exceeded_10pct,
    CASE WHEN internet_users_pct >= 30 THEN TRUE ELSE FALSE END AS exceeded_30pct
FROM mart.myanmar_internet_trends
WHERE internet_users_pct IS NOT NULL;


-- View 4: CAGR
CREATE OR REPLACE VIEW mart.v_10_year_avg_growth_rate AS
WITH StartYear AS (
    SELECT internet_users_pct AS start_val
    FROM mart.myanmar_internet_trends
    WHERE year = 2008
),
EndYear AS (
    SELECT internet_users_pct AS end_val
    FROM mart.myanmar_internet_trends
    WHERE year = 2019
)
SELECT
    ROUND(
        (POWER(end_val / start_val, 1.0 / (2019 - 2008)) - 1) * 100
    , 2) AS cagr_pct
FROM StartYear, EndYear;