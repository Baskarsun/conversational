import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

# --- Data to fill in ---
# We will update our 3 existing branches
branch_data = [
    (
        'B001', 'East Coast', '1 Wall Street, New York, NY 10005', 
        '+1-212-555-1000', 'manager.b001@bank.com', 'Sarah Jenkins'
    ),
    (
        'B002', 'EMEA', '1 Canary Wharf, London, E14 5UA, UK', 
        '+44-20-7555-2000', 'manager.b002@bank.com', 'David Chen'
    ),
    (
        'B003', 'West Coast', '1 Market Street, San Francisco, CA 94105', 
        '+1-415-555-3000', 'manager.b003@bank.com', 'Michael Lee'
    )
]

def get_connection():
    """Establishes a connection to the PostgreSQL database."""
    return psycopg2.connect(
        host=DB_HOST,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def backfill_branch_data():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            print("Connecting to database to backfill 'Branch' table data...")
            
            update_query = """
                UPDATE "Branch"
                SET 
                    "Region" = %s,
                    "Address" = %s,
                    "ContactNumber" = %s,
                    "Email" = %s,
                    "ManagerName" = %s,
                    "BranchStatus" = 'Active'
                WHERE "BranchID" = %s;
            """
            
            for data in branch_data:
                # Re-order the tuple to match the query's placeholders
                # (Region, Address, Contact, Email, Manager, BranchID)
                cursor.execute(update_query, (data[1], data[2], data[3], data[4], data[5], data[0]))

            conn.commit()
            print(f"\nSuccessfully updated {len(branch_data)} branches with complete data.")
            print("You can now re-run your 'SELECT * FROM \"Branch\"' query in pgAdmin.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    backfill_branch_data()