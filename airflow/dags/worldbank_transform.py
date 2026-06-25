import psycopg2
from airflow.decorators import dag, task
from datetime import datetime

@dag(
    dag_id="worldbank_transform",
    start_date=datetime(2024, 1, 1),
    schedule="@yearly",
    catchup=False,
    tags=["myanmar", "worldbank"],
)
def worldbank_transform():

    @task()
    def transform():
        conn = psycopg2.connect(
            host="postgres-dw",
            port=5432,
            dbname="myanmar_dw",
            user="dw_user",
            password="dw_pass"
        )
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO clean.wb_indicators
                        (country_code, country_name, indicator_code, indicator_name, year, value)
                    SELECT
                        country_code,
                        'Myanmar'            AS country_name,
                        indicator_code,
                        indicator_name,
                        year::SMALLINT       AS year,
                        CASE
                            WHEN value IS NULL OR value = 'None' THEN NULL
                            ELSE value::NUMERIC(10,4)
                        END                  AS value
                    FROM raw.wb_indicators
                    ON CONFLICT (country_code, indicator_code, year)
                    DO UPDATE SET value = EXCLUDED.value
                """)
        conn.close()

    transform()

worldbank_transform()