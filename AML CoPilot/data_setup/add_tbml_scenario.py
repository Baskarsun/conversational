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
            print("Connecting to database to insert 'Over-Invoicing (TBML)' scenario...")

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
                ('R014', 'Potential TBML Activity', 'Txn inconsistent with market value or goods type (Over/Under Invoicing)', 'High', 'TBML')
            )

            # === 2. SCENARIO DATA (The Counterparties) ===
            print("Inserting Counterparties (Legit & Suspicious)...")
            counterparties = [
                ('CP901', 'Antwerp Diamonds BV', 'BE68539007547034', 'KBC Bank', 'BEL'),
                ('CP902', 'Generic Tech Supplies Ltd', 'CY17002001280000001200527600', 'Bank of Cyprus', 'CYP')
            ]
            
            # --- THIS IS THE FIRST CORRECTED LINE ---
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Diamond Imports Inc (C19001)...")
            cust_id = 'C19001'
            acct_id = 'A19001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'N/A', 'Diamond Imports', 'Inc.', 'USA', 'Diamond Importer', 5000000.00, 'Trade Finance', 880, 'High', 'Clear', '2025-06-01')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '47 W 47th St', 'New York', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Business Checking', '2025-06-01', 1200000.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Baseline & The Anomaly) ===
            print("Inserting Transactions (The baseline and the anomaly)...")
            transactions = [
                ('T-14001', acct_id, 'CP901', '2025-11-05T14:00:00Z', -200000.00, 'WIRE_OUT', 'BE68539007547034', 'Inv #D-123 - Raw Diamonds'),
                ('T-14002', acct_id, 'CP902', '2025-11-12T10:15:00Z', -500000.00, 'WIRE_OUT', 'CY17002001280000001200527600', 'Inv #GT-987 - 100x Microchips')
            ]
            
            # --- THIS IS THE SECOND CORRECTED LINE ---
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "BeneficiaryAccountID", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            
            for txn in transactions:
                cursor.execute(txn_query, (txn[0], txn[1], txn[2], txn[3], txn[4], 'USD', txn[5], 'Completed', txn[6], txn[7]))

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-917S) and Case (CASE-7518)...")
            
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore")
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                ('ALERT-917S', cust_id, acct_id, 'T-14002', 'R014', '2025-11-12T10:15:10Z', 'New', 95)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7518', 'ALERT-917S', 'A001', 'New', '2025-11-12')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Over-Invoicing (TBML)' scenario.")
            print("Customer 'Diamond Imports Inc (C19001)' and Alert 'ALERT-917S' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()