from fastapi import FastAPI, HTTPException, Depends, Request
from contextlib import asynccontextmanager
from typing import List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import database
import models
from datetime import datetime, timedelta

# This 'lifespan' function manages the DB connection pool startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Code to run on startup:
    database.init_db_pool()
    yield
    # Code to run on shutdown:
    database.close_db_pool()

app = FastAPI(
    title="AML Simulator API (Enterprise)",
    description="A realistic API for the 17-table enterprise AML database.",
    version="2.0.0",
    lifespan=lifespan
)

# --- Dependency for getting a DB connection ---
def get_db_conn():
    conn = database.get_db_connection()
    try:
        yield conn
    finally:
        database.release_db_connection(conn)

# --- 1. Triage & Workflow Endpoints ---
@app.get("/api/v1/counterparty/{counterparty_id}", response_model=models.Counterparty)
async def get_counterparty_details(counterparty_id: str, conn: psycopg2.extensions.connection = Depends(get_db_conn)):
    """
    Fetches all details for a single external counterparty using its ID (CPXXX).
    Used by specialists (Sanctions, TBML) for jurisdiction and name screening checks.
    """
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            'SELECT * FROM "Counterparty" WHERE "CounterpartyID" = %s;',
            (counterparty_id,)
        )
        counterparty = cursor.fetchone()
    
    if not counterparty:
        raise HTTPException(status_code=404, detail="Counterparty not found")
    
    return counterparty

@app.get("/api/v1/alerts/new", response_model=List[models.Alert])
async def get_new_alerts(conn: psycopg2.extensions.connection = Depends(get_db_conn)):
    """
    Fetches all alerts from the Alert table.
    This is the AI's main 'to-do' list.
    """
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        # ** FIX from our previous bug **
        # This query now correctly JOINs Case to get the CaseID
        cursor.execute("""
            SELECT 
                a."AlertID", 
                c."CaseID",      -- Get CaseID from the Case table
                a."CustomerID", 
                a."AccountID", 
                a."RuleID", 
                a."AlertStatus", 
                a."RiskScore", 
                a."AlertTimestamp" 
            FROM "Alert" a
            JOIN "Case" c ON a."AlertID" = c."AlertID"  -- Join them on the AlertID
            ORDER BY a."RiskScore" DESC, a."AlertTimestamp" ASC;
        """)
        alerts = cursor.fetchall()
    return alerts

# --- 2. Investigation (Read-Only) Endpoints ---

@app.get("/api/v1/customer/{customer_id}", response_model=models.Customer360Response)
async def get_customer_360(
    customer_id: str, 
    request: Request,
    conn: psycopg2.extensions.connection = Depends(get_db_conn)
):
    """
    The 'Customer 360' endpoint.
    Runs a complex query to JOIN all related customer tables
    and returns a single, rich JSON object.
    """
    
    query = """
        WITH cust_addr AS (
            SELECT "CustomerID", json_agg(json_build_object(
                'AddressType', "AddressType", 'Address', "Address", 'City', "City", 'Country', "Country"
            )) AS addresses
            FROM "CustomerAddress" WHERE "CustomerID" = %s GROUP BY "CustomerID"
        ),
        cust_cont AS (
            SELECT "CustomerID", json_agg(json_build_object(
                'ContactType', "ContactType", 'ContactValue', "ContactValue"
            )) AS contacts
            FROM "CustomerContact" WHERE "CustomerID" = %s GROUP BY "CustomerID"
        ),
        cust_acct AS (
            SELECT "CustomerID", json_agg(json_build_object(
                'AccountID', "AccountID", 'AccountType', "AccountType", 
                'AccountBalance', "AccountBalance", 'AccountStatus', "AccountStatus"
            )) AS accounts
            FROM "Account" WHERE "CustomerID" = %s GROUP BY "CustomerID"
        ),
        cust_risk AS (
            SELECT "CustomerID", json_agg(json_build_object(
                'AssessmentDate', "AssessmentDate", 'OverallRiskScore', "OverallRiskScore",
                'RiskCategory', "RiskCategory", 'RiskFactors', "RiskFactors"
            )) AS risk_assessments
            FROM "RiskAssessment" WHERE "CustomerID" = %s GROUP BY "CustomerID"
        ),
        cust_screen AS (
            SELECT "CustomerID", json_agg(json_build_object(
                'ScreeningType', "ScreeningType", 'ScreeningDate', "ScreeningDate",
                'Result', "Result", 'MatchDetails', "MatchDetails"
            )) AS screening_results
            FROM "ScreeningResult" WHERE "CustomerID" = %s GROUP BY "CustomerID"
        )
        SELECT 
            c."CustomerID", c."FirstName", c."LastName", c."DOB", c."Occupation",
            c."AnnualIncome", c."SourceOfFund", c."KYCRating", c."KYCStatus",
            COALESCE(ca.addresses, '[]') AS addresses,
            COALESCE(cc.contacts, '[]') AS contacts,
            COALESCE(ac.accounts, '[]') AS accounts,
            COALESCE(cr.risk_assessments, '[]') AS risk_assessments,
            COALESCE(cs.screening_results, '[]') AS screening_results
        FROM "Customer" c
        LEFT JOIN cust_addr ca ON c."CustomerID" = ca."CustomerID"
        LEFT JOIN cust_cont cc ON c."CustomerID" = cc."CustomerID"
        LEFT JOIN cust_acct ac ON c."CustomerID" = ac."CustomerID"
        LEFT JOIN cust_risk cr ON c."CustomerID" = cr."CustomerID"
        LEFT JOIN cust_screen cs ON c."CustomerID" = cs."CustomerID"
        WHERE c."CustomerID" = %s;
    """
    
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        try:
            cursor.execute(query, (customer_id, customer_id, customer_id, customer_id, customer_id, customer_id))
            profile = cursor.fetchone()
            
            if not profile:
                raise HTTPException(status_code=404, detail="Customer not found")
            
            # --- Audit Log ---
            database.log_audit_action(
                conn, 
                analyst_id="A003", # Hardcode AI as the analyst
                entity_id=customer_id,
                action_type="View Customer 360",
                comments=f"AI accessed 360 profile for customer {customer_id}",
                ip_address=request.client.host
            )
            conn.commit()
            
            return profile
        except Exception as e:
            conn.rollback()
            raise HTTPException(status_code=500, detail=f"Database query error: {e}")


@app.get("/api/v1/case/{case_id}/activity", response_model=List[models.CaseActivity])
async def get_case_activity(case_id: str, conn: psycopg2.extensions.connection = Depends(get_db_conn)):
    """Fetches the full investigation log (the 'notebook') for a case."""
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            'SELECT * FROM "CaseActivity" WHERE "CaseID" = %s ORDER BY "ActionTimestamp" ASC;',
            (case_id,)
        )
        activity = cursor.fetchall()
    return activity

@app.get("/api/v1/account/{account_id}/transactions", response_model=List[models.Transaction])
async def get_account_transactions(
    account_id: str, 
    days: int = 90, 
    conn: psycopg2.extensions.connection = Depends(get_db_conn)
):
    """Fetches the transaction history for a specific account for the last N days."""
    start_date = datetime.now() - timedelta(days=days)
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            'SELECT "TransactionID", "OriginatingAccountID", "BeneficiaryAccountID", "CounterpartyID", "Timestamp", "Amount", "Currency", "TransactionType", "Narrative" FROM "Transaction" WHERE ("OriginatingAccountID" = %s OR "BeneficiaryAccountID" = %s) AND "Timestamp" >= %s ORDER BY "Timestamp" DESC;',
            (account_id, account_id, start_date)
        )
        txns = cursor.fetchall()
    return txns

@app.get("/api/v1/rule/{rule_id}", response_model=models.AlertRule)
async def get_rule_details(rule_id: str, conn: psycopg2.extensions.connection = Depends(get_db_conn)):
    """Gets the details for the rule that was broken (e.g., 'R001')."""
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute('SELECT * FROM "AlertRule" WHERE "RuleID" = %s;', (rule_id,))
        rule = cursor.fetchone()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    return rule

# --- 3. Action (Write) Endpoints ---

@app.post("/api/v1/case/{case_id}/activity", response_model=models.CaseActivity)
async def add_case_activity(
    case_id: str, 
    payload: models.CaseActivityCreate, 
    request: Request,
    conn: psycopg2.extensions.connection = Depends(get_db_conn)
):
    """Allows the AI to add a new note to the investigation log."""
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            # 1. Insert the new activity
            cursor.execute(
                """INSERT INTO "CaseActivity" ("CaseID", "AnalystID", "ActionTaken", "Notes") 
                   VALUES (%s, %s, %s, %s) RETURNING *;""",
                (case_id, payload.analyst_id, payload.action_taken, payload.notes)
            )
            new_activity = cursor.fetchone()
            
            # 2. Log this action to the AuditTrail
            database.log_audit_action(
                conn,
                analyst_id=payload.analyst_id,
                entity_id=case_id,
                action_type=payload.action_taken,
                comments=f"AI added note: {payload.notes[:50]}...",
                ip_address=request.client.host
            )
            
            # 3. Commit the transaction
            conn.commit()
            return new_activity
            
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database transaction failed: {e}")


@app.put("/api/v1/case/{case_id}/status", response_model=models.Case)
async def update_case_status(
    case_id: str, 
    payload: models.CaseStatusUpdate,
    request: Request,
    conn: psycopg2.extensions.connection = Depends(get_db_conn)
):
    """Allows the AI to close or escalate a case."""
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            # 1. Update the Case table
            cursor.execute(
                """UPDATE "Case" SET "CaseStatus" = %s, "AnalystID" = %s, "resolution_summary" = %s, "closed_at" = NOW()
                   WHERE "CaseID" = %s RETURNING *;""",
                (payload.status, payload.analyst_id, payload.resolution_summary, case_id)
            )
            updated_case = cursor.fetchone()
            if not updated_case:
                raise HTTPException(status_code=404, detail="Case not found")
            
            # 2. Update the corresponding Alert's status to 'Closed'
            cursor.execute(
                """UPDATE "Alert" SET "AlertStatus" = 'Closed' 
                   WHERE "AlertID" = %s;""",
                (updated_case["AlertID"],)
            )
            
            # 3. Add the final resolution note to the CaseActivity log
            cursor.execute(
                """INSERT INTO "CaseActivity" ("CaseID", "AnalystID", "ActionTaken", "Notes") 
                   VALUES (%s, %s, %s, %s);""",
                (case_id, payload.analyst_id, payload.status, payload.resolution_summary)
            )
            
            # 4. Log this action to the AuditTrail
            database.log_audit_action(
                conn,
                analyst_id=payload.analyst_id,
                entity_id=case_id,
                action_type=f"Case Status Update: {payload.status}",
                comments=payload.resolution_summary,
                ip_address=request.client.host
            )
            
            # 5. Commit the transaction
            conn.commit()
            return updated_case
            
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database transaction failed: {e}")
    

@app.get("/api/v1/case/{case_id}/details", response_model=models.Alert)
async def get_case_details(case_id: str, conn: psycopg2.extensions.connection = Depends(get_db_conn)):
    """
    Gets the core alert details for a single case,
    including the CustomerID and RuleID.
    """
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("""
            SELECT 
                a."AlertID", 
                c."CaseID",
                a."CustomerID", 
                a."AccountID", 
                a."RuleID", 
                a."AlertStatus", 
                a."RiskScore", 
                a."AlertTimestamp" 
            FROM "Alert" a
            JOIN "Case" c ON a."AlertID" = c."AlertID"
            WHERE c."CaseID" = %s;
        """, (case_id,))
        alert_data = cursor.fetchone()
    
    if not alert_data:
        raise HTTPException(status_code=404, detail="Case not found")
    
    return alert_data