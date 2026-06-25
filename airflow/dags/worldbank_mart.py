import psycopg2
from airflow.decorators import dag, task
from datetime import datetime

@dag(
    dag_id="worldbank_mart",
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["myanmar", "worldbank"],
)
def worldbank_mart():

    @task()
    def build_mart():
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
                    INSERT INTO mart.myanmar_internet_trends
                    SELECT
                        year,
                        MAX(CASE WHEN indicator_code = 'IT.NET.USER.ZS' THEN value END)
                            AS internet_users_pct,
                        MAX(CASE WHEN indicator_code = 'IT.MOB.BNDW.P2' THEN value END)
                            AS mobile_broadband_pct,
                        MAX(CASE WHEN indicator_code = 'IT.NET.BBND.P2' THEN value END)
                            AS fixed_broadband_per100,
                        NULL AS internet_yoy_change_pp,
                        NOW() AS _refreshed_at
                    FROM clean.wb_indicators
                    WHERE country_code = 'MMR'
                    GROUP BY year
                    ON CONFLICT (year)
                    DO UPDATE SET
                        internet_users_pct     = EXCLUDED.internet_users_pct,
                        mobile_broadband_pct   = EXCLUDED.mobile_broadband_pct,
                        fixed_broadband_per100 = EXCLUDED.fixed_broadband_per100,
                        _refreshed_at          = NOW()
                """)
        conn.close()

    build_mart()

worldbank_mart()