from PyQt5.QtWidgets import QMainWindow, QVBoxLayout, QLabel, QComboBox, QListWidget, QPushButton, QWidget, QMessageBox, \
    QListWidgetItem
from PyQt5.QtCore import Qt

from database_thread import DatabaseConnectionThread
from dialogs.filter_dialog import FilterDialog
from dialogs.player_stats_dialog import PlayerStatsDialog
from match_management.utils.ui_utils import apply_dark_theme
from match_management.services.team_match_service import TeamMatchService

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
        layout.addWidget(self.league_dropdown)

        self.select_league_button = QPushButton("Seleccionar Liga")
        self.select_league_button.clicked.connect(self.load_teams_for_selected_league)
        layout.addWidget(self.select_league_button)

        self.team_label = QLabel("Selecciona un Equipo:")
        self.team_label.setAlignment(Qt.AlignCenter)
        self.team_label.setVisible(False)
        layout.addWidget(self.team_label)

        self.team_list = QListWidget()
        self.team_list.setVisible(False)
        self.team_list.itemClicked.connect(self.load_matches_for_selected_team)
        layout.addWidget(self.team_list)

        self.match_label = QLabel("Selecciona un Partido:")
        self.match_label.setAlignment(Qt.AlignCenter)
        self.match_label.setVisible(False)
        layout.addWidget(self.match_label)

        self.match_list = QListWidget()
        self.match_list.setVisible(False)
        self.match_list.itemClicked.connect(self.handle_match_selection)
        layout.addWidget(self.match_list)

        self.show_stats_button = QPushButton("Mostrar Estadísticas")
        self.show_stats_button.setVisible(False)
        self.show_stats_button.clicked.connect(self.show_player_stats)
        layout.addWidget(self.show_stats_button)

        central_widget = QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        apply_dark_theme(self)
        self.initialize_connection()
        self.selected_match_id = None

    def initialize_connection(self):
        self.db_thread = DatabaseConnectionThread()
        self.db_thread.connection_ready.connect(self.on_connection_ready)
        self.db_thread.error_occurred.connect(self.on_connection_error)
        self.db_thread.start()

    def on_connection_ready(self, connection):
        self.connection = connection
        self.team_match_service = TeamMatchService(connection=self.connection)
        self.load_leagues()

    def on_connection_error(self, error):
        QMessageBox.critical(self, "Error", f"No se pudo conectar a la base de datos: {error}")

    def load_leagues(self):
        try:
            leagues = self.team_match_service.get_leagues()
            for league in leagues:
                self.league_dropdown.addItem(f"{league['name']} ({league['country']})", league['id'])
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar las ligas: {e}")

    def load_teams_for_selected_league(self):
        index = self.league_dropdown.currentIndex()
        if index == 0:
            QMessageBox.warning(self, "Advertencia", "Por favor selecciona una liga.")
            return

        league_id = self.league_dropdown.itemData(index)
        try:
            teams = self.team_match_service.get_teams(league_id)
            self.team_list.clear()
            for team in teams:
                self.team_list.addItem(team)
            self.team_label.setVisible(True)
            self.team_list.setVisible(True)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los equipos: {e}")

    def load_matches_for_selected_team(self, item):
        team_name = item.text()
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
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los partidos: {e}")

    def handle_match_selection(self, item):
        self.selected_match_id = item.data(32)
        self.show_stats_button.setVisible(True)

    def show_player_stats(self):
        if not self.selected_match_id:
            QMessageBox.warning(self, "Advertencia", "No se ha seleccionado un partido.")
            return

        try:
            dataframe = self.team_match_service.consolidate_all_match_data(self.selected_match_id)
            dialog = PlayerStatsDialog(dataframe)
            dialog.exec_()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron obtener las estadísticas: {e}")

if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    app = QApplication([])
    window = MainWindow()
    window.show()
    app.exec()
