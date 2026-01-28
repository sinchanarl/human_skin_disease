import os
from dotenv import load_dotenv
import google.generativeai as genai
import psycopg2
from psycopg2 import sql

# Load environment variables from .env file
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DB_CONFIG_DEFAULT = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "Hassan@123"),
    "dbname": "postgres" # Connect to default postgres to create our specific DB
}
DB_NAME = os.getenv("DB_NAME", "human_skin_disease_kb")

def create_database():
    print("--- 1. Database Creation ---")
    try:
        conn = psycopg2.connect(**DB_CONFIG_DEFAULT)
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute(sql.SQL("SELECT 1 FROM pg_database WHERE datname = %s"), [DB_NAME])
        if not cur.fetchone():
            cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(DB_NAME)))
            print(f"✅ Database '{DB_NAME}' created.")
        else:
            print(f"ℹ️ Database '{DB_NAME}' already exists.")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ DB Error: {e}")

def find_working_model():
    print("\n--- 2. Finding Working Gemini Model ---")
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        print(f"Available models: {models}")
        
        for m_name in models:
            try:
                print(f"Testing {m_name}...")
                model = genai.GenerativeModel(m_name)
                response = model.generate_content("Hi")
                print(f"✅ SUCCESS with {m_name}!")
                return m_name
            except Exception as e:
                print(f"❌ Failed {m_name}: {e}")
    except Exception as e:
        print(f"❌ Configuration/List error: {e}")
    return None

if __name__ == "__main__":
    create_database()
    working_model = find_working_model()
    if working_model:
        print(f"\nFINAL WORKING MODEL: {working_model}")
