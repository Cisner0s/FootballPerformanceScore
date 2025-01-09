import mysql.connector

from match_management.utils.log_config import setup_logger

# Configure logger for database_connections
logger = setup_logger('db_connection', 'db_connection.log')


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
