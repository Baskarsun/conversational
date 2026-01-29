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
            print("Connecting to database to insert 'PEP Transaction' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule, Branch)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role", "Department") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A003', 'System Bot', 'bot@bank.com', 'System', 'Automation')
            )
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B001', 'Main Branch (NYC)', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R022', 'PEP Transaction Monitoring', 'Non-payroll transaction over $10k for a customer flagged as a PEP', 'High', 'PEP')
            )

            # === 2. SCENARIO DATA (The Counterparties) ===
            print("Inserting Counterparties (Legit Gov & Suspicious Corp)...")
            counterparties = [
                ('CP1701', 'State Department Payroll', '123456789', 'Federal Reserve', 'USA'),
                ('CP1702', 'Global Infrastructure Partners', 'AE450200000011223344556', 'FAB Bank', 'ARE')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTORS" (The PEP and his wife) ===
            print("Inserting Customer Victor Ramirez (PEP) and Sofia Ramirez (Associate)...")
            cust_id_pep = 'C40001'
            cust_id_wife = 'C40002'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id_pep, 'Mr.', 'Victor', 'Ramirez', '1968-05-15', 'VEN', 'Ambassador to UN', 180000.00, 'Government Salary', 990, 'Severe', 'Clear', '2025-08-01')
            )
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id_wife, 'Mrs.', 'Sofia', 'Ramirez', '1975-10-20', 'VEN', 'Homemaker', 0.00, 'Spousal', 990, 'Severe', 'Clear', '2025-08-01')
            )
            
            print("Logging PEP status in ScreeningResult table...")
            cursor.execute(
                """INSERT INTO "ScreeningResult" ("CustomerID", "ScreeningType", "ScreeningDate", "Result", "MatchDetails")
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id_pep, 'PEP', '2025-08-01', 'Positive Match', 'Victor Ramirez, Ambassador, Government of Venezuela')
            )

            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s), (%s, %s, %s, %s, %s);""",
                (cust_id_pep, 'Primary', '300 E 42nd St', 'New York', 'USA',
                 cust_id_wife, 'Primary', '300 E 42nd St', 'New York', 'USA')
            )

            # === 4. THE "ACCOUNTS" ===
            print("Inserting Accounts (Joint & Personal)...")
            acct_id_joint = 'A40001'
            acct_id_wife = 'A40002'
            
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id_joint, cust_id_pep, 'Joint Checking', '2025-08-01', 15000.00, 'USD', 'Active', 'B001')
            )
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id_wife, cust_id_wife, 'Personal Savings', '2025-11-13', 0.00, 'USD', 'Active', 'B001')
            )

            # === 5. THE "EVIDENCE" (The Transactions) ===
            # --- THIS SECTION IS NOW CORRECTED ---
            print("Inserting baseline, suspicious IN, and layering OUT transactions...")
            
            # (TransactionID, OriginatingAccountID, CounterpartyID, Timestamp, Amount, Currency, TransactionType, Status, BeneficiaryAccountID, Narrative)
            transactions = [
                # 1. Baseline "Noise" (Legit Salary)
                ('T-22001', None, 'CP1701', '2025-11-01T10:00:00Z', 15000.00, 'USD', 'WIRE_IN', 'Completed', acct_id_joint, 'Salary'),
                # 2. The Anomaly (Suspicious Wire IN)
                ('T-22002', None, 'CP1702', '2025-11-12T09:00:00Z', 300000.00, 'USD', 'WIRE_IN', 'Completed', acct_id_joint, 'Consulting Payment'),
                # 3. The Layering (Internal Transfer)
                ('T-22003', acct_id_joint, None, '2025-11-13T11:00:00Z', -299000.00, 'USD', 'INTERNAL_TRANSFER', 'Completed', acct_id_wife, 'Transfer to Savings')
            ]
            
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "BeneficiaryAccountID", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            
            # The loop is now simple and correct
            for txn_tuple in transactions:
                cursor.execute(txn_query, txn_tuple)

            # === 6. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-926C) and Case (CASE-7527)...")
            alert_id = 'ALERT-926C'
            case_id = 'CASE-7527'
            
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                (alert_id, cust_id_pep, acct_id_joint, 'T-22002', 'R022', '2025-11-12T09:00:05Z', 'New', 100)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                (case_id, alert_id, 'A001', 'New', '2025-11-12')
            )
            
            print("Adding automated 'PEP' note to CaseActivity...")
            cursor.execute(
                """INSERT INTO "CaseActivity" ("CaseID", "AnalystID", "ActionTaken", "Notes") 
                   VALUES (%s, %s, %s, %s)""",
                (case_id, 'A003', 'Automated Triage', 'SYSTEM_NOTE: CUSTOMER (C40001) IS A FLAGGED PEP. ENHANCED DUE DILIGENCE IS REQUIRED.')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'PEP Transaction' scenario.")
            print("Customer 'Victor Ramirez (C40001)' and Alert 'ALERT-926C' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()