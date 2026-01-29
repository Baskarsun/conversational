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
            print("Connecting to database to insert 'Inconsistent Transaction' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A002', 'John Smith', 'john.smith@bank.com', 'Junior Analyst')
            )
            # This is the new rule we are creating for this scenario
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R007', 'Activity Inconsistent with KYC', 'Txn deviates >500% from avg or is inconsistent with Source of Fund.', 'High', 'Anomaly')
            )

            # === 2. SCENARIO DATA (The Counterparty) ===
            print("Inserting Counterparty (The Employer)...")
            counterparties = [
                ('CP301', 'DesignCo LLC Payroll', '123456789', 'Bank of America', 'USA')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Cynthia Miller (C50001)...")
            cust_id = 'C50001'
            acct_id = 'A50001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'Ms.', 'Cynthia', 'Miller', '1990-06-15', 'USA', 'Graphic Designer', 90000.00, 'Salary', 110, 'Low', 'Clear', '2025-04-10')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '246 Design St', 'Brooklyn', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Checking', '2025-04-10', 82000.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Baseline & The Anomaly) ===
            print("Inserting Transactions (The baseline and the anomaly)...")
            transactions = [
                # --- The Baseline "Noise" ---
                # September
                ('T-40001', None, 'CP301', '2025-09-01T09:00:00Z', 7500.00, 'USD', 'ACH_IN', 'Completed', acct_id, 'Salary'),
                ('T-40002', acct_id, None, '2025-09-02T10:00:00Z', -2000.00, 'USD', 'ACH_OUT', 'Completed', '987654321', 'Rent Payment'),
                # October
                ('T-40003', None, 'CP301', '2025-10-01T09:00:00Z', 7500.00, 'USD', 'ACH_IN', 'Completed', acct_id, 'Salary'),
                ('T-40004', acct_id, None, '2025-10-02T10:00:00Z', -2000.00, 'USD', 'ACH_OUT', 'Completed', '987654321', 'Rent Payment'),
                
                # --- The Anomaly ---
                ('T-40005', acct_id, None, '2025-11-11T16:45:00Z', 75000.00, 'USD', 'CASH_DEPOSIT', 'Completed', None, 'Cash Deposit @ B001')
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
            print("Inserting Alert (ALERT-908I) and Case (CASE-7509)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert is triggered by the cash deposit (T-40005)
                ('ALERT-908I', cust_id, acct_id, 'T-40005', 'R007', '2025-11-11T16:45:10Z', 'New', 80)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7509', 'ALERT-908I', 'A002', 'New', '2025-11-12')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Inconsistent Transaction' scenario.")
            print("Customer 'Cynthia Miller (C50001)' and Alert 'ALERT-908I' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()