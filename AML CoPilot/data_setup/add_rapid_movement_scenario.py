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
            print("Connecting to database to insert 'Rapid Movement of Funds' scenario...")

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
                ('R006', 'Rapid Movement of Funds', 'Funds > $10k deposited and withdrawn within 48 hours', 'High', 'Velocity')
            )

            # === 2. SCENARIO DATA (The "Villains" / Counterparties) ===
            print("Inserting Counterparties (Inbound Shell Co & Outbound Offshore)...")
            counterparties = [
                ('CP201', 'Apex Global Ventures', 'AE450200000011112222333', 'FAB Bank', 'ARE'),
                ('CP202', 'Eternity Holdings S.A.', 'PA-88-0100-0000-00-123456789', 'Banco General', 'PAN')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties:
                cursor.execute(cp_query, cp)

            # === 3. THE "ACTOR" (The Mule Account) ===
            print("Inserting Customer Kevin Lee (C90123)...")
            cust_id = 'C90123'
            acct_id = 'A40001'
            
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "DOB", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id, 'Mr.', 'Kevin', 'Lee', '2004-08-20', 'USA', 'Student', 0.00, 'Family Support', 550, 'Medium', 'Clear', '2025-09-01')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerAddress" ("CustomerID", "AddressType", "Address", "City", "Country") 
                   VALUES (%s, %s, %s, %s, %s);""",
                (cust_id, 'Primary', '100 University Ave', 'New York', 'USA')
            )
            
            cursor.execute(
                """INSERT INTO "CustomerContact" ("CustomerID", "ContactType", "ContactValue") 
                   VALUES (%s, %s, %s);""",
                (cust_id, 'Email', 'k.lee.student@nyu.edu')
            )

            print(f"Inserting Account ({acct_id})...")
            cursor.execute(
                """INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "Currency", "AccountStatus", "BranchID") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                (acct_id, cust_id, 'Checking', '2025-09-01', 500.00, 'USD', 'Active', 'B001')
            )

            # === 4. THE "EVIDENCE" (The Transactions) ===
            print("Inserting Transactions (Legit noise, then the rapid movement)...")
            transactions = [
                # Legit "Noise" Transactions
                ('T-30001', None, None, '2025-10-01T10:00:00Z', 1000.00, 'USD', 'ACH_IN', 'Completed', acct_id, 'Family Support'),
                ('T-30002', acct_id, None, '2025-10-03T13:00:00Z', -50.00, 'USD', 'DEBIT_CARD', 'Completed', None, 'University Bookstore'),
                
                # The "Rapid Movement" Transactions
                # INBOUND WIRE
                ('T-30003', None, 'CP201', '2025-11-11T09:00:00Z', 150000.00, 'USD', 'WIRE_IN', 'Completed', acct_id, 'Investment'),
                # OUTBOUND WIRE (90 minutes later)
                ('T-30004', acct_id, 'CP202', '2025-11-11T10:30:00Z', -149850.00, 'USD', 'WIRE_OUT', 'Completed', 'PA-88-0100-0000-00-123456789', 'Payment')
            ]
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "BeneficiaryAccountID", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            for txn in transactions:
                # Adjust for inbound (Amount > 0) vs outbound (Amount < 0)
                amount = txn[4]
                if amount > 0: # Inbound
                    originating_acct = txn[1]
                    beneficiary_acct = txn[8]
                else: # Outbound
                    originating_acct = txn[1]
                    beneficiary_acct = txn[8]
                    
                cursor.execute(txn_query, (txn[0], originating_acct, txn[2], txn[3], txn[4], txn[5], txn[6], txn[7], beneficiary_acct, txn[9]))

            # === 5. THE "ALERT" (The Trigger) ===
            print("Inserting Alert (ALERT-907H) and Case (CASE-7508)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # The alert is triggered by the outbound transaction (T-30004) which completes the pattern
                ('ALERT-907H', cust_id, acct_id, 'T-30004', 'R006', '2025-11-11T10:30:10Z', 'New', 90)
            )
            
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7508', 'ALERT-907H', 'A001', 'New', '2025-11-11')
            )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Rapid Movement of Funds' (Mule) scenario.")
            print("Customer 'Kevin Lee (C90123)' and Alert 'ALERT-907H' are now in the database.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()