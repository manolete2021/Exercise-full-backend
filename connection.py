# Import database connection settings and psycopg2
import psycopg2 # library to connect to the database
from config import db_config

def get_connected():
    """
    Establishes connection to PostgreSQL database using psycopg2
    
    Returns:
        conn: Connection object if successful, None if it fails
    """
    if not db_config["password"]:
        raise ValueError("Error: password is required to connect to the database")
    
    try:
        conn = psycopg2.connect(
            host=db_config["host"],
            port=db_config["port"],
            user=db_config["user"],
            password=db_config["password"],
            database=db_config["database"]
        )
        print("Database connection successful")
        return conn

    except psycopg2.Error as e:
        print(f"Error connecting to database: {e}")
        return None

get_connected()