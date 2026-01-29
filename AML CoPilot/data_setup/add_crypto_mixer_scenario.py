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
            print("Connecting to database to insert 'Crypto Mixer' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role", "Department") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A003', 'System Bot', 'bot@bank.com', 'System', 'Automation')
            )
            
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R019', 'Funds Traced to Crypto Mixer', 'Txn funds were traced to a known anonymizing service (e.g., mixer/tumbler)', 'High', 'Crypto')
            )

            # === 2. SCENARIO DATA (The Counterparties) ===
            print("Inserting Counterparties (Funder & Lax Exchange)...")
            counterparties = [
                ('CP1401', 'Astra Capital', 'AE450200000088889999001', 'Emirates NBD', 'ARE'),
                ('CP1402', 'LaxEx Crypto Exchange', 'SC1110000000111122223333', 'LaxEx Custodial', 'SYC')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Alexey Petrov (C35001)...")
            cust_id = 'C35001'
            acct_id = 'A35001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'Mr.', 'Alexey', 'Petrov', '1995-04-10', 'RUS', 'Tech Consultant', 180000.00, 'Consulting', 810, 'High', 'Clear', '2025-07-15')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '1 Hacker Way', 'Miami', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Checking', '2025-07-15', 5000.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Transactions) ===
            # --- THIS SECTION IS NOW CORRECTED ---
            print("Inserting baseline, funding, and crypto-funding transactions...")
            
            # (TransactionID, OriginatingAccountID, CounterpartyID, Timestamp, Amount, Currency, TransactionType, Status, BeneficiaryAccountID, Narrative)
            transactions = [
                # 1. Baseline "Noise"
                ('T-19001', None, None, '2025-11-01T10:00:00Z', 5000.00, 'USD', 'ACH_IN', 'Completed', acct_id, 'Payroll'),
                # 2. The Funding
                ('T-19002', None, 'CP1401', '2025-11-10T09:00:00Z', 150000.00, 'USD', 'WIRE_IN', 'Completed', acct_id, 'Investment'),
                # 3. The "High-Volume" Wires to the Exchange
                ('T-19003', acct_id, 'CP1402', '2025-11-11T10:00:00Z', -50000.00, 'USD', 'WIRE_OUT', 'Completed', 'SC1110000000111122223333', 'Crypto Purchase 1'),
                ('T-19004', acct_id, 'CP1402', '2025-11-12T10:00:00Z', -50000.00, 'USD', 'WIRE_OUT', 'Completed', 'SC1110000000111122223333', 'Crypto Purchase 2'),
                ('T-19005', acct_id, 'CP1402', '2025-11-13T10:00:00Z', -50000.00, 'USD', 'WIRE_OUT', 'Completed', 'SC1110000000111122223333', 'Crypto Purchase 3')
            ]
            
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "BeneficiaryAccountID", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            
            # The loop is now simple and correct
            for txn_tuple in transactions:
                cursor.execute(txn_query, txn_tuple)

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-923Z) and Case (CASE-7524)...")
            alert_id = 'ALERT-923Z'
            case_id = 'CASE-7524'
            
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                (alert_id, cust_id, acct_id, 'T-19005', 'R019', '2025-11-13T10:00:05Z', 'New', 95)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                (case_id, alert_id, 'A001', 'New', '2025-11-13')
            )
            
            print("Adding automated 'Crypto Tracing' note to CaseActivity...")
            cursor.execute(
                """INSERT INTO "CaseActivity" ("CaseID", "AnalystID", "ActionTaken", "Notes") 
                   VALUES (%s, %s, %s, %s)""",
                (case_id, 'A003', 'Automated Triage', 'SYSTEM_NOTE: Funds from transactions T-19003, T-19004, T-19005 sent to LaxEx (CP1402) were traced to a high-risk crypto mixing service wallet (0x...deadbeef) on 2025-11-13.')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Crypto Mixer' scenario.")
            print("Customer 'Alexey Petrov (C35001)' and Alert 'ALERT-923Z' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()