import psycopg2
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

# --- Data to fill in ---
# (AnalystID, BranchID_to_Assign, LastLogin)
analyst_data = [
    ('A001', 'B001', datetime.now() - timedelta(hours=1)), # Jane Doe at NYC Branch, logged in 1 hr ago
    ('A002', 'B002', datetime.now() - timedelta(minutes=30)), # John Smith at London, logged in 30 min ago
    ('A003', 'B001', datetime.now() - timedelta(seconds=5))  # System Bot at NYC, always active
]

def get_connection():
    """Establishes a connection to the PostgreSQL database."""
    return psycopg2.connect(
        host=DB_HOST,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def backfill_analyst_data():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            print("Connecting to database to backfill 'Analyst' table data...")
            
            update_query = """
                UPDATE "Analyst"
                SET 
                    "BranchID" = %s,
                    "LastLogin" = %s,
                    "AnalystStatus" = 'Active'
                WHERE "AnalystID" = %s;
            """
            
            for data in analyst_data:
                # (BranchID, LastLogin, AnalystID)
                cursor.execute(update_query, (data[1], data[2], data[0]))

            conn.commit()
            print(f"\nSuccessfully updated {len(analyst_data)} analysts with Branch and LastLogin data.")
            print("You can now re-run your 'SELECT * FROM \"Analyst\"' query in pgAdmin.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    backfill_analyst_data()