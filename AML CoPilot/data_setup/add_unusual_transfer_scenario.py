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
            print("Connecting to database to insert 'Unusually High Transfer' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule, Branch)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A002', 'John Smith', 'john.smith@bank.com', 'Junior Analyst')
            )
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B001', 'Main Branch (NYC)', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            
            # This is the new rule we are creating for this scenario
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R011', 'Unusually Large Transfer', 'Single txn > 200% of stated annual income or avg monthly throughput.', 'High', 'Anomaly')
            )

            # === 2. SCENARIO DATA (The Counterparty) ===
            print("Inserting Counterparty (Global Art Holdings)...")
            counterparties = [
                ('CP701', 'Global Art Holdings', 'CH9300762011623852957', 'Credit Suisse', 'CHE')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer The Corner Bookstore (C33001)...")
            cust_id = 'C33001'
            acct_id = 'A33001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'N/A', 'The Corner', 'Bookstore', 'USA', 'Bookstore Owner', 150000.00, 'Retail Sales', 210, 'Low', 'Clear', '2022-10-30')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '123 Reading Rd', 'New York', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Business Checking', '2022-10-30', 25000.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Baseline & The Anomaly) ===
            print("Inserting Transactions (The baseline and the anomaly)...")
            transactions = [
                # --- The Baseline "Noise" ---
                ('T-11001', None, None, '2025-11-01T17:00:00Z', 1200.00, 'USD', 'ACH_IN', 'Completed', acct_id, 'CC Batch Deposit'),
                ('T-11002', None, None, '2025-11-02T17:00:00Z', 2100.00, 'USD', 'ACH_IN', 'Completed', acct_id, 'CC Batch Deposit'),
                ('T-11003', acct_id, None, '2025-11-03T10:00:00Z', -5000.00, 'USD', 'ACH_OUT', 'Completed', '111222333', 'Payment to Penguin Random House'),
                
                # --- The Anomaly (after a large IN to fund it) ---
                ('T-11004', None, None, '2025-11-12T09:00:00Z', 450000.00, 'USD', 'WIRE_IN', 'Completed', acct_id, 'Personal Contribution'),
                ('T-11005', acct_id, 'CP701', '2025-11-12T11:30:00Z', -450000.00, 'USD', 'WIRE_OUT', 'Completed', 'CH9300762011623852957', 'Art Purchase')
            ]
            
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "BeneficiaryAccountID", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            
            for txn in transactions:
                amount = txn[4]
                if amount > 0: # Inbound
                    originating_acct = txn[1]
                    beneficiary_acct = txn[8]
                else: # Outbound
                    originating_acct = txn[1]
                    beneficiary_acct = txn[8]
                
                cursor.execute(txn_query, (txn[0], originating_acct, txn[2], txn[3], txn[4], txn[5], txn[6], txn[7], beneficiary_acct, txn[9]))

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-914P) and Case (CASE-7515)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert is triggered by the large wire out (T-11005)
                ('ALERT-914P', cust_id, acct_id, 'T-11005', 'R011', '2025-11-12T11:30:05Z', 'New', 80)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7515', 'ALERT-914P', 'A002', 'New', '2025-11-12')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Unusually High Transfer' scenario.")
            print("Customer 'The Corner Bookstore (C33001)' and Alert 'ALERT-914P' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()