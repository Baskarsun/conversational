import psycopg2
import os
from dotenv import load_dotenv
from datetime import datetime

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

def insert_scenario_data():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            print("Connecting to database to insert 'Structured Withdrawal' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Branches, Analyst, Rule)...")
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B001', 'Main Branch (NYC)', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B003', 'SF Branch', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            # This uses the same rule as structuring deposits
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R001', 'Cash Structuring', 'Multiple cash txns below reporting threshold', 'High', 'Structuring')
            )

            # === 2. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Apex Logistics (C70001)...")
            cust_id = 'C70001'
            acct_id = 'A70001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'N/A', 'Apex', 'Logistics', None, 'USA', 'Logistics Services', 500000.00, 'Business Revenue', 600, 'Medium', 'Clear', '2025-07-01')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '123 Industrial Way', 'Newark', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Business Checking', '2025-07-01', 75000.00, 'USD', 'Active', 'B001')
            )

            # === 3. THE "EVIDENCE" (The Structuring Withdrawals) ===
            print("Inserting the 3 structured cash withdrawals...")
            # Note the negative amounts
            transactions = [
                ('T-60001', acct_id, '2025-11-08T11:00:00Z', -9000.00, 'B001'),
                ('T-60002', acct_id, '2025-11-09T15:30:00Z', -9500.00, 'B003'),
                ('T-60003', acct_id, '2025-11-10T10:00:00Z', -9000.00, 'B001')
            ]
            
            for txn in transactions:
                narrative = f"Cash Withdrawal at Branch {txn[4]}"
                cursor.execute(
                    """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "Narrative") 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;""",
                    (txn[0], txn[1], txn[2], txn[3], 'USD', 'CASH_WITHDRAWAL', 'Completed', narrative)
                )

            # === 4. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-910K) and Case (CASE-7511)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert is tied to the *last* transaction (T-60003) that completed the pattern
                ('ALERT-910K', cust_id, acct_id, 'T-60003', 'R001', '2025-11-10T10:00:05Z', 'New', 85)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7511', 'ALERT-910K', 'A001', 'New', '2025-11-10')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Structured Withdrawal' scenario.")
            print("Customer 'Apex Logistics (C70001)' and Alert 'ALERT-910K' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()