import psycopg2
import os
from dotenv import load_dotenv
from datetime import date

# Load environment variables
load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

def get_connection():
    """Establishes a connection to the PostgreSQL database."""
    return psycopg2.connect(
        host=DB_HOST,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def backfill_screening_data():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            print("Connecting to database to backfill 'ScreeningResult' table...")
            
            # === 1. INSERT OUR CRITICAL "POSITIVE MATCH" SCENARIOS ===
            
            # --- A. The PEP Customer (Victor Ramirez) ---
            # This was in 'add_pep_scenario.py', but we run it again
            # with ON CONFLICT to be 100% sure it exists.
            print("Inserting/Verifying PEP record for C40001...")
            cursor.execute(
                """INSERT INTO "ScreeningResult" 
                   ("CustomerID", "ScreeningType", "ScreeningDate", "Result", "MatchDetails") 
                   VALUES (%s, %s, %s, %s, %s)
                   ON CONFLICT DO NOTHING;""",
                ('C40001', 'PEP', '2025-08-01', 'Positive Match', 'Victor Ramirez, Ambassador, Government of Venezuela')
            )
            
            # --- B. The NEW "Sanctioned Customer" (Elena Petrova) ---
            # We will create this customer from scratch to add this scenario
            print("Creating and inserting 'Sanctioned Customer' Elena Petrova (C44444)...")
            cust_id_sanctioned = 'C44444'
            
            # 1. Create the Customer
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id_sanctioned, 'Ms.', 'Elena', 'Petrova', '1992-02-10', 'RUS', 'Import/Export', 250000.00, 'Business Revenue', 1000, 'Severe', 'Sanctioned', '2025-05-01')
            )
            # 2. Create her Account
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                ('A44444', cust_id_sanctioned, 'Checking', '2025-05-01', 12000.00, 'Active', 'B001')
            )
            # 3. Create the "Positive Match" Screening Result
            cursor.execute(
                """INSERT INTO "ScreeningResult" 
                   ("CustomerID", "ScreeningType", "ScreeningDate", "Result", "MatchDetails") 
                   VALUES (%s, %s, %s, %s, %s)
                   ON CONFLICT DO NOTHING;""",
                (cust_id_sanctioned, 'Sanction', '2025-05-01', 'Positive Match', 'Matched OFAC List: ELENA PETROVA, DOB 1992-02-10, for sanctions evasion.')
            )

            # === 2. BACKFILL "CLEAR" RECORDS FOR EVERYONE ELSE ===
            
            print("Backfilling 'Clear' screening records for all other customers...")
            
            # Get all customers who DO NOT have a screening result yet
            cursor.execute("""
                SELECT "CustomerID", "LastKYCDate" FROM "Customer"
                WHERE "CustomerID" NOT IN (
                    SELECT DISTINCT "CustomerID" FROM "ScreeningResult"
                );
            """)
            
            customers_to_clear = cursor.fetchall()
            
            if not customers_to_clear:
                print("No customers needed clearing.")
            else:
                print(f"Found {len(customers_to_clear)} customers to backfill...")

            insert_query = """
                INSERT INTO "ScreeningResult" 
                ("CustomerID", "ScreeningType", "ScreeningDate", "Result", "MatchDetails") 
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING;
            """
            
            for cust_id, last_kyc_date in customers_to_clear:
                # Use their last KYC date, or today if it's missing
                screening_date = last_kyc_date if last_kyc_date else date.today()
                
                # Add a "Clear" for Sanctions
                cursor.execute(insert_query, (cust_id, 'Sanction', screening_date, 'Clear', None))
                # Add a "Clear" for PEP
                cursor.execute(insert_query, (cust_id, 'PEP', screening_date, 'Clear', None))

            conn.commit()
            print(f"\nSuccessfully backfilled screening records.")
            print("All customers now have screening results, including the new 'Sanctioned' customer.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    backfill_screening_data()