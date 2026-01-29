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
            print("Connecting to database to insert 'Structuring (Smurfing)' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Branches, Analyst, Rule)...")
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B001', 'Main Branch (NYC)', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B002', 'London Branch', 'GBR') ON CONFLICT ("BranchID") DO NOTHING;""")
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B003', 'SF Branch', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R001', 'Cash Structuring', 'Multiple cash deposits below reporting threshold', 'High', 'Structuring')
            )

            # === 2. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Maria Gomez (C60001)...")
            cust_id = 'C60001'
            acct_id = 'A60001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'Ms.', 'Maria', 'Gomez', '1982-09-01', 'USA', 'Owner, "Gomez Nails"', 80000.00, 'Business Revenue', 580, 'Medium', 'Clear', '2025-02-01')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '456 Main St', 'Queens', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Business Checking', '2025-02-01', 42000.00, 'USD', 'Active', 'B001')
            )

            # === 3. THE "EVIDENCE" (The Structuring Transactions) ===
            print("Inserting the 4 structuring cash deposits...")
            transactions = [
                ('T-50001', acct_id, '2025-11-09T14:30:00Z', 9500.00, 'B001'), # B001
                ('T-50002', acct_id, '2025-11-10T10:15:00Z', 9800.00, 'B003'), # B003
                ('T-50003', acct_id, '2025-11-10T15:00:00Z', 9200.00, 'B001'), # B001 again
                ('T-50004', acct_id, '2025-11-11T11:00:00Z', 9500.00, 'B002')  # B002
            ]
            
            for txn in transactions:
                narrative = f"Cash Deposit at Branch {txn[4]}"
                # OriginatingAccountID is null for a cash deposit, Beneficiary is our account
                
                # --- THIS IS THE CORRECTED LINE ---
                cursor.execute(
                    """INSERT INTO "Transaction" ("TransactionID", "BeneficiaryAccountID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "Narrative") 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;""",
                    (txn[0], txn[1], txn[2], txn[3], 'USD', 'CASH_DEPOSIT', 'Completed', narrative)
                )

            # === 4. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-909J) and Case (CASE-7510)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                ('ALERT-909J', cust_id, acct_id, 'T-50004', 'R001', '2025-11-11T11:00:05Z', 'New', 88)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7510', 'ALERT-909J', 'A001', 'New', '2025-11-11')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Structuring (Smurfing)' scenario.")
            print("Customer 'Maria Gomez (C60001)' and Alert 'ALERT-909J' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()