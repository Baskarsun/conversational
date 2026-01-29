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
            print("Connecting to database to insert 'Multiple Accounts (Layering)' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            # This is the new rule we are creating for this scenario
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R012', 'High-Frequency Internal Transfers', 'Customer conducting >3 internal-only transfers in 48h', 'Medium', 'Layering')
            )

            # === 2. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Scott Miller (C44001)...")
            cust_id = 'C44001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'Mr.', 'Scott', 'Miller', '1980-12-01', 'USA', 'Self-Employed', 250000.00, 'Personal Investments', 600, 'Medium', 'Clear', '2025-02-15')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '777 Plaza', 'Las Vegas', 'USA')
            )

            # === 3. THE "SETUP" (The 5 Accounts) ===
            print(f"Inserting 5 accounts for Customer {cust_id}...")
            accounts = [
                ('A40001', cust_id, 'Personal Checking', 5000.00, 'B001'),
                ('A40002', cust_id, 'Personal Savings', 10000.00, 'B001'),
                ('A40003', cust_id, 'Business Checking', 2000.00, 'B001'), # Suspicious mix
                ('A40004', cust_id, 'Personal Checking 2', 5000.00, 'B001'),
                ('A40005', cust_id, 'Savings 2', 3000.00, 'B001')
            ]
            
            acc_query = """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;"""
            for acc in accounts:
                cursor.execute(acc_query, (acc[0], acc[1], acc[2], '2025-02-15', acc[3], 'USD', 'Active', acc[4]))


            # === 4. THE "EVIDENCE" (The Internal Transfers) ===
            print("Inserting internal transfer (layering) transactions...")
            transactions = [
                # ID, From_Acct, To_Acct, Timestamp, Amount
                ('T-12001', 'A40001', 'A40003', '2025-11-12T09:00:00Z', 5000.00),
                ('T-12002', 'A40003', 'A40002', '2025-11-12T09:15:00Z', 4900.00),
                ('T-12003', 'A40001', 'A40005', '2025-11-12T14:00:00Z', 2000.00),
                ('T-12004', 'A40002', 'A40004', '2025-11-13T10:00:00Z', 3000.00)
            ]
            
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "BeneficiaryAccountID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            
            for txn in transactions:
                # We use the same CustomerID for both, so CounterpartyID is null
                cursor.execute(txn_query, (txn[0], txn[1], txn[2], txn[3], txn[4], 'USD', 'INTERNAL_TRANSFER', 'Completed', 'Internal Fund Movement'))

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-915Q) and Case (CASE-7516)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert is tied to the *last* transaction (T-12004) that completed the pattern
                ('ALERT-915Q', cust_id, 'A40002', 'T-12004', 'R012', '2025-11-13T10:00:05Z', 'New', 70)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7516', 'ALERT-915Q', 'A001', 'New', '2025-11-13')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Multiple Accounts (Layering)' scenario.")
            print("Customer 'Scott Miller (C44001)' and Alert 'ALERT-915Q' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()