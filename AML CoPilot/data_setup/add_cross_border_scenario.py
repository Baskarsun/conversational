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
            print("Connecting to database to insert 'Frequent Cross-Border' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule, Branch)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B001', 'Main Branch (NYC)', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            
            # This is the new rule we are creating for this scenario
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R013', 'Frequent Cross-Border Tx Inconsistent with KYC', 'Local business with >2 monthly cross-border wires unrelated to profile', 'High', 'Anomaly')
            )

            # === 2. SCENARIO DATA (The Counterparties) ===
            print("Inserting Counterparties (Legit Supplier & Suspicious Foreign)...")
            counterparties = [
                # The suspicious one
                ('CP801', 'E-Global Imports', 'EE382200221020145685', 'Eesti Pank', 'EST'),
                # The legit one
                ('CP802', 'US Flour & Sugar Supply', '111000089', 'Bank of America', 'USA')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Main Street Bakery (C55001)...")
            cust_id = 'C55001'
            acct_id = 'A55001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'N/A', 'Main Street', 'Bakery', 'USA', 'Bakery Owner', 120000.00, 'Retail Sales (in-store)', 250, 'Low', 'Clear', '2024-08-01')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '123 Main St', 'New York', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Business Checking', '2024-08-01', 35000.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Baseline & The Anomaly) ===
            print("Inserting Transactions (The baseline and the anomaly)...")
            transactions = [
                # --- The Baseline "Noise" (Legit supplier payments) ---
                ('T-13001', acct_id, 'CP802', '2025-10-15T11:00:00Z', -5200.00, 'ACH_OUT', 'Payment for flour'),
                ('T-13002', acct_id, 'CP802', '2025-11-01T11:00:00Z', -5300.00, 'ACH_OUT', 'Payment for sugar'),
                
                # --- The Anomalous Pattern (Weekly wires to Estonia) ---
                ('T-13003', acct_id, 'CP801', '2025-10-27T09:30:00Z', -7500.00, 'WIRE_OUT', 'Consulting Fee'), # Week 1
                ('T-13004', acct_id, 'CP801', '2025-11-03T09:32:00Z', -7500.00, 'WIRE_OUT', 'Consulting Fee'), # Week 2
                ('T-13005', acct_id, 'CP801', '2025-11-10T09:31:00Z', -7500.00, 'WIRE_OUT', 'Consulting Fee')  # Week 3 (Triggers alert)
            ]
            
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            
            for txn in transactions:
                cursor.execute(txn_query, (txn[0], txn[1], txn[2], txn[3], txn[4], 'USD', txn[5], 'Completed', txn[6]))

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-916R) and Case (CASE-7517)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert is tied to the *last* transaction (T-13005) that established the "frequent" pattern
                ('ALERT-916R', cust_id, acct_id, 'T-13005', 'R013', '2025-11-10T09:31:05Z', 'New', 85)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7517', 'ALERT-916R', 'A001', 'New', '2025-11-10')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Frequent Cross-Border' scenario.")
            print("Customer 'Main Street Bakery (C55001)' and Alert 'ALERT-916R' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()