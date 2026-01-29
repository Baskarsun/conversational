import psycopg2
import os
import random
from faker import Faker
from dotenv import load_dotenv
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

fake = Faker()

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
            print("Connecting to database to insert 'Transaction Volume Spike' scenario...")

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
                ('R009', 'Transaction Volume Spike', 'Txn count > 300% of 30-day avg', 'Medium', 'Velocity')
            )

            # === 2. SCENARIO DATA (The Counterparty) ===
            print("Inserting Counterparty (Food Supplier)...")
            counterparties = [
                ('CP501', 'Main Street Food Supply', '987654321', 'Chase Bank', 'USA')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Bella's Bistro (C88001)...")
            cust_id = 'C88001'
            acct_id = 'A80001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'N/A', "Bella's", "Bistro", 'USA', 'Restaurant', 300000.00, 'Business Revenue', 450, 'Medium', 'Clear', '2025-03-15')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '789 Pasta Ln', 'New York', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Business Checking', '2025-03-15', 24500.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Baseline & The Spike) ===
            print("Inserting baseline 'noise' transactions...")
            baseline_txns = [
                ('T-80001', acct_id, 'CP501', '2025-09-05T09:00:00Z', -3500.00, 'Food Supplier Payment'),
                ('T-80002', acct_id, 'CP501', '2025-10-05T09:00:00Z', -3700.00, 'Food Supplier Payment'),
                ('T-80003', acct_id, None, '2025-10-10T09:00:00Z', -4000.00, 'Rent Payment'),
                ('T-80004', acct_id, 'CP501', '2025-11-05T09:00:00Z', -3600.00, 'Food Supplier Payment')
            ]
            
            txn_query_out = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            for txn in baseline_txns:
                cursor.execute(txn_query_out, (txn[0], txn[1], txn[2], txn[3], txn[4], 'USD', 'ACH_OUT', 'Completed', txn[5]))

            # --- The Spike ---
            print(f"Inserting 200 'spike' transactions for {datetime.now().date()}...")
            spike_txns = []
            for i in range(200):
                spike_id = f"T-SPIKE-8{i:03d}"
                amount = round(random.uniform(50.0, 150.0), 2)
                timestamp = datetime(2025, 11, 12, 9, 0, 0) + timedelta(minutes=i*2)
                spike_txns.append((spike_id, acct_id, timestamp, amount, "Web Payment"))
            
            txn_query_in = """INSERT INTO "Transaction" ("TransactionID", "BeneficiaryAccountID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            for txn in spike_txns:
                cursor.execute(txn_query_in, (txn[0], txn[1], txn[2], txn[3], 'USD', 'ACH_IN', 'Completed', txn[4]))

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-912M) and Case (CASE-7513)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert is tied to the *last* transaction (T-SPIKE-8199) that completed the pattern
                ('ALERT-912M', cust_id, acct_id, 'T-SPIKE-8199', 'R009', '2025-11-12T15:38:00Z', 'New', 75)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7513', 'ALERT-912M', 'A001', 'New', '2025-11-12')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Transaction Volume Spike' scenario.")
            print("Customer 'Bella's Bistro (C88001)' and Alert 'ALERT-912M' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()