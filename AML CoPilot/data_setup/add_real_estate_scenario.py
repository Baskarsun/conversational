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
            print("Connecting to database to insert 'Unusual Real Estate' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule, Branch)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B001', 'Main Branch (NYC)', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R018', 'Suspicious Real Estate Activity', 'High-risk entity (shell) + large pass-through for real estate purchase', 'High', 'Typology')
            )

            # === 2. SCENARIO DATA (The Counterparties) ===
            print("Inserting Counterparties (Offshore Funder & Title Co)...")
            counterparties = [
                ('CP1301', 'Offshore Capital Fund', 'MH123456789', 'Bank of Marshall Islands', 'MHL'),
                ('CP1302', 'Midtown Title & Escrow', '998877665', 'Bank of America', 'USA')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Shell Company) ===
            print("Inserting Customer Serpentis Capital LLC (C31001)...")
            cust_id = 'C31001'
            acct_id = 'A31001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'N/A', 'Serpentis', 'Capital LLC', 'USA', 'Real Estate Holding', 1000.00, 'N/A', 980, 'High', 'Review Required', '2025-11-01')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '1209 North Orange St', 'Wilmington', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Business Checking', '2025-11-01', 5000.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Pass-Through Transactions) ===
            # --- THIS SECTION IS NOW CORRECTED ---
            print("Inserting the funding and purchase transactions...")
            
            # The list is structured to be passed directly to the query
            # (TransactionID, OriginatingAccountID, CounterpartyID, Timestamp, Amount, Currency, TransactionType, Status, BeneficiaryAccountID, Narrative)
            transactions = [
                # 1. The Funding from Marshall Islands
                ('T-18001', None, 'CP1301', '2025-11-10T11:00:00Z', 3000000.00, 'USD', 'WIRE_IN', 'Completed', acct_id, 'Capital Investment'),
                # 2. The Purchase (2 days later)
                ('T-18002', acct_id, 'CP1302', '2025-11-12T16:00:00Z', -2995000.00, 'USD', 'WIRE_OUT', 'Completed', '998877665', 'Escrow Payment - Prop 456 Main St')
            ]
            
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "BeneficiaryAccountID", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            
            # The loop is now simple and clean
            for txn_tuple in transactions:
                cursor.execute(txn_query, txn_tuple)

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-922Y) and Case (CASE-7523)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                ('ALERT-922Y', cust_id, acct_id, 'T-18002', 'R018', '2025-11-12T16:00:05Z', 'New', 99)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7523', 'ALERT-922Y', 'A001', 'New', '2025-11-12')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Unusual Real Estate' scenario.")
            print("Customer 'Serpentis Capital LLC (C31001)' and Alert 'ALERT-922Y' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()
    