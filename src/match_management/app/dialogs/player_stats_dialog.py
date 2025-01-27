from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QFileDialog, QMessageBox, QInputDialog
from PyQt5.QtCore import Qt
from .filter_dialog import FilterDialog
import pandas as pd

class PlayerStatsDialog(QDialog):
    def __init__(self, dataframe):
        super().__init__()
        self.setWindowTitle("Estadísticas de Jugadores")
        self.setGeometry(150, 150, 800, 600)
        self.setWindowFlags(self.windowFlags() | Qt.WindowContextHelpButtonHint)  # Asegurar que el botón de ayuda esté habilitado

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

        self.filtered_data = dataframe

        self.export_button = QPushButton("Exportar")
        layout.addWidget(self.export_button)
        self.export_button.clicked.connect(self.export_data)

        self.sort_button = QPushButton("Ordenar por Columna")
        layout.addWidget(self.sort_button)
        self.sort_button.clicked.connect(self.show_sort_dialog)

        self.setLayout(layout)

    def export_data(self):
        try:
            if self.filtered_data is None or self.filtered_data.empty:
                QMessageBox.warning(self, "Sin datos", "No hay datos disponibles para exportar.")
                return

            # Seleccionar formato de exportación
            options = ["CSV", "Excel"]
            format_choice, ok = QInputDialog.getItem(self, "Seleccionar formato", "Seleccione el formato de exportación:", options, editable=False)

            if not ok or not format_choice:
                return

            file_filter = "Excel Files (*.xlsx)" if format_choice == "Excel" else "CSV Files (*.csv)"
            file_path, _ = QFileDialog.getSaveFileName(self, "Guardar archivo", "", file_filter)

            if not file_path:
                return

            if format_choice == "CSV":
                if not file_path.endswith('.csv'):
                    file_path += '.csv'
                self.filtered_data.to_csv(file_path, index=False)
            else:  # Excel
                if not file_path.endswith('.xlsx'):
                    file_path += '.xlsx'
                self.filtered_data.to_excel(file_path, index=False, engine='openpyxl')

            QMessageBox.information(self, "Éxito", f"Datos exportados correctamente a {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error al exportar los datos: {str(e)}")

    def show_sort_dialog(self):
        column_count = self.table.columnCount()
        column_names = [self.table.horizontalHeaderItem(i).text() for i in range(column_count)]

        column_name, ok = QInputDialog.getItem(self, "Seleccionar Columna",
                                               "Seleccione la columna para ordenar:",
                                               column_names, editable=False)
        if ok and column_name:
            column_index = column_names.index(column_name)
            self.sort_table(column_index)

    def sort_table(self, column_index):
        try:
            self.table.sortItems(column_index, Qt.AscendingOrder)
            QMessageBox.information(self, "Ordenado", f"Datos ordenados por la columna {column_index + 1}.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error al ordenar los datos: {e}")

    def open_filter_dialog(self, dataframe):
        try:
            dialog = FilterDialog(dataframe)
            if dialog.exec_() == QDialog.Accepted:
                self.filtered_data = dialog.filtered_data
                self.update_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error al abrir el cuadro de diálogo: {e}")

    def update_table(self):
        try:
            if self.filtered_data is None or self.filtered_data.empty:
                QMessageBox.warning(self, "Sin datos", "No hay datos disponibles para mostrar en la tabla.")
                return

            self.filtered_data.reset_index(drop=True, inplace=True)

            self.table.setRowCount(0)

            column_headers = self.filtered_data.columns.tolist()
            self.table.setColumnCount(len(column_headers))
            self.table.setHorizontalHeaderLabels(column_headers)

            for i, row in self.filtered_data.iterrows():
                self.table.insertRow(i)
                for j, value in enumerate(row):
                    item = QTableWidgetItem(str(value))
                    self.table.setItem(i, j, item)

            self.table.resizeColumnsToContents()
            self.table.resizeRowsToContents()
            self.table.repaint()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error al actualizar la tabla: {e}")