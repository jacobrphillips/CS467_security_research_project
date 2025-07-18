import psycopg2
import os

# Citation for the following jinja2 extension:
# Date: 14th July 2025
# Adapted from: Copilot inline suggestion

DATABASE_URL = os.environ.get('DATABASE_URL')

def get_connection():
    """
    Establish a connection to the PostgreSQL database using the DATABASE_URL environment variable.
    """
    try:
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except psycopg2.Error as e:
        print(f"Database connection error: {e}")
        raise
