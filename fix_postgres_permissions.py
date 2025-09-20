"""
Script to fix PostgreSQL permissions for the OMR system.
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def fix_permissions():
    """Fix PostgreSQL permissions for omr_user."""
    try:
        print("Connecting to PostgreSQL as postgres user...")
        password = input("Please enter the postgres user password: ")
        
        # Connect as postgres user
        conn = psycopg2.connect(
            host="localhost",
            port="5432",
            database="postgres",
            user="postgres",
            password=password
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Create database if it doesn't exist
        print("Creating database 'omr_db'...")
        cursor.execute("DROP DATABASE IF EXISTS omr_db;")
        cursor.execute("CREATE DATABASE omr_db;")
        
        # Create user if it doesn't exist
        print("Creating user 'omr_user'...")
        cursor.execute("DROP USER IF EXISTS omr_user;")
        cursor.execute("CREATE USER omr_user WITH PASSWORD 'Manglam529';")
        
        # Grant privileges
        print("Granting privileges...")
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE omr_db TO omr_user;")
        
        cursor.close()
        conn.close()
        
        # Connect to the new database as postgres to grant schema privileges
        print("Granting schema privileges...")
        conn = psycopg2.connect(
            host="localhost",
            port="5432",
            database="omr_db",
            user="postgres",
            password=password
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Grant schema privileges
        cursor.execute("GRANT ALL ON SCHEMA public TO omr_user;")
        cursor.execute("GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO omr_user;")
        cursor.execute("GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO omr_user;")
        cursor.execute("GRANT CREATE ON SCHEMA public TO omr_user;")
        
        cursor.close()
        conn.close()
        
        print("PostgreSQL permissions fixed successfully!")
        return True
        
    except Exception as e:
        print(f"Error fixing PostgreSQL permissions: {e}")
        return False

if __name__ == "__main__":
    fix_permissions()
