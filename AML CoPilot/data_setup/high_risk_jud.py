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
            print("Connecting to database to insert 'High-Risk Jurisdiction' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            # We use ON CONFLICT DO NOTHING to avoid errors if this data
            # was already inserted by another script.
            print("Inserting/Verifying Domain Data (Branch, Analyst, Rule)...")
            cursor.execute(
                """INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES (%s, %s, %s) ON CONFLICT ("BranchID") DO NOTHING;""",
                ('B001', 'Main Branch (NYC)', 'USA')
            )
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity") VALUES (%s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R003', 'High-Risk Jurisdiction Tx', 'Transaction to/from a high-risk country', 'High')
            )

            # === 2. SCENARIO DATA (The "Villains") ===
            print("Inserting Counterparties...")
            counterparties = [
                ('CP101', 'Caracas Consulting Group S.A.', 'VE-90-2100-0081-81-0001234567', 'Banco de Venezuela', 'VEN'),
                ('CP102', 'Pyongyang Imports', 'KP-11-2100-0000-00-1111111', 'Foreign Trade Bank of the DPRK', 'PRK')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer Michael Evans (C77889)...")
            cust_id = 'C77889'
            acct_id = 'A20001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "IDNumber", "IDType", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'Mr.', 'Michael', 'Evans', '1978-11-05', 'USA', 'D78123901', 'Passport', 'Independent Consultant', 110000.00, 'Consulting Fees', 620, 'Medium', 'Clear', '2025-05-15')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '888 Biscayne Blvd', 'Miami', 'USA')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerContact" ("CustomerID", "ContactType", "ContactValue") 
                   VALUES (%s, %s, %s);""",
                (cust_id, 'Email', 'm.evans.consult@gmail.com')
            )

            print("Inserting Account (A20001)...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Checking', '2025-05-15', 3100.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Transactions) ===
            print("Inserting Transactions...")
            transactions = [
                ('T-10001', acct_id, None, '2025-11-01T14:30:00Z', 1200.00, 'USD', 'WIRE_OUT', 'Completed', 'GB29NWBK60161331926819', 'Payment for services'),
                ('T-10002', acct_id, 'CP101', '2025-11-09T09:15:00Z', 14500.00, 'USD', 'WIRE_OUT', 'Completed', 'VE-90-2100-0081-81-0001234567', 'Consulting fee split'),
                ('T-10003', acct_id, 'CP102', '2025-11-10T11:05:00Z', 19900.00, 'USD', 'WIRE_OUT', 'Completed', 'KP-11-2100-0000-00-1111111', 'Import/Export services')
            ]
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "BeneficiaryAccountID", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            for txn in transactions:
                cursor.execute(txn_query, txn)

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-905F) and Case (CASE-7506)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                ('ALERT-905F', cust_id, acct_id, 'T-10003', 'R003', '2025-11-10T11:05:10Z', 'New', 95)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7506', 'ALERT-905F', 'A001', 'New', '2025-11-10')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'High-Risk Jurisdiction' scenario.")
            print("Customer 'Michael Evans (C77889)' and Alert 'ALERT-905F' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()