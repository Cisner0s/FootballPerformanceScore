from contextlib import contextmanager
import mysql.connector
from gk_rating_system.utils.log_config import setup_logger

# Configurar el logger para las conexiones a la base de datos
logger = setup_logger('database_connections', 'database_connections.log')

def connect_to_db():
    """
    Establece una conexión a la base de datos.

    Returns:
        mysql.connector.connection: Objeto de conexión a la base de datos.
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
    Context manager para obtener un cursor de base de datos.

    Yields:
        tuple: Una tupla que contiene el cursor y la conexión.
    """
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
