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
            print("Connecting to database to insert 'Shell Company' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule, Branch)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B001', 'Main Branch (NYC)', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            
            # --- THIS IS THE CORRECTED LINE ---
            # Changed "Severe" to "High" to pass the check constraint
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R016', 'Suspected Shell Company Activity', 'High-risk KYC profile + rapid pass-through txns with no business logic', 'High', 'Typology')
            )

            # === 2. SCENARIO DATA (The Counterparties) ===
            print("Inserting Counterparties (UAE and Cayman)...")
            counterparties = [
                ('CP1101', 'Emirates Future Capital', 'AE450200000012345678901', 'Emirates NBD', 'ARE'),
                ('CP1102', 'Cayman Equity Fund', 'KY1110000000111122223333', 'Cayman National Bank', 'CYM')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Shell Company) ===
            print("Inserting Customer Apex Global Holdings LLC (C18001)...")
            cust_id = 'C18001'
            acct_id = 'A18001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'N/A', 'Apex Global', 'Holdings LLC', 'USA', 'Global Investments', 10000.00, 'Investments', 920, 'High', 'Review Required', '2025-05-20')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '1209 North Orange St', 'Wilmington', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Business Checking', '2025-05-20', 5000.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Pass-Through Transactions) ===
            print("Inserting the rapid pass-through transactions...")
            transactions = [
                ('T-16001', None, 'CP1101', '2025-11-10T11:00:00Z', 2000000.00, 'USD', 'WIRE_IN', 'Completed', acct_id, 'Investment Capital'),
                ('T-16002', acct_id, 'CP1102', '2025-11-11T15:30:00Z', -1995000.00, 'USD', 'WIRE_OUT', 'Completed', 'KY1110000000111122223333', 'Fund Transfer')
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
            print("Inserting Alert (ALERT-920W) and Case (CASE-7521)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                ('ALERT-920W', cust_id, acct_id, 'T-16002', 'R016', '2025-11-11T15:30:05Z', 'New', 98)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7521', 'ALERT-920W', 'A001', 'New', '2025-11-12')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Shell Company' scenario.")
            print("Customer 'Apex Global Holdings LLC (C18001)' and Alert 'ALERT-920W' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()