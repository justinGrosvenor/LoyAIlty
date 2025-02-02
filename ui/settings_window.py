from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from styles import apply_settings_styles


class SettingsWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

        layout = QVBoxLayout()

        title = QLabel("Settings")
        layout.addWidget(title)

        reset_button = QPushButton("Reset & Start Over")
        reset_button.clicked.connect(self.reset_settings)
        layout.addWidget(reset_button)

        self.setLayout(layout)
        apply_settings_styles(self)

    def reset_settings(self):
        self.main_window.db.reset_ai_settings()
        self.main_window.load_setup_screen()
