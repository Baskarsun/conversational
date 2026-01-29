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
            print("Connecting to database to insert 'Complex Corporate Layering' scenario...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analyst, Rule, Branch)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A001', 'Jane Doe', 'jane.doe@bank.com', 'Senior Analyst')
            )
            cursor.execute("""INSERT INTO "Branch" ("BranchID", "BranchName", "Country") VALUES ('B001', 'Main Branch (NYC)', 'USA') ON CONFLICT ("BranchID") DO NOTHING;""")
            
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R017', 'Complex Layering / Pass-Through', 'Funds rapidly pass through multiple related accounts before exiting.', 'High', 'Layering')
            )

            # === 2. SCENARIO DATA (The Counterparties) ===
            print("Inserting Counterparties (Inbound & Outbound)...")
            counterparties = [
                # Inbound from UAE
                ('CP1201', 'Emirates Development Fund', 'AE450200000012345678901', 'Emirates NBD', 'ARE'),
                # Outbound to BVI
                ('CP1202', 'BVI Horizon Capital', 'VG96VPVG0000012345678901', 'FirstCaribbean Bank', 'VGB')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTORS" (The 3 Shell Companies) ===
            print("Inserting 3 Shell Customers (Astra, Orion, Phoenix)...")
            shell_customers = [
                ('C29001', 'Astra Ventures', 'LLC', 'Investment Holding', 950),
                ('C29002', 'Orion Holdings', 'SA', 'Investment Holding', 950),
                ('C29003', 'Phoenix Group', 'Ltd', 'Investment Holding', 950)
            ]
            
            cust_query = """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;"""
            
            for cust in shell_customers:
                cursor.execute(cust_query,
                    (cust[0], 'N/A', cust[1], cust[2], 'USA', cust[3], 0.00, 'Investments', cust[4], 'High', 'Review Required', '2025-10-01')
                )
                # Add the shell company "tells"
                cursor.execute(
                    """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                       VALUES (%s, %s, %s, %s, %s);""",
                    (cust[0], 'Primary', '1209 North Orange St', 'Wilmington', 'USA')
                )

            # === 4. THE "SETUP" (The Accounts) ===
            print(f"Inserting 3 accounts for the Shell Companies...")
            shell_accounts = [
                ('A29001', 'C29001', 'Business Checking'),
                ('A29002', 'C29002', 'Business Checking'),
                ('A29003', 'C29003', 'Business Checking')
            ]
            
            acc_query = """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;"""
            for acc in shell_accounts:
                # Balances are 0, they will be updated by txns (in a real system)
                cursor.execute(acc_query, (acc[0], acc[1], acc[2], '2025-10-01', 0.00, 'USD', 'Active', 'B001'))

            # === 5. THE "EVIDENCE" (The Layering Transactions) ===
            print("Inserting the 4 layering transactions...")
            transactions = [
                # 1. INBOUND from UAE to Astra
                ('T-17001', None, 'A29001', 'CP1201', '2025-11-10T10:00:00Z', 5000000.00, 'WIRE_IN', 'Investment'),
                # 2. LAYER 1: Astra to Orion
                ('T-17002', 'A29001', 'A29002', None, '2025-11-10T15:00:00Z', -4990000.00, 'INTERNAL_TRANSFER', 'Transfer'),
                # 3. LAYER 2: Orion to Phoenix
                ('T-17003', 'A29002', 'A29003', None, '2025-11-11T09:30:00Z', -4980000.00, 'INTERNAL_TRANSFER', 'Transfer'),
                # 4. OUTBOUND from Phoenix to BVI
                ('T-17004', 'A29003', None, 'CP1202', '2025-11-11T14:00:00Z', -4970000.00, 'WIRE_OUT', 'Capital Distribution')
            ]
            
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "BeneficiaryAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            
            for txn in transactions:
                cursor.execute(txn_query, (txn[0], txn[1], txn[2], txn[3], txn[4], abs(txn[5]), 'USD', txn[6], 'Completed', txn[7]))

            # === 6. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-921X) and Case (CASE-7522)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert is tied to the final outbound wire (T-17004) from C29003
                ('ALERT-921X', 'C29003', 'A29003', 'T-17004', 'R017', '2025-11-11T14:00:05Z', 'New', 100)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7522', 'ALERT-921X', 'A001', 'New', '2025-11-11')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Complex Corporate Layering' scenario.")
            print("Customers 'Astra, Orion, Phoenix' and Alert 'ALERT-921X' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()