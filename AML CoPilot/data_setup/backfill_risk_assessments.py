import psycopg2
import os
import random
from dotenv import load_dotenv
from datetime import date, timedelta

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

def backfill_risk_data():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            print("Connecting to database to backfill 'RiskAssessment' history...")
            
            # 1. Get all our key scenario customers
            # We select customers we've created (not the 'C-RAND' ones)
            cursor.execute("""
                SELECT "CustomerID", "KYCRating", "KYCScore", "LastKYCDate" 
                FROM "Customer" 
                WHERE "CustomerID" LIKE 'C%' AND "CustomerID" NOT LIKE 'C-RAND%';
            """)
            customers = cursor.fetchall()
            
            if not customers:
                print("No scenario customers found. Run the other data scripts first.")
                return

            print(f"Found {len(customers)} scenario customers. Generating risk history...")
            
            insert_query = """
                INSERT INTO "RiskAssessment" 
                ("CustomerID", "AssessmentDate", "OverallRiskScore", "RiskCategory", "RiskFactors") 
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING;
            """
            
            assessment_count = 0
            for cust_id, current_rating, current_score, last_kyc_date in customers:
                
                # 2. Add the CURRENT assessment (from the Customer table)
                if last_kyc_date and current_score and current_rating:
                    cursor.execute(insert_query, 
                        (cust_id, last_kyc_date, current_score, current_rating, 'Periodic KYC Review')
                    )
                    assessment_count += 1
                
                # 3. Add a FAKE HISTORICAL assessment
                if last_kyc_date:
                    # Create a fake past assessment from 1-2 years before the last one
                    past_date = last_kyc_date - timedelta(days=random.randint(365, 730))
                    
                    # Make the past risk slightly different
                    past_rating = random.choice(['Low', 'Medium', 'High'])
                    past_score = random.randint(100, 900)
                    
                    # For our "Severe" PEP, make his past 'High'
                    if current_rating == 'Severe':
                        past_rating = 'High'
                        past_score = 850
                    
                    cursor.execute(insert_query, 
                        (cust_id, past_date, past_score, past_rating, 'Initial Onboarding Review')
                    )
                    assessment_count += 1

            conn.commit()
            print(f"\nSuccessfully inserted {assessment_count} historical risk assessments.")
            print("You can now query the 'RiskAssessment' table in pgAdmin.")

    except psycopg2.Error as e:
        print(f"An error occurred: {e}")
        print("Transaction rolled back.")
        conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    backfill_risk_data()