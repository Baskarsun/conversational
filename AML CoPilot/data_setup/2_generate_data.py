import psycopg2
import os
import json
import random
from faker import Faker
from dotenv import load_dotenv
from datetime import datetime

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

def generate_data():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            print("Starting data generation...")
            
            # === 1. HAND-CRAFTED DEMO SCENARIOS ===
            # These are our "golden" cases for the demo
            
            # Scenario 1: The "Structuring" Auto Shop Owner (John Smith)
            kyc_1 = {"occupation": "Owner, 'Smith's Auto Body'", "source_of_funds": "Business Revenue"}
            cursor.execute("INSERT INTO customers (customer_id, full_name, date_of_birth, risk_rating, pep_status, onboarding_date, kyc_profile) VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (customer_id) DO NOTHING",
                           ('C12345', 'John A. Smith', '1985-04-12', 'Medium', False, '2019-03-12', json.dumps(kyc_1)))
            
            txns_1 = [
                ('T-5677', 'C12345', '2025-11-02T11:05:00Z', 'CASH_DEPOSIT', 9500.00, '{"type": "cash"}'),
                ('T-5678', 'C12345', '2025-11-04T14:22:00Z', 'CASH_DEPOSIT', 9500.00, '{"type": "cash"}'),
                ('T-5679', 'C12345', '2025-11-06T09:15:00Z', 'CASH_DEPOSIT', 9500.00, '{"type": "cash"}')
            ]
            for txn in txns_1: cursor.execute("INSERT INTO transactions (transaction_id, customer_id, timestamp, type, amount, counterparty) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (transaction_id) DO NOTHING", txn)
            
            cursor.execute("INSERT INTO alerts (alert_id, case_id, customer_id, status, rule_triggered, summary) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (alert_id) DO NOTHING",
                           ('ALERT-901B', 'CASE-7502', 'C12345', 'New', 'Cash Structuring', '3 cash deposits ($9.5k x 3)'))

            # Scenario 2: The "False Positive" Tech Employee (Dr. Sarah Chen)
            kyc_2 = {"occupation": "Software Architect", "source_of_funds": "Salary", "employer": "TechCorp Inc."}
            cursor.execute("INSERT INTO customers (customer_id, full_name, date_of_birth, risk_rating, pep_status, onboarding_date, kyc_profile) VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (customer_id) DO NOTHING",
                           ('C67890', 'Dr. Sarah Chen', '1990-07-22', 'Low', False, '2021-11-01', json.dumps(kyc_2)))
            
            txns_2 = [
                ('T-8001', 'C67890', '2025-11-05T15:00:00Z', 'WIRE_IN', 75000.00, '{"name": "TechCorp Inc. Payroll", "type": "payroll"}'),
                ('T-7950', 'C67890', '2024-11-06T14:00:00Z', 'WIRE_IN', 72000.00, '{"name": "TechCorp Inc. Payroll", "type": "payroll"}')
            ]
            for txn in txns_2: cursor.execute("INSERT INTO transactions (transaction_id, customer_id, timestamp, type, amount, counterparty) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (transaction_id) DO NOTHING", txn)
            
            cursor.execute("INSERT INTO alerts (alert_id, case_id, customer_id, status, rule_triggered, summary) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (alert_id) DO NOTHING",
                           ('ALERT-902C', 'CASE-7503', 'C67890', 'New', 'Large Incoming Wire', 'Single incoming wire of $75,000'))
            
            cursor.execute("INSERT INTO cases (case_id, customer_id, status, created_at, resolution_summary) VALUES (%s, %s, %s, %s, %s) ON CONFLICT (case_id) DO NOTHING",
                           ('CASE-6100', 'C67890', 'Closed - False Positive', '2024-11-07', 'Analyst (J. Doe) confirmed $72k wire was annual bonus. Closed.'))

            # Scenario 3: The "High-Risk" Student (Marcus Cole)
            kyc_3 = {"occupation": "Student", "source_of_funds": "Family Support", "address": "1 University Plz, New York, NY"}
            cursor.execute("INSERT INTO customers (customer_id, full_name, date_of_birth, risk_rating, pep_status, onboarding_date, kyc_profile) VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (customer_id) DO NOTHING",
                           ('C55501', 'Marcus Cole', '2004-01-30', 'High', False, '2025-10-15', json.dumps(kyc_3)))
            
            txns_3 = [
                ('T-9000', 'C55501', '2025-10-16T10:00:00Z', 'WIRE_IN', 20000.00, '{"name": "M. Cole Sr.", "type": "family"}'),
                ('T-9001', 'C55501', '2025-11-06T18:30:00Z', 'WIRE_OUT', 15000.00, '{"name": "S. Petrovic", "bank_name": "Vektor Banka", "country": "LVA"}')
            ]
            for txn in txns_3: cursor.execute("INSERT INTO transactions (transaction_id, customer_id, timestamp, type, amount, counterparty) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (transaction_id) DO NOTHING", txn)
            
            cursor.execute("INSERT INTO alerts (alert_id, case_id, customer_id, status, rule_triggered, summary) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (alert_id) DO NOTHING",
                           ('ALERT-903D', 'CASE-7504', 'C55501', 'New', 'High-Risk Jurisdiction Wire', 'Outgoing wire of $15,000 to Latvia (LVA)'))

            print("Hand-crafted scenarios inserted.")
            
            # === 2. "NOISE" DATA GENERATION ===
            print("Generating 1,000 random customers and 50,000 'noise' transactions...")
            customer_ids = []
            for i in range(1000):
                cust_id = f"C-RAND-{random.randint(10000, 99999)}"
                customer_ids.append(cust_id)
                kyc_profile = {"occupation": fake.job(), "source_of_funds": "Salary"}
                cursor.execute("INSERT INTO customers (customer_id, full_name, date_of_birth, risk_rating, pep_status, onboarding_date, kyc_profile) VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (customer_id) DO NOTHING",
                               (cust_id, fake.name(), fake.date_of_birth(minimum_age=18, maximum_age=80), 'Low', False, fake.date_between(start_date='-10y', end_date='today')
, json.dumps(kyc_profile)))

            for i in range(50000):
                tx_id = f"T-RAND-{i}"
                cust_id = random.choice(customer_ids)
                ts = fake.date_time_between(start_date="-2y", end_date="now")
                tx_type = random.choice(['ACH_IN', 'DEBIT_CARD', 'WIRE_OUT', 'CHECK_DEPOSIT'])
                amount = round(random.uniform(10.0, 5000.0), 2)
                cp = {"name": fake.company(), "country": fake.country_code()}
                cursor.execute("INSERT INTO transactions (transaction_id, customer_id, timestamp, type, amount, counterparty) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (transaction_id) DO NOTHING",
                               (tx_id, cust_id, ts, tx_type, amount, json.dumps(cp)))

            conn.commit()
            print("Data generation complete.")
            
    except psycopg2.Error as e:
        print(f"An error occurred during data generation: {e}")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    generate_data()