from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QComboBox, QLineEdit, QPushButton, QMessageBox
from PyQt5.QtCore import Qt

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