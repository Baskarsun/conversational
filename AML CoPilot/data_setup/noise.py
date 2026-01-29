import psycopg2
import os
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

def insert_noise_data():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            print("Connecting to database to add legitimate 'noise' transactions...")
            # === 3. Michael Evans (C77889, A20001) - Consultant ===
            # His "noise" establishes a baseline before his high-risk wires.
            print("Adding legit transactions for Michael Evans...")
            acct_id_3 = 'A20001'
            noise_txns_3 = [
                {'type': 'WIRE_IN', 'amount': 7500.00, 'narrative': 'Consulting Fee - ABC Corp'},
                {'type': 'ACH_OUT', 'amount': -2000.00, 'narrative': 'Rent - Miami Towers'},
                {'type': 'DEBIT_CARD', 'amount': -400.00, 'narrative': 'American Airlines'},
                {'type': 'WIRE_IN', 'amount': 8200.00, 'narrative': 'Consulting Fee - XYZ Inc'}
            ]
            for txn in noise_txns_3:
                cursor.execute(
                    """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "Narrative") 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;""",
                    (f"T-NOISE-M-{random.randint(100, 999)}", acct_id_3, fake.date_time_between(start_date="-6m", end_date="-1w"), txn['amount'], 'USD', txn['type'], 'Completed', txn['narrative'])
                )
                
            # === 4. Richard Chen (C80001, A30001) - Private Investor ===
            # His "noise" should be other large, but *legitimate*, investment moves.
            print("Adding legit transactions for Richard Chen...")
            acct_id_4 = 'A30001'
            noise_txns_4 = [
                {'type': 'WIRE_IN', 'amount': 750000.00, 'narrative': 'Capital Call Return - KKR Fund'},
                {'type': 'WIRE_OUT', 'amount': -300000.00, 'narrative': 'Payment to "JPMorgan Securities"'},
                {'type': 'WIRE_OUT', 'amount': -25000.00, 'narrative': 'Tax Payment - IRS'},
                {'type': 'WIRE_IN', 'amount': 50000.00, 'narrative': 'Dividend - AAPL'}
            ]
            for txn in noise_txns_4:
                cursor.execute(
                    """INSERT INTO "Transaction" ("TransactionID", "OriginatingAccountID", "Timestamp", "Amount", "Currency", "TransactionType", "Status", "Narrative") 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT ("TransactionID") DO NOTHING;""",
                    (f"T-NOISE-R-{random.randint(100, 999)}", acct_id_4, fake.date_time_between(start_date="-6m", end_date="-1w"), txn['amount'], 'USD', txn['type'], 'Completed', txn['narrative'])
                )

            # --- Commit all changes ---
            conn.commit()
            print("\nSuccessfully added legitimate 'noise' transactions for 4 key customers.")
            print("The database now has a more realistic transaction history.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    insert_noise_data()