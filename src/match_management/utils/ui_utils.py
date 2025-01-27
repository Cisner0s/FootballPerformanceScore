from PyQt5.QtGui import QPalette, QColor

def apply_dark_theme(window):
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(53, 53, 53))
    palette.setColor(QPalette.WindowText, QColor(255, 255, 255))
    palette.setColor(QPalette.Base, QColor(42, 42, 42))
    palette.setColor(QPalette.AlternateBase, QColor(66, 66, 66))
    palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 255))
    palette.setColor(QPalette.ToolTipText, QColor(255, 255, 255))
    palette.setColor(QPalette.Text, QColor(255, 255, 255))  # Restaurar el texto principal a blanco
    palette.setColor(QPalette.Button, QColor(53, 53, 53))
    palette.setColor(QPalette.ButtonText, QColor(255, 255, 255))  # Cambiar el texto de los botones a blanco
    palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))

    window.setPalette(palette)

    # Cambiar estilo adicional para listas y botones
    window.setStyleSheet(
        "QListWidget { background-color: #2b2b2b; color: #ffffff; } "
        "QComboBox { background-color: #3a3a3a; color: #ffffff; } "
        "QPushButton { background-color: #3a3a3a; color: #ffffff; border: 1px solid #555555; border-radius: 4px; padding: 5px 10px; } "
        "QLabel { color: #ffffff; } "  # Estilo añadido para los QLabel
    )
