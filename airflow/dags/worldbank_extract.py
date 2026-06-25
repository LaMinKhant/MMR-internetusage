import json
import requests
import psycopg2
from airflow.decorators import dag, task
from datetime import datetime

@dag(
    dag_id="worldbank_extract",
    start_date=datetime(2024, 1, 1),
    schedule="@yearly",
    catchup=False,
    tags=["myanmar", "worldbank"],
)
def worldbank_extract():

    @task()
    def extract():
        url = "https://api.worldbank.org/v2/country/MMR/indicator/IT.NET.USER.ZS"
        params = {"format": "json", "per_page": 30}
        response = requests.get(url, params=params)
        data = response.json()
        return data[1]

    @task()
    def load_raw(records):
        conn = psycopg2.connect(
            host="postgres-dw",
            port=5432,
            dbname="myanmar_dw",
            user="dw_user",
            password="dw_pass"
        )
        with conn:
            with conn.cursor() as cur:
                for rec in records:
                    cur.execute("""
                        INSERT INTO raw.wb_indicators
                            (country_code, indicator_code, indicator_name, year, value, raw_json)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (country_code, indicator_code, year)
                        DO UPDATE SET value = EXCLUDED.value
                    """, (
                        rec.get("countryiso3code"),
                        rec.get("indicator", {}).get("id"),
                        rec.get("indicator", {}).get("value"),
                        rec.get("date"),
                        str(rec.get("value")) if rec.get("value") is not None else None,
                        json.dumps(rec)
                    ))
        conn.close()

    # ── Wire up ──────────────────────
    records = extract()
    load_raw(records)

worldbank_extract()