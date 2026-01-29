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
            print("Connecting to database to insert 'Large Inconsistent Cash Transaction' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule, Branch)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B003', 'SF Branch', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            
            # This is the new rule we are creating for this scenario
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R010', 'Large Cash Tx Inconsistent with KYC', 'Large cash txn not aligned with customer profile/industry', 'High', 'Anomaly')
            )

            # === 2. SCENARIO DATA (The Counterparty) ===
            print("Inserting Counterparty (The Client)...")
            counterparties = [
                ('CP601', 'TechCorp Services', '98765-001', 'Bank of America', 'USA')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Innovate Solutions LLC (C22001)...")
            cust_id = 'C22001'
            acct_id = 'A22001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'N/A', 'Innovate', 'Solutions LLC', 'USA', 'Software Development', 3000000.00, 'Consulting Fees (Wires)', 480, 'Medium', 'Clear', '2025-01-20')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '123 Tech Park', 'San Francisco', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Business Checking', '2025-01-20', 185000.00, 'USD', 'Active', 'B003')
            )

            # === 4. THE "EVIDENCE" (The Baseline & The Anomaly) ===
            print("Inserting Transactions (The baseline and the anomaly)...")
            transactions = [
                # --- The Baseline "Noise" ---
                # (Legit Wire IN from client)
                ('T-90001', None, 'CP601', '2025-11-05T10:00:00Z', 120000.00, 'USD', 'WIRE_IN', 'Completed', acct_id, 'Payment INV-987'),
                # (Legit Wire OUT for expenses)
                ('T-90002', acct_id, None, '2025-11-06T11:00:00Z', -15000.00, 'USD', 'WIRE_OUT', 'Completed', '987654-AWS', 'Cloud Services'),
                
                # --- The Anomaly ---
                ('T-90003', None, None, '2025-11-12T14:00:00Z', 80000.00, 'USD', 'CASH_DEPOSIT', 'Completed', acct_id, 'Cash Deposit @ B003')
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
            print("Inserting Alert (ALERT-913N) and Case (CASE-7514)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert is triggered by the cash deposit (T-90003)
                ('ALERT-913N', cust_id, acct_id, 'T-90003', 'R010', '2025-11-12T14:00:05Z', 'New', 82)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7514', 'ALERT-913N', 'A001', 'New', '2025-11-12')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Large Inconsistent Cash Transaction' scenario.")
            print("Customer 'Innovate Solutions LLC (C22001)' and Alert 'ALERT-913N' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()