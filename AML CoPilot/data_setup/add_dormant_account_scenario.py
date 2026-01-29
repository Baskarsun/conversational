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
            print("Connecting to database to insert 'Dormant Account' scenario...")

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
                ('R008', 'Dormant Account Activation', 'Account with no activity for 180+ days has new transaction > $10,000', 'High', 'Anomaly')
            )

            # === 2. SCENARIO DATA (The Counterparties) ===
            print("Inserting Counterparties...")
            counterparties = [
                ('CP401', 'Phoenix Trading LLC', 'AE450200000033334444555', 'FAB Bank', 'ARE'),
                ('CP402', 'Global Ventures S.A.', 'PA-90-0100-0000-00-987654321', 'Banco General', 'PAN')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Customer) ===
            print("Inserting Customer David Chen (C10101)...")
            cust_id = 'C10101'
            acct_id = 'A10101'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'Mr.', 'David', 'Chen', '1988-02-25', 'USA', 'Librarian', 50000.00, 'Salary', 180, 'Low', 'Clear', '2020-01-15')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '789 Book St', 'New York', 'USA')
            )

            print(f"Inserting Account ({acct_id})...")
            # Note the 2020 start date and the final balance of $300 ($100 start + $80k - $79.8k)
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Savings', '2020-01-15', 300.00, 'USD', 'Active', 'B001')
            )
            # We explicitly add NO past transactions to make it dormant.

            # === 4. THE "EVIDENCE" (The Sudden Transactions) ===
            print("Inserting the sudden burst of transactions...")
            transactions = [
                # INBOUND WIRE
                ('T-70001', None, 'CP401', '2025-11-12T09:00:00Z', 80000.00, 'USD', 'WIRE_IN', 'Completed', acct_id, 'Payment'),
                # OUTBOUND WIRE (5.5 hours later)
                ('T-70002', acct_id, 'CP402', '2025-11-12T14:30:00Z', -79800.00, 'USD', 'WIRE_OUT', 'Completed', 'PA-90-0100-0000-00-987654321', 'Service fee')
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
            print("Inserting Alert (ALERT-911L) and Case (CASE-7512)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert triggers on the first transaction (T-70001) that "wakes up" the account
                ('ALERT-911L', cust_id, acct_id, 'T-70001', 'R008', '2025-11-12T09:00:10Z', 'New', 92)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7512', 'ALERT-911L', 'A002', 'New', '2025-11-12')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Dormant Account' scenario.")
            print("Customer 'David Chen (C10101)' and Alert 'ALERT-911L' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()