import psycopg2
import os
from faker import Faker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

fake = Faker()

# --- Master List of Scenario Customers ---
# We'll add contact info for all of these.
# (CustomerID, FirstName, LastName, EmailDomain)
customers_to_update = [
    ('C10101', 'David', 'Chen', 'gmail.com'),
    ('C18001', 'contact', 'Apex', 'apex-global.com'),
    ('C19001', 'info', 'DiamondImports', 'diamondimports.com'),
    ('C22001', 'admin', 'Innovate', 'innovate-sol.com'),
    ('C25001', 'office', 'CoastalFish', 'coastalfish.com'),
    ('C29001', 'contact', 'Astra', 'astra-ventures.com'),
    ('C29002', 'contact', 'Orion', 'orion-holdings.com'),
    ('C29003', 'contact', 'Phoenix', 'phoenix-group.com'),
    ('C31001', 'legal', 'Serpentis', 'serpentis-cap.com'),
    ('C33001', 'orders', 'CornerBookstore', 'cornerbookstore.com'),
    ('C35001', 'alexey', 'petrov', 'proton.me'),
    ('C36001', 'info', 'GlobalTrade', 'globaltrade-sol.com'),
    ('C37001', 'donations', 'ChildrensJoy', 'childrensjoy.org'),
    ('C40001', 'victor', 'ramirez', 'gov.ven'),
    ('C40002', 'sofia', 'ramirez', 'gmail.com'),
    ('C44001', 'scott', 'miller', 'smiller-invest.com'),
    ('C50001', 'cynthia', 'miller', 'cynthiadesign.com'),
    ('C55001', 'orders', 'MainStBakery', 'mainstbakery.com'),
    ('C60001', 'maria', 'gomez', 'gomeznails.com'),
    ('C70001', 'dispatch', 'Apex', 'apex-logistics.com'),
    ('C77889', 'm.evans', 'consult', 'gmail.com'), # Already has email, but this will add phone
    ('C80001', 'r.chen', 'holdings', 'chen-holdings.sg'), # Already has email
    ('C88001', 'info', 'BellasBistro', 'bellasbistro.com'),
    ('C90123', 'k.lee', 'student', 'nyu.edu') # Already has email
]

def get_connection():
    """Establishes a connection to the PostgreSQL database."""
    return psycopg2.connect(
        host=DB_HOST,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def backfill_data():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            print("Connecting to database to backfill missing contact info...")
            
            insert_query = """
                INSERT INTO "CustomerContact" ("CustomerID", "ContactType", "ContactValue") 
                VALUES (%s, %s, %s)
                ON CONFLICT DO NOTHING;
            """
            
            count = 0
            for cust_id, first, last, domain in customers_to_update:
                # 1. Generate Email
                email = f"{first.lower()}.{last.lower()}@{domain}"
                
                # 2. Generate Phone
                phone = fake.phone_number()
                
                # 3. Insert Email
                cursor.execute(insert_query, (cust_id, 'Email', email))
                
                # 4. Insert Phone
                cursor.execute(insert_query, (cust_id, 'Phone', phone))
                count += 1
            
            conn.commit()
            print(f"\nSuccessfully backfilled contact info for {count} customers.")
            print("You can now re-run your 'Customer 360' queries in pgAdmin to see the new data.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    backfill_data()