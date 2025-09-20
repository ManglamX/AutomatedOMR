"""
Script to set up PostgreSQL database and user for OMR system.
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def setup_postgres():
    """Set up PostgreSQL database and user."""
    try:
        # Connect to PostgreSQL as superuser
        # You'll need to enter the postgres password when prompted
        print("Connecting to PostgreSQL...")
        print("Please enter the postgres user password when prompted.")
        
        # Try different connection methods
        connection_strings = [
            "postgresql://postgres@localhost:5432/postgres",
            "postgresql://postgres@localhost:5432/postgres?password=",
        ]
        
        conn = None
        for conn_str in connection_strings:
            try:
                conn = psycopg2.connect(conn_str)
                break
            except Exception as e:
                print(f"Failed with {conn_str}: {e}")
                continue
        
        if not conn:
            print("Could not connect to PostgreSQL. Please check your installation.")
            return False
        
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Create database
        print("Creating database 'omr_db'...")
        cursor.execute("DROP DATABASE IF EXISTS omr_db;")
        cursor.execute("CREATE DATABASE omr_db;")
        
        # Create user
        print("Creating user 'omr_user'...")
        cursor.execute("DROP USER IF EXISTS omr_user;")
        cursor.execute("CREATE USER omr_user WITH PASSWORD 'Manglam@529';")
        
        # Grant privileges
        print("Granting privileges...")
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE omr_db TO omr_user;")
        
        # Connect to the new database to grant schema privileges
        cursor.close()
        conn.close()
        
        # Connect to the new database
        conn = psycopg2.connect("postgresql://omr_user:Manglam@529@localhost:5432/omr_db")
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Grant schema privileges
        cursor.execute("GRANT ALL ON SCHEMA public TO omr_user;")
        cursor.execute("GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO omr_user;")
        cursor.execute("GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO omr_user;")
        
        cursor.close()
        conn.close()
        
        print("PostgreSQL setup completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error setting up PostgreSQL: {e}")
        return False

if __name__ == "__main__":
    setup_postgres()
