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

# --- 1. The "Dictionary" for our Entity Registry ---
entity_registry_data = [
    ('ENT-001', 'Customer', 'Core customer PII', 'Customer', 'High (PII)'),
    ('ENT-002', 'CustomerAddress', 'Customer physical addresses', 'Customer', 'High (PII)'),
    ('ENT-003', 'CustomerContact', 'Customer contact info (email/phone)', 'Customer', 'High (PII)'),
    ('ENT-004', 'Account', 'Financial product accounts', 'Accounts', 'High (Financial)'),
    ('ENT-005', 'Nominee', 'Account beneficiary data', 'Accounts', 'Medium'),
    ('ENT-006', 'Transaction', 'Money movement ledger', 'Transactions', 'High (Financial)'),
    ('ENT-007', 'Counterparty', 'External transaction counterparties', 'Transactions', 'Medium'),
    ('ENT-008', 'Alert', 'System-generated AML alerts', 'Risk', 'Medium'),
    ('ENT-009', 'AlertRule', 'Rules that trigger alerts', 'Risk', 'Low'),
    ('ENT-010', 'Case', 'AML investigation cases', 'Risk', 'High (Investigation)'),
    ('ENT-011', 'CaseActivity', 'Analyst notes and logs for a case', 'Risk', 'High (Investigation)'),
    ('ENT-012', 'ScreeningResult', 'PEP/Sanction/Adverse Media logs', 'Risk', 'High (Risk)'),
    ('ENT-013', 'RiskAssessment', 'Historical customer risk scores', 'Risk', 'High (Risk)'),
    ('ENT-014', 'Analyst', 'Bank employee data', 'Internal', 'Medium'),
    ('ENT-015', 'Branch', 'Bank branch data', 'Internal', 'Low'),
    ('ENT-016', 'EntityRegistry', 'This metadata table', 'Governance', 'Low'),
    ('ENT-017', 'AuditTrail', 'This audit log table', 'Governance', 'High (Audit)')
]

# --- 2. The "Fake" Audit Logs We Will Create ---
# (CaseID, AnalystID, Timestamp, Action, Comment, IP)
audit_log_data = [
    # For CASE-7525 (Uncooperative Customer)
    ('CASE-7525', 'A002', '2025-11-05 14:00:00', 'Update Case', 'Analyst added note: Sent RFI', '10.1.5.22'),
    ('CASE-7525', 'A002', '2025-11-12 10:00:00', 'Update Case', 'Analyst added note: Customer non-responsive', '10.1.5.22'),
    
    # For CASE-7524 (Crypto Mixer)
    ('CASE-7524', 'A003', '2025-11-13 10:00:10', 'Update Case', 'System Bot added note: Traced to mixer', '127.0.0.1'),
    
    # For CASE-7527 (PEP Transaction)
    ('CASE-7527', 'A003', '2025-11-12 09:00:10', 'Update Case', 'System Bot added note: PEP Flagged', '127.0.0.1')
]


def get_connection():
    """Establishes a connection to the PostgreSQL database."""
    return psycopg2.connect(
        host=DB_HOST,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def backfill_governance_data():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            print("Connecting to database to backfill 'EntityRegistry' and 'AuditTrail'...")

            # === 1. POPULATE THE ENTITY REGISTRY ===
            print(f"Populating 'EntityRegistry' with {len(entity_registry_data)} entries...")
            
            registry_query = """
                INSERT INTO "EntityRegistry" 
                ("EntityID", "EntityName", "Description", "DataDomain", "SensitivityLevel") 
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT ("EntityID") DO NOTHING;
            """
            for entity in entity_registry_data:
                cursor.execute(registry_query, entity)

            # === 2. POPULATE THE AUDIT TRAIL ===
            print(f"Populating 'AuditTrail' with {len(audit_log_data)} simulated log entries...")
            
            # We need the EntityID for the "Case" table, which we just inserted
            case_entity_id = 'ENT-010'
            
            audit_query = """
                INSERT INTO "AuditTrail"
                ("AnalystID", "EntityID", "ActionType", "ActionTimestamp", "Comments", "IPAddress")
                VALUES (%s, %s, %s, %s, %s, %s);
            """
            
            for log in audit_log_data:
                # (AnalystID, EntityID, ActionType, Timestamp, Comment, IP)
                cursor.execute(audit_query, (log[1], case_entity_id, log[3], log[2], log[4], log[5]))

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully populated 'EntityRegistry' and 'AuditTrail'.")
            print("The database is now fully consistent and looks like a live system.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    backfill_governance_data()