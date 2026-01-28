import pandas as pd
import psycopg2
from psycopg2 import sql
import os


def load_csv_to_postgres(csv_path, db_config):
    """
    Loads human skin disease knowledge base into PostgreSQL.

    Expected CSV headers:
    human_friendly_treatment, common_symptoms, disease_name
    """

    # Check CSV exists
    if not os.path.exists(csv_path):
        print(f"❌ CSV not found at: {csv_path}")
        return

    print(f"📄 Loading CSV from: {csv_path}")
    df = pd.read_csv(csv_path)

    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(**db_config)
        cur = conn.cursor()

        table_name = sql.Identifier("skin_diseases")

        # Create table (NO id, NO created_at)
        cur.execute(
            sql.SQL("""
                CREATE TABLE IF NOT EXISTS {} (
                    disease_name TEXT PRIMARY KEY,
                    common_symptoms TEXT,
                    human_friendly_treatment TEXT
                )
            """).format(table_name)
        )

        # Insert or update records
        for _, row in df.iterrows():
            cur.execute(
                sql.SQL("""
                    INSERT INTO {} (
                        disease_name,
                        common_symptoms,
                        human_friendly_treatment
                    )
                    VALUES (%s, %s, %s)
                    ON CONFLICT (disease_name) DO UPDATE SET
                        common_symptoms = EXCLUDED.common_symptoms,
                        human_friendly_treatment = EXCLUDED.human_friendly_treatment
                """).format(table_name),
                (
                    row["disease_name"],
                    row["common_symptoms"],
                    row["human_friendly_treatment"]
                )
            )

        conn.commit()
        cur.close()
        conn.close()

        print(f"✅ Successfully loaded {len(df)} records into table 'skin_diseases'.")

    except Exception as e:
        print(f"❌ Database error: {e}")


if __name__ == "__main__":

    # CSV is in the SAME folder as this file
    CSV_PATH = os.path.join(
        os.path.dirname(__file__),
        "human_skin_disease_kb.csv"
    )

    DB_CONFIG = {
        "host": "localhost",
        "database": "human_skin_disease_kb",
        "user": "postgres",
        "password": "Hassan@123"
    }

    load_csv_to_postgres(CSV_PATH, DB_CONFIG)
