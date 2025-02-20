from contextlib import contextmanager

import mysql.connector
import pandas as pd
from abc import ABC, abstractmethod
from data_extraction.utils.log_config import setup_logger

# Configure logger for database_connections
logger = setup_logger('database_connections', 'database_connections.log')

def connect_to_db():
    """
    Establish a connection to the database.

    Returns:
        mysql.connector.connection: Database connection object.
    """
    try:
        logger.info("Connecting to the database")
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            database="football_performance_score_database"
        )
        logger.info("Successfully connected to the database")
        return connection
    except mysql.connector.Error as e:
        logger.error(f"Error connecting to the database: {e}")
        raise

@contextmanager
def get_db_cursor():
    """
    Context manager to get a database cursor.

    Yields:
        tuple: A tuple containing the cursor and connection.
    """
    connection = connect_to_db()
    cursor = connection.cursor(dictionary=True)
    try:
        yield cursor, connection
    except Exception as e:
        connection.rollback()
        logger.error(f"Database error: {e}")
    finally:
        cursor.close()
        connection.close()
        logger.info("Database connection closed")

