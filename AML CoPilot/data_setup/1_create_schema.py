import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

# ==============================
# SQL SCHEMA (Full AML/KYC Schema)
# ==============================
SCHEMA_SQL = """
-- ========= DROP OLD TABLES (Reverse order to avoid FK errors) =========
DROP TABLE IF EXISTS "AuditTrail" CASCADE;
DROP TABLE IF EXISTS "EntityRegistry" CASCADE;
DROP TABLE IF EXISTS "ScreeningResult" CASCADE;
DROP TABLE IF EXISTS "RiskAssessment" CASCADE;
DROP TABLE IF EXISTS "CaseActivity" CASCADE;
DROP TABLE IF EXISTS "Case" CASCADE;
DROP TABLE IF EXISTS "Alert" CASCADE;
DROP TABLE IF EXISTS "AlertRule" CASCADE;
DROP TABLE IF EXISTS "Transaction" CASCADE;
DROP TABLE IF EXISTS "Counterparty" CASCADE;
DROP TABLE IF EXISTS "Nominee" CASCADE;
DROP TABLE IF EXISTS "Account" CASCADE;
DROP TABLE IF EXISTS "CustomerContact" CASCADE;
DROP TABLE IF EXISTS "CustomerAddress" CASCADE;
DROP TABLE IF EXISTS "Analyst" CASCADE;
DROP TABLE IF EXISTS "Branch" CASCADE;
DROP TABLE IF EXISTS "Customer" CASCADE;

-- ========= DOMAIN TABLES =========

CREATE TABLE "Customer" (
    "CustomerID" VARCHAR(50) PRIMARY KEY,
    "Title" VARCHAR(20),
    "FirstName" VARCHAR(100) NOT NULL,
    "LastName" VARCHAR(100) NOT NULL,
    "DOB" DATE,
    "Nationality" VARCHAR(100),
    "IDNumber" VARCHAR(100),
    "IDType" VARCHAR(50),
    "Occupation" VARCHAR(255),
    "AnnualIncome" NUMERIC(19, 2),
    "SourceOfFund" TEXT,
    "KYCScore" INT,
    "KYCRating" VARCHAR(20) CHECK ("KYCRating" IN ('Low', 'Medium', 'High', 'Severe')),
    "KYCStatus" VARCHAR(50),
    "LastKYCDate" DATE
);

CREATE TABLE "Branch" (
    "BranchID" VARCHAR(50) PRIMARY KEY,
    "BranchName" VARCHAR(255) NOT NULL,
    "Region" VARCHAR(100),
    "Country" VARCHAR(100),
    "Address" VARCHAR(255),
    "ContactNumber" VARCHAR(50),
    "Email" VARCHAR(255),
    "ManagerName" VARCHAR(255),
    "BranchStatus" VARCHAR(20) DEFAULT 'Active'
);

CREATE TABLE "Analyst" (
    "AnalystID" VARCHAR(50) PRIMARY KEY,
    "Name" VARCHAR(255) NOT NULL,
    "Email" VARCHAR(255) UNIQUE NOT NULL,
    "Role" VARCHAR(100),
    "Department" VARCHAR(100),
    "BranchID" VARCHAR(50) REFERENCES "Branch"("BranchID"),
    "AnalystStatus" VARCHAR(20) DEFAULT 'Active',
    "LastLogin" TIMESTAMPTZ
);

CREATE TABLE "AlertRule" (
    "RuleID" VARCHAR(50) PRIMARY KEY,
    "RuleName" VARCHAR(255) NOT NULL,
    "Description" TEXT,
    "Severity" VARCHAR(20) CHECK ("Severity" IN ('Low', 'Medium', 'High')),
    "Category" VARCHAR(100)
);

CREATE TABLE "Counterparty" (
    "CounterpartyID" VARCHAR(50) PRIMARY KEY,
    "Name" VARCHAR(255),
    "AccountNumber" VARCHAR(100),
    "BankName" VARCHAR(255),
    "BankCountry" VARCHAR(100)
);

CREATE TABLE "EntityRegistry" (
    "EntityID" VARCHAR(50) PRIMARY KEY,
    "EntityName" VARCHAR(255) NOT NULL,
    "Description" TEXT,
    "DataDomain" VARCHAR(100),
    "SensitivityLevel" VARCHAR(50),
    "IsMasterData" BOOLEAN,
    "IsTransactional" BOOLEAN
);

-- ========= CUSTOMER-RELATED TABLES =========

CREATE TABLE "CustomerAddress" (
    "AddressID" SERIAL PRIMARY KEY,
    "CustomerID" VARCHAR(50) NOT NULL REFERENCES "Customer"("CustomerID"),
    "AddressType" VARCHAR(50),
    "Address" VARCHAR(255),
    "City" VARCHAR(100),
    "Country" VARCHAR(100)
);

CREATE TABLE "CustomerContact" (
    "ContactID" SERIAL PRIMARY KEY,
    "CustomerID" VARCHAR(50) NOT NULL REFERENCES "Customer"("CustomerID"),
    "ContactType" VARCHAR(50),
    "ContactValue" VARCHAR(255) NOT NULL
);

CREATE TABLE "Account" (
    "AccountID" VARCHAR(50) PRIMARY KEY,
    "CustomerID" VARCHAR(50) NOT NULL REFERENCES "Customer"("CustomerID"),
    "AccountType" VARCHAR(50),
    "RelationshipStartDate" DATE,
    "AccountBalance" NUMERIC(19, 2) NOT NULL DEFAULT 0.00,
    "Currency" VARCHAR(10) NOT NULL DEFAULT 'USD',
    "AccountStatus" VARCHAR(20) DEFAULT 'Active',
    "BranchID" VARCHAR(50) REFERENCES "Branch"("BranchID"),
    "RelationshipManager" VARCHAR(255)
);

CREATE TABLE "ScreeningResult" (
    "ScreeningID" SERIAL PRIMARY KEY,
    "CustomerID" VARCHAR(50) NOT NULL REFERENCES "Customer"("CustomerID"),
    "ScreeningType" VARCHAR(50),
    "ScreeningDate" DATE NOT NULL,
    "Result" VARCHAR(100),
    "MatchDetails" TEXT
);

CREATE TABLE "RiskAssessment" (
    "AssessmentID" SERIAL PRIMARY KEY,
    "CustomerID" VARCHAR(50) NOT NULL REFERENCES "Customer"("CustomerID"),
    "AssessmentDate" DATE NOT NULL,
    "OverallRiskScore" INT,
    "RiskCategory" VARCHAR(50),
    "RiskFactors" TEXT
);

-- ========= TRANSACTIONAL & ACTIVITY TABLES =========

CREATE TABLE "Nominee" (
    "NomineeID" SERIAL PRIMARY KEY,
    "AccountID" VARCHAR(50) NOT NULL REFERENCES "Account"("AccountID"),
    "NomineeName" VARCHAR(255) NOT NULL,
    "NomineeRelationship" VARCHAR(100)
);

CREATE TABLE "Transaction" (
    "TransactionID" VARCHAR(50) PRIMARY KEY,
    "OriginatingAccountID" VARCHAR(50) REFERENCES "Account"("AccountID"),
    "BeneficiaryAccountID" VARCHAR(100),
    "CounterpartyID" VARCHAR(50) REFERENCES "Counterparty"("CounterpartyID"),
    "Timestamp" TIMESTAMPTZ NOT NULL,
    "Amount" NUMERIC(19, 2) NOT NULL,
    "Currency" VARCHAR(10) NOT NULL,
    "TransactionType" VARCHAR(50),
    "Status" VARCHAR(20) DEFAULT 'Completed',
    "Narrative" TEXT
);

CREATE TABLE "Alert" (
    "AlertID" VARCHAR(50) PRIMARY KEY,
    "CustomerID" VARCHAR(50) NOT NULL REFERENCES "Customer"("CustomerID"),
    "AccountID" VARCHAR(50) REFERENCES "Account"("AccountID"),
    "TransactionID" VARCHAR(50) REFERENCES "Transaction"("TransactionID"),
    "RuleID" VARCHAR(50) REFERENCES "AlertRule"("RuleID"),
    "AlertTimestamp" TIMESTAMPTZ DEFAULT NOW(),
    "AlertStatus" VARCHAR(20) DEFAULT 'New' CHECK ("AlertStatus" IN ('New', 'Investigating', 'Closed')),
    "RiskScore" INT
);

CREATE TABLE "Case" (
    "CaseID" VARCHAR(50) PRIMARY KEY,
    "AlertID" VARCHAR(50) NOT NULL REFERENCES "Alert"("AlertID"),
    "AnalystID" VARCHAR(50) REFERENCES "Analyst"("AnalystID"),
    "CaseStatus" VARCHAR(30) NOT NULL CHECK ("CaseStatus" IN ('New', 'In-Progress', 'PendingReview', 'Closed')),
    "CreationDate" DATE DEFAULT CURRENT_DATE,
    "SAR_Number" VARCHAR(100)
);

CREATE TABLE "CaseActivity" (
    "ActivityID" SERIAL PRIMARY KEY,
    "CaseID" VARCHAR(50) NOT NULL REFERENCES "Case"("CaseID"),
    "AnalystID" VARCHAR(50) REFERENCES "Analyst"("AnalystID"),
    "ActionTimestamp" TIMESTAMPTZ DEFAULT NOW(),
    "ActionTaken" VARCHAR(255) NOT NULL,
    "Notes" TEXT
);

CREATE TABLE "AuditTrail" (
    "AuditID" SERIAL PRIMARY KEY,
    "AnalystID" VARCHAR(50) REFERENCES "Analyst"("AnalystID"),
    "BranchID" VARCHAR(50) REFERENCES "Branch"("BranchID"),
    "EntityID" VARCHAR(50) REFERENCES "EntityRegistry"("EntityID"),
    "ActionType" VARCHAR(50) NOT NULL,
    "ActionTimestamp" TIMESTAMPTZ DEFAULT NOW(),
    "AccessChannel" VARCHAR(50),
    "AccessLocation" VARCHAR(100),
    "Comments" TEXT,
    "IPAddress" VARCHAR(50),
    "DeviceInfo" TEXT,
    "SessionID" VARCHAR(100)
);
"""

def create_schema():
    """Connect to PostgreSQL and create the full schema."""
    conn = None
    try:
        print(f"Connecting to database '{DB_NAME}' on {DB_HOST}...")
        conn = psycopg2.connect(
            host=DB_HOST,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS
        )
        with conn.cursor() as cursor:
            print("Connected. Executing schema SQL...")
            cursor.execute(SCHEMA_SQL)
        conn.commit()
        print("✅ Schema created successfully.")
    except psycopg2.OperationalError as e:
        print("❌ Database connection failed.")
        print("Make sure PostgreSQL is running and credentials are correct.")
        print(f"Error: {e}")
    except Exception as e:
        print("❌ Error executing schema.")
        print(e)
    finally:
        if conn:
            conn.close()
            print("Connection closed.")

if __name__ == "__main__":
    create_schema()
