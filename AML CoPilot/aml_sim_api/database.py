import os
import psycopg2
from psycopg2.pool import SimpleConnectionPool
from dotenv import load_dotenv

# Load environment variables from the .env file in the project root
load_dotenv()

# Define the global connection pool variable
db_pool = None

def init_db_pool():
    """
    Initializes the PostgreSQL connection pool.
    Called once when the FastAPI app starts.
    """
    global db_pool
    try:
        print("Initializing database connection pool...")
        db_pool = SimpleConnectionPool(
            minconn=1,
            maxconn=10,  # Max 10 concurrent connections
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS")
        )
        # Test the connection
        conn = db_pool.getconn()
        print("Database connection pool initialized successfully.")
        db_pool.putconn(conn)
    except psycopg2.OperationalError as e:
        print(f"FATAL: Could not connect to PostgreSQL. Is the server running?")
        print(f"Error: {e}")
        exit()

def close_db_pool():
    """
    Closes all connections in the pool.
    Called once when the FastAPI app shuts down.
    """
    global db_pool
    if db_pool:
        db_pool.closeall()
        print("Database connection pool closed.")

def get_db_connection():
    """
    Checks out a connection from the pool for a request.
    """
    global db_pool
    if db_pool is None:
        raise Exception("Database pool is not initialized. Call init_db_pool() first.")
    return db_pool.getconn()

def release_db_connection(conn):
    """
    Returns a connection to the pool after a request is done.
    """
    global db_pool
    db_pool.putconn(conn)

def log_audit_action(conn, analyst_id: str, entity_id: str, action_type: str, comments: str, ip_address: str = "127.0.0.1"):
    """
    Writes a new entry to the AuditTrail table.
    This is called by our API endpoints.
    """
    
    # Get the EntityID from the EntityRegistry
    entity_map = {
        "Case": "ENT-010",
        "Customer": "ENT-001"
        # Add more mappings here as needed
    }
    
    # A simple way to guess the entity type
    entity_type_id = entity_map.get("Case") if "CASE" in entity_id else entity_map.get("Customer")
    
    audit_query = """
        INSERT INTO "AuditTrail"
        ("AnalystID", "EntityID", "ActionType", "ActionTimestamp", "Comments", "IPAddress")
        VALUES (%s, %s, %s, NOW(), %s, %s);
    """
    
    try:
        with conn.cursor() as cursor:
            cursor.execute(audit_query, (analyst_id, entity_type_id, action_type, comments, ip_address))
        # Note: We don't commit here. The commit happens in the main endpoint
        # to ensure the audit log is part of the main transaction.
    except Exception as e:
        print(f"Failed to write to AuditTrail: {e}")
        # We don't re-raise the exception, as logging failing
        # should not fail the main API request.