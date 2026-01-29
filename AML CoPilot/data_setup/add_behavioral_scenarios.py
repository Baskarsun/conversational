import psycopg2
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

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
            print("Connecting to database to insert 'Behavioral' scenarios...")

            # === 1. DOMAIN DATA (Ensuring Dependencies Exist) ===
            print("Inserting/Verifying Domain Data (Analysts, Rules)...")
            cursor.execute(
                """INSERT INTO "Analyst" ("AnalystID", "Name", "Email", "Role") VALUES (%s, %s, %s, %s) ON CONFLICT ("AnalystID") DO NOTHING;""",
                ('A002', 'John Smith', 'john.smith@bank.com', 'Junior Analyst')
            )
            # Rules for both scenarios
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R020', 'New Counterparty Review', 'Low-priority review for new, non-obvious counterparties.', 'Low', 'Triage')
            )
            cursor.execute(
                """INSERT INTO "AlertRule" ("RuleID", "RuleName", "Description", "Severity", "Category") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("RuleID") DO NOTHING;""",
                ('R021', 'Beneficiary Inconsistent with Profile', 'Payment beneficiary type does not match customer KYC profile.', 'High', 'Anomaly')
            )

            # === 2. SCENARIO 1: "Unusual Beneficiaries" ===
            print("--- Inserting 'Unusual Beneficiary' Scenario ---")
            
            # Counterparties
            print("Inserting Counterparties (Staples & Vegas Nightlife)...")
            counterparties_1 = [
                ('CP1601', 'Vegas Nightlife Promotions', '888777666', 'Nevada State Bank', 'USA'),
                ('CP1602', 'Staples Office Supply', '123456789', 'Bank of America', 'USA')
            ]
            cp_query = """INSERT INTO "Counterparty" ("CounterpartyID", "Name", "AccountNumber", "BankName", "BankCountry") VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CounterpartyID") DO NOTHING;"""
            for cp in counterparties_1: cursor.execute(cp_query, cp)

            # Customer (The Charity)
            print("Inserting Customer 'Children's Joy Foundation' (C37001)...")
            cust_id_1 = 'C37001'
            acct_id_1 = 'A37001'
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "AnnualIncome", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus", "LastKYCDate") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id_1, 'N/A', "Children's Joy", "Foundation", 'USA', 'Non-Profit Charity', 500000.00, 'Donations', 150, 'Low', 'Clear', '2024-01-01')
            )
            cursor.execute("""INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "BranchID") 
                              VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                           (acct_id_1, cust_id_1, 'Checking', '2024-01-01', 75000.00, 'B001'))

            # Transactions
            print("Inserting Transactions (Baseline & Anomaly)...")
            transactions_1 = [
                ('T-21001', acct_id_1, 'CP1602', '2025-11-01T10:00:00Z', -500.00, 'ACH_OUT', 'Completed', '987654321', 'Office Supplies'),
                ('T-21002', acct_id_1, 'CP1601', '2025-11-12T14:30:00Z', -25000.00, 'WIRE_OUT', 'Completed', '888777666', 'Event Services')
            ]
            txn_query = """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "BeneficiaryAccountID", "Narrative") 
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;"""
            for txn in transactions_1: cursor.execute(txn_query, (txn[0], txn[1], txn[2], txn[3], txn[4], 'USD', txn[5], txn[6], txn[7], txn[8]))

            # Alert & Case
            print("Inserting Alert (ALERT-925B) and Case (CASE-7526)...")
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                ('ALERT-925B', cust_id_1, acct_id_1, 'T-21002', 'R021', '2025-11-12T14:30:05Z', 'New', 85)
            )
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                ('CASE-7526', 'ALERT-925B', 'A002', 'New', '2025-11-12')
            )


            # === 3. SCENARIO 2: "Uncooperative Customers" ===
            print("\n--- Inserting 'Uncooperative Customer' Scenario ---")

            # Counterparty
            print("Inserting Counterparty (HK Trading)...")
            counterparties_2 = [('CP1501', 'HK Trading Co', 'HK123456789', 'HSBC Hong Kong', 'HKG')]
            for cp in counterparties_2: cursor.execute(cp_query, cp)

            # Customer
            print("Inserting Customer 'Global Trade Solutions' (C36001)...")
            cust_id_2 = 'C36001'
            acct_id_2 = 'A36001'
            cursor.execute(
                """INSERT INTO "Customer" ("CustomerID", "Title", "FirstName", "LastName", "Nationality", "Occupation", "SourceOfFund", "KYCScore", "KYCRating", "KYCStatus") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("CustomerID") DO NOTHING;""",
                (cust_id_2, 'N/A', 'Global Trade', 'Solutions', 'USA', 'Logistics', 'Trade Revenue', 600, 'Medium', 'Clear')
            )
            cursor.execute("""INSERT INTO "Account" ("AccountID", "CustomerID", "AccountType", "RelationshipStartDate", "AccountBalance", "BranchID") 
                              VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT ("AccountID") DO NOTHING;""",
                           (acct_id_2, cust_id_2, 'Business Checking', '2025-03-01', 120000.00, 'B001'))

            # Transaction
            print("Inserting Transaction (New Counterparty)...")
            transactions_2 = [('T-20001', None, 'CP1501', '2025-11-05T10:00:00Z', 40000.00, 'WIRE_IN', 'Completed', acct_id_2, 'Payment INV-302')]
            for txn in transactions_2: cursor.execute(txn_query, (txn[0], txn[1], txn[2], txn[3], txn[4], 'USD', txn[5], txn[6], txn[7], txn[8]))

            # Alert & Case
            print("Inserting Alert (ALERT-924A) and Case (CASE-7525)...")
            alert_id_2 = 'ALERT-924A'
            case_id_2 = 'CASE-7525'
            cursor.execute(
                """INSERT INTO "Alert" ("AlertID", "CustomerID", "AccountID", "TransactionID", "RuleID", "AlertTimestamp", "AlertStatus", "RiskScore") 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("AlertID") DO NOTHING;""",
                # Note the "Investigating" status
                (alert_id_2, cust_id_2, acct_id_2, 'T-20001', 'R020', '2025-11-05T10:00:05Z', 'Investigating', 30)
            )
            cursor.execute(
                """INSERT INTO "Case" ("CaseID", "AlertID", "AnalystID", "CaseStatus", "CreationDate") 
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT ("CaseID") DO NOTHING;""",
                # Note the "In-Progress" status
                (case_id_2, alert_id_2, 'A002', 'In-Progress', '2025-11-05')
            )
            
            # --- THIS IS THE KEY ---
            print("Inserting 'CaseActivity' log for the uncooperative customer...")
            rfi_time = datetime(2025, 11, 5, 14, 0, 0)
            escalate_time = datetime(2025, 11, 12, 10, 0, 0) # 7 days later
            
            case_activities = [
                (case_id_2, 'A002', rfi_time, 'RFI Sent', 'Sent RFI to customer re: new counterparty HK Trading Co. (CP1501). Awaiting response.'),
                (case_id_2, 'A002', escalate_time, 'Escalation', 'RFI deadline (7 days) passed. Customer is non-responsive. Escalating for further review.')
            ]
            activity_query = """INSERT INTO "CaseActivity" ("CaseID", "AnalystID", "ActionTimestamp", "ActionTaken", "Notes") 
                                VALUES (%s, %s, %s, %s, %s);"""
            for activity in case_activities:
                cursor.execute(activity_query, activity)


            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully inserted 'Unusual Beneficiary' and 'Uncooperative Customer' scenarios.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_scenario_data()