from PyQt5.QtGui import QPalette, QColor
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QLabel, QComboBox, QListWidget, QMessageBox, QWidget, QPushButton,
    QDialog, QListWidgetItem, QTableWidget, QTableWidgetItem, QLineEdit, QFileDialog, QInputDialog
)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
import pymysql

from match_management.services.team_match_service import TeamMatchService

class DatabaseConnectionThread(QThread):
    connection_ready = pyqtSignal(object)
    error_occurred = pyqtSignal(str)

    def run(self):
        try:
            print("Intentando conectar a la base de datos en un hilo separado...")
            connection = pymysql.connect(
                host="localhost",
                user="root",
                database="football_performance_score_database"
            )
            print("Conexión a la base de datos establecida en el hilo.")
            self.connection_ready.emit(connection)
        except Exception as e:
            print(f"Error al conectar a la base de datos: {e}")
            self.error_occurred.emit(str(e))

class FilterDialog(QDialog):
    def __init__(self, dataframe):
        super().__init__()
        self.setWindowTitle("Filtrar Estadísticas de Jugadores")
        self.setGeometry(200, 200, 400, 300)
        layout = QVBoxLayout()

        self.filter_choice_label = QLabel("¿Deseas filtrar por un jugador específico?")
        self.filter_choice_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.filter_choice_label)

        self.filter_choice_box = QComboBox()
        self.filter_choice_box.addItems(["No", "Sí"])
        layout.addWidget(self.filter_choice_box)

        self.search_option_label = QLabel("Selecciona una opción de búsqueda:")
        self.search_option_label.setAlignment(Qt.AlignCenter)
        self.search_option_label.setVisible(False)
        layout.addWidget(self.search_option_label)

        self.search_option_box = QComboBox()
        self.search_option_box.addItems(["Por Nombre", "Por Posición"])
        self.search_option_box.setVisible(False)
        layout.addWidget(self.search_option_box)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Ingresa el nombre o posición")
        self.search_input.setVisible(False)
        layout.addWidget(self.search_input)

        self.filter_button = QPushButton("Filtrar")
        layout.addWidget(self.filter_button)

        self.filter_button.clicked.connect(lambda: self.apply_filter(dataframe))
        self.filter_choice_box.currentIndexChanged.connect(self.update_search_options)

        self.filtered_data = None
        self.setLayout(layout)

    def update_search_options(self):
        if self.filter_choice_box.currentText() == "Sí":
            self.search_option_label.setVisible(True)
            self.search_option_box.setVisible(True)
            self.search_input.setVisible(True)
        else:
            self.search_option_label.setVisible(False)
            self.search_option_box.setVisible(False)
            self.search_input.setVisible(False)

    def apply_filter(self, dataframe):
        try:
            if self.filter_choice_box.currentText() == "No":
                self.filtered_data = dataframe
            else:
                option = self.search_option_box.currentText()
                query = self.search_input.text().strip()

                if option == "Por Nombre":
                    if 'first_name' in dataframe.columns and 'last_name' in dataframe.columns:
                        dataframe['first_name'] = dataframe['first_name'].fillna("")
                        dataframe['last_name'] = dataframe['last_name'].fillna("")
                        self.filtered_data = dataframe[
                            dataframe['first_name'].str.contains(query, case=False, na=False) |
                            dataframe['last_name'].str.contains(query, case=False, na=False)
                        ]
                        print(self.filtered_data)
                    else:
                        QMessageBox.warning(self, "Error", "Las columnas de nombres no están disponibles en los datos.")
                        return
                elif option == "Por Posición":
                    if 'played_positions_abbreviation' in dataframe.columns:
                        self.filtered_data = dataframe[
                            dataframe['played_positions_abbreviation'].str.strip().str.lower() == query.strip().lower()
                        ]
                    else:
                        QMessageBox.warning(self, "Error", "La columna de posiciones no está disponible en los datos.")
                        return

            if self.filtered_data is not None and not self.filtered_data.empty:
                QMessageBox.information(self, "Éxito", "Filtrado completado correctamente.")
            else:
                QMessageBox.warning(self, "Sin resultados", "No se encontraron datos que coincidan con los filtros.")

            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error durante el filtrado: {e}")

class PlayerStatsDialog(QDialog):
    def __init__(self, dataframe):
        super().__init__()
        self.setWindowTitle("Estadísticas de Jugadores")
        self.setGeometry(150, 150, 800, 600)
        layout = QVBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(len(dataframe.columns))
        self.table.setRowCount(len(dataframe))
        self.table.setHorizontalHeaderLabels(dataframe.columns)

        for i, row in dataframe.iterrows():
            for j, value in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(str(value)))

        layout.addWidget(self.table)

        self.filter_button = QPushButton("Filtrar Estadísticas")
        layout.addWidget(self.filter_button)
        self.filter_button.clicked.connect(lambda: self.open_filter_dialog(dataframe))

        # Inicializar filtered_data con el DataFrame original
        self.filtered_data = dataframe

        # Botón para exportar a Excel
        self.export_button = QPushButton("Exportar a CSV")
        layout.addWidget(self.export_button)
        self.export_button.clicked.connect(self.export_to_csv)

        # Botón para ordenar por columna
        self.sort_button = QPushButton("Ordenar por Columna")
        layout.addWidget(self.sort_button)
        self.sort_button.clicked.connect(self.show_sort_dialog)

        self.setLayout(layout)

    def export_to_csv(self):
        try:
            if self.filtered_data is None or self.filtered_data.empty:
                QMessageBox.warning(self, "Sin datos", "No hay datos disponibles para exportar.")
                return

            file_path, _ = QFileDialog.getSaveFileName(self, "Guardar archivo", "", "CSV Files (*.csv)")
            if not file_path:
                return

            if not file_path.endswith('.csv'):
                file_path += '.csv'

            # Guardar el archivo CSV
            self.filtered_data.to_csv(file_path, index=False)
            QMessageBox.information(self, "Éxito", f"Datos exportados correctamente a {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error al exportar los datos: {str(e)}")

    def show_sort_dialog(self):
        # Obtener nombres de columnas
        column_count = self.table.columnCount()
        column_names = [self.table.horizontalHeaderItem(i).text() for i in range(column_count)]

        # Mostrar cuadro de diálogo para seleccionar columna
        column_name, ok = QInputDialog.getItem(self, "Seleccionar Columna",
                                               "Seleccione la columna para ordenar:",
                                               column_names, editable=False)
        if ok and column_name:
            column_index = column_names.index(column_name)
            self.sort_table(column_index)

    def sort_table(self, column_index):
        try:
            self.table.sortItems(column_index, Qt.AscendingOrder)  # Orden ascendente
            QMessageBox.information(self, "Ordenado", f"Datos ordenados por la columna {column_index + 1}.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error al ordenar los datos: {e}")

    def open_filter_dialog(self, dataframe):
        try:
            dialog = FilterDialog(dataframe)
            if dialog.exec_() == QDialog.Accepted:
                self.filtered_data = dialog.filtered_data  # Actualiza los datos filtrados
                self.update_table()  # Actualiza la tabla con los datos más recientes
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error al abrir el cuadro de diálogo: {e}")

    def update_table(self):
        try:
            if self.filtered_data is None or self.filtered_data.empty:
                QMessageBox.warning(self, "Sin datos", "No hay datos disponibles para mostrar en la tabla.")
                return

            # Resetea el índice del DataFrame para evitar problemas con índices no consecutivos
            self.filtered_data.reset_index(drop=True, inplace=True)

            # Limpia las filas existentes, pero conserva los encabezados
            self.table.setRowCount(0)

            # Configura columnas y encabezados
            column_headers = self.filtered_data.columns.tolist()
            self.table.setColumnCount(len(column_headers))
            self.table.setHorizontalHeaderLabels(column_headers)

            # Inserta filas de datos
            for i, row in self.filtered_data.iterrows():
                self.table.insertRow(i)
                for j, value in enumerate(row):
                    item = QTableWidgetItem(str(value))
                    self.table.setItem(i, j, item)

            # Ajusta tamaños de las celdas para asegurarse de que sean visibles
            self.table.resizeColumnsToContents()
            self.table.resizeRowsToContents()

            # Forzar redibujado de la tabla
            self.table.repaint()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error al actualizar la tabla: {e}")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Football Performance App")
        self.setGeometry(100, 100, 800, 600)

        self.connection = None
        self.team_match_service = None

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        self.title_label = QLabel("Football Performance Score App")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("font-size: 24px; color: white;")
        layout.addWidget(self.title_label)

        self.league_label = QLabel("Selecciona una Liga:")
        self.league_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.league_label)

        self.league_dropdown = QComboBox()
        self.league_dropdown.addItem("Seleccionar Liga...")
        self.league_dropdown.setStyleSheet(
            "border: 1px solid #555555; border-radius: 4px; padding: 4px; background-color: #1e1e1e; color: #ffffff;"
        )
        layout.addWidget(self.league_dropdown)

        self.select_league_button = QPushButton("Seleccionar Liga")
        self.select_league_button.setStyleSheet(
            "background-color: #3a3a3a; color: #ffffff; border: 1px solid #555555; border-radius: 4px; padding: 5px 10px;"
        )
        self.select_league_button.clicked.connect(self.load_teams_for_selected_league)
        layout.addWidget(self.select_league_button)

        self.team_label = QLabel("Selecciona un Equipo:")
        self.team_label.setAlignment(Qt.AlignCenter)
        self.team_label.setVisible(False)
        layout.addWidget(self.team_label)

        self.team_list = QListWidget()
        self.team_list.setStyleSheet(
            "background-color: #2b2b2b; color: #ffffff; border: 1px solid #555555; font-family: Segoe UI, Arial, sans-serif;"
        )
        self.team_list.setVisible(False)
        self.team_list.itemClicked.connect(self.load_matches_for_selected_team)
        layout.addWidget(self.team_list)

        self.match_label = QLabel("Selecciona un Partido:")
        self.match_label.setAlignment(Qt.AlignCenter)
        self.match_label.setVisible(False)
        layout.addWidget(self.match_label)

        self.match_list = QListWidget()
        self.match_list.setStyleSheet(
            "background-color: #2b2b2b; color: #ffffff; border: 1px solid #555555; font-family: Segoe UI, Arial, sans-serif;"
        )
        self.match_list.setVisible(False)
        self.match_list.itemClicked.connect(self.handle_match_selection)
        layout.addWidget(self.match_list)

        self.show_stats_button = QPushButton("Mostrar Estadísticas")
        self.show_stats_button.setStyleSheet(
            "background-color: #3a3a3a; color: #ffffff; border: 1px solid #555555; border-radius: 4px; padding: 5px 10px;"
        )
        self.show_stats_button.setVisible(False)
        self.show_stats_button.clicked.connect(self.show_player_stats)
        layout.addWidget(self.show_stats_button)

        central_widget = QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        self.apply_dark_theme()
        self.initialize_connection()
        self.selected_match_id = None

    def apply_dark_theme(self):
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(53, 53, 53))
        palette.setColor(QPalette.WindowText, QColor(255, 255, 255))
        palette.setColor(QPalette.Base, QColor(42, 42, 42))
        palette.setColor(QPalette.AlternateBase, QColor(66, 66, 66))
        palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 255))
        palette.setColor(QPalette.ToolTipText, QColor(255, 255, 255))
        palette.setColor(QPalette.Text, QColor(255, 255, 255))
        palette.setColor(QPalette.Button, QColor(53, 53, 53))
        palette.setColor(QPalette.ButtonText, QColor(255, 255, 255))
        palette.setColor(QPalette.BrightText, QColor(255, 0, 0))

        self.setPalette(palette)

        # Almacena el ID del partido seleccionado

    def initialize_connection(self):
        """Inicia el hilo para conectar con la base de datos."""
        self.db_thread = DatabaseConnectionThread()
        self.db_thread.connection_ready.connect(self.on_connection_ready)
        self.db_thread.error_occurred.connect(self.on_connection_error)
        self.db_thread.start()

    def on_connection_ready(self, connection):
        """Se llama cuando la conexión está lista."""
        print("Conexión establecida correctamente.")
        self.connection = connection  # Guarda la conexión establecida
        self.team_match_service = TeamMatchService(connection=self.connection)  # Crea el servicio con la conexión
        self.load_leagues()  # Carga las ligas después de establecer la conexión

    def on_connection_error(self, error):
        """Maneja errores en la conexión."""
        print(f"Error al conectar con la base de datos: {error}")
        QMessageBox.critical(self, "Error", f"No se pudo conectar a la base de datos: {error}")

    def load_leagues(self):
        try:
            print("Cargando ligas desde la base de datos...")
            leagues = self.team_match_service.get_leagues()
            for league in leagues:
                self.league_dropdown.addItem(f"{league['name']} ({league['country']})", league['id'])
        except Exception as e:
            print(f"Error al cargar ligas: {e}")
            QMessageBox.critical(self, "Error", f"No se pudieron cargar las ligas: {e}")

    def load_teams_for_selected_league(self):
        index = self.league_dropdown.currentIndex()
        if index == 0:  # Si no se seleccionó una liga válida
            QMessageBox.warning(self, "Advertencia", "Por favor selecciona una liga.")
            return

        league_id = self.league_dropdown.itemData(index)
        print(f"Cargando equipos para la liga seleccionada: {league_id}")
        try:
            teams = self.team_match_service.get_teams(league_id)
            self.team_list.clear()
            for team in teams:
                self.team_list.addItem(team)
            self.team_label.setVisible(True)
            self.team_list.setVisible(True)
        except Exception as e:
            print(f"Error al cargar equipos: {e}")
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los equipos: {e}")

    def load_matches_for_selected_team(self, item):
        team_name = item.text()
        print(f"Equipo seleccionado: {team_name}")
        try:
            matches = self.team_match_service.get_matches_by_team(team_name)
            self.match_list.clear()
            for match in matches:
                item = QListWidgetItem(match["formatted"])
                item.setData(32, match["match_id"])
                self.match_list.addItem(item)
            self.match_label.setVisible(True)
            self.match_list.setVisible(True)
        except Exception as e:
            print(f"Error al cargar partidos: {e}")
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los partidos: {e}")

    def handle_match_selection(self, item):
        match_id = item.data(32)
        self.selected_match_id = match_id  # Guardar el ID del partido seleccionado
        self.show_stats_button.setVisible(True)  # Hacer visible el botón para mostrar estadísticas

    def show_player_stats(self):
        if not self.selected_match_id:
            QMessageBox.warning(self, "Advertencia", "No se ha seleccionado un partido.")
            return

        try:
            print(f"Obteniendo estadísticas de jugadores para el partido ID: {self.selected_match_id}")
            dataframe = self.team_match_service.consolidate_all_match_data(self.selected_match_id)
            print("Estadísticas obtenidas:", dataframe)

            dialog = PlayerStatsDialog(dataframe)
            dialog.exec_()
        except Exception as e:
            print(f"Error al obtener estadísticas de jugadores: {e}")
            QMessageBox.critical(self, "Error", f"No se pudieron obtener las estadísticas: {e}")

if __name__ == "__main__":
    print("Iniciando la aplicación...")
    app = QApplication([])
    window = MainWindow()
    window.show()
    print("Ventana principal mostrada.")
    app.exec()
    print("Aplicación finalizada.")