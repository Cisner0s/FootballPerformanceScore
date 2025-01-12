import mysql.connector
import pymysql
from PyQt5.QtCore import pyqtSignal, QThread

from match_management.utils.log_config import setup_logger

# Configure logger for database_connections
logger = setup_logger('db_connection', 'db_connection.log')

def connect_to_db():
    try:
        print("Intentando conectar a la base de datos en un hilo separado...")
        connection = pymysql.connect(
            host="localhost",
            user="root",
            database="football_performance_score_database"
        )
        print("Conexión a la base de datos establecida.")
        return connection
    except Exception as e:
        print(f"Error al conectar a la base de datos: {e}")
        raise e
'''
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
'''