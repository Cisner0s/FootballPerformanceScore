from PyQt5.QtCore import QThread, pyqtSignal
import pymysql

class DatabaseConnectionThread(QThread):
    connection_ready = pyqtSignal(object)
    error_occurred = pyqtSignal(str)

    def run(self):
        try:
            connection = pymysql.connect(
                host="localhost",
                user="root",
                database="football_performance_score_database"
            )
            self.connection_ready.emit(connection)
        except Exception as e:
            self.error_occurred.emit(str(e))