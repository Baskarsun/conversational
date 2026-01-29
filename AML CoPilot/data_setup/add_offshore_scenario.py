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
            print("Connecting to database to insert 'Large Offshore Transfer' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Branch, Analyst, Rule)...")
            cursor.execute(
                """INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES (%s, %s, %s) ON CONFLICT ("BranchID") DO NOTHING;""",
                ('B002', 'London Branch', 'GBR')
            )
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A002', 'John Smith', 'john.smith@bank.com', 'Junior Analyst')
            )
            # This is the new rule we are creating for this scenario
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R005', 'Large Transfer to OFC', 'Single transfer > $1M to an Offshore Financial Center (e.g., KY, VG, PA)', 'High', 'Geography Risk')
            )

            # === 2. SCENARIO DATA (The "Villains" / Counterparties) ===
            print("Inserting Counterparties (Luxembourg & Cayman Islands)...")
            counterparties = [
                ('CP103', 'Chen Wealth Holdings Ltd.', 'LU280010000012345678', 'EuroBank S.A.', 'LUX'),
                ('CP104', 'Cayman Global Trust', 'KY1110000000111122223333', 'Cayman National Bank', 'CYM')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Richard Chen (C80001)...")
            cust_id = 'C80001'
            acct_id = 'A30001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'Mr.', 'Richard', 'Chen', '1965-03-10', 'SGP', 'Private Investor', 500000.00, 'Investments', 710, 'High', 'Clear', '2025-01-10')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '10 Marina Bay Sands', 'Singapore', 'SGP')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerContact" ("CustomerID", "ContactType", "ContactValue") 
                   VALUES (%s, %s, %s);""",
                (cust_id, 'Email', 'r.chen@chen-holdings.sg')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Private Wealth Checking', '2025-01-10', 3500000.00, 'USD', 'Active', 'B002')
            )

            # === 4. THE "EVIDENCE" (The Transactions) ===
            print("Inserting Transactions (1 to LUX, 1 to CAY)...")
            transactions = [
                ('T-20001', acct_id, 'CP103', '2025-10-20T10:00:00Z', 500000.00, 'USD', 'WIRE_OUT', 'Completed', 'LU280010000012345678', 'Investment Capital'),
                ('T-20002', acct_id, 'CP104', '2025-11-10T16:30:00Z', 2000000.00, 'USD', 'WIRE_OUT', 'Completed', 'KY1110000000111122223333', 'Trust contribution')
            ]
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "BeneficiaryAccountID", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            for txn in transactions:
                cursor.execute(txn_query, txn)

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-906G) and Case (CASE-7507)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                ('ALERT-906G', cust_id, acct_id, 'T-20002', 'R005', '2025-11-10T16:30:15Z', 'New', 85)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7507', 'ALERT-906G', 'A002', 'New', '2025-11-11')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Large Offshore Transfer' scenario.")
            print("Customer 'Richard Chen (C80001)' and Alert 'ALERT-906G' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()
    