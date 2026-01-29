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
            print("Connecting to database to insert 'Misdescription of Goods (TBML)' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule, Branch)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B001', 'Main Branch (NYC)', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            
            # This rule is similar to Over-Invoicing but distinct
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R015', 'Misdescription of Goods', 'Txn goods description is inconsistent with customer KYC profile/industry', 'High', 'TBML')
            )

            # === 2. SCENARIO DATA (The Counterparties) ===
            print("Inserting Counterparties (Legit & Suspicious)...")
            counterparties = [
                # The legit one
                ('CP1001', 'Global Seafoods Ltd', 'VN580010000012345678901', 'Vietcombank', 'VNM'),
                # The suspicious one
                ('CP1002', 'Onyx Electronics Trading', 'AE450200000012345678901', 'Emirates NBD', 'ARE')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Coastal Fish Packers (C25001)...")
            cust_id = 'C25001'
            acct_id = 'A25001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'N/A', 'Coastal', 'Fish Packers', 'USA', 'Seafood Wholesaler', 4000000.00, 'Trade Revenue', 650, 'Medium', 'Clear', '2025-04-01')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '123 Fish Market Rd', 'Boston', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Business Checking', '2025-04-01', 950000.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Baseline & The Anomaly) ===
            print("Inserting Transactions (The baseline and the anomaly)...")
            transactions = [
                # --- The Baseline "Noise" (Legit trade) ---
                ('T-15001', acct_id, 'CP1001', '2025-11-01T10:00:00Z', -50000.00, 'WIRE_OUT', 'VN580010000012345678901', 'Inv #S-456 - Frozen Shrimp'),
                
                # --- The Anomaly (Misdescription) ---
                ('T-15002', acct_id, 'CP1002', '2025-11-12T15:30:00Z', -750000.00, 'WIRE_OUT', 'AE450200000012345678901', "Inv #O-991 - 10,000 units - 'Computer Components'")
            ]
            
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "BeneficiaryAccountID", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            
            for txn in transactions:
                cursor.execute(txn_query, (txn[0], txn[1], txn[2], txn[3], txn[4], 'USD', txn[5], 'Completed', txn[6], txn[7]))

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-919U) and Case (CASE-7520)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert is triggered by the misdescribed transaction (T-15002)
                ('ALERT-919U', cust_id, acct_id, 'T-15002', 'R015', '2025-11-12T15:30:05Z', 'New', 90)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7520', 'ALERT-919U', 'A001', 'New', '2025-11-13')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Misdescription of Goods (TBML)' scenario.")
            print("Customer 'Coastal Fish Packers (C25001)' and Alert 'ALERT-919U' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()