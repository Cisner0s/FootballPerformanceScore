from contextlib import contextmanager
import mysql.connector
from gk_rating_system.utils.log_config import setup_logger
import os
import mysql.connector
from mysql.connector import pooling
from contextlib import contextmanager
# Configurar el logger para las conexiones a la base de datos
logger = setup_logger('database_connections', 'database_connections.log')

# Load DB configuration from environment or fallback to default values
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "football_performance_score_database"),
}

# Initialize a global connection pool
try:
    logger.info("Initializing MySQL connection pool...")
    connection_pool = pooling.MySQLConnectionPool(
        pool_name="field_player_pool",
        pool_size=10,
        pool_reset_session=True,
        **DB_CONFIG
    )
    logger.info("Connection pool successfully initialized.")
except Exception as e:
    logger.error(f"Failed to initialize connection pool: {e}")
    raise

@contextmanager
def get_db_cursor():
    connection = None
    cursor = None
    try:
        logger.debug("Acquiring connection from pool...")
        connection = connection_pool.get_connection()
        cursor = connection.cursor(dictionary=True)
        logger.debug("Connection and cursor acquired successfully.")
        yield cursor, connection
        connection.commit()
        logger.debug("Transaction committed.")
    except Exception as e:
        if connection:
            connection.rollback()
            logger.warning("Transaction rolled back due to exception.")
        logger.error(f"Database operation failed: {e}")
        raise
    finally:
        if cursor:
            cursor.close()
            logger.debug("Cursor closed.")
        if connection:
            connection.close()
            logger.debug("Connection returned to pool.")
"""
def connect_to_db():
    """"""
    Establece una conexión a la base de datos.

    Returns:
        mysql.connector.connection: Objeto de conexión a la base de datos.
    """"""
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
    """"""
    Context manager para obtener un cursor de base de datos.

    Yields:
        tuple: Una tupla que contiene el cursor y la conexión.
    """"""
    connection = connect_to_db()
    cursor = connection.cursor(dictionary=True)
    try:
        yield cursor, connection
        connection.commit()
    except Exception as e:
        connection.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        cursor.close()
        connection.close()
        logger.info("Database connection closed")
"""