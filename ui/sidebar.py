from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from styles import apply_sidebar_styles


class Sidebar(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

        self.layout = QVBoxLayout()
        title = QLabel("LAI")
        self.layout.addWidget(title)

        self.buttons = {
            "Chat": QPushButton("Chat"),
            "Settings": QPushButton("Settings"),
            "Setup": QPushButton("Setup")
        }

        for name, button in self.buttons.items():
            button.setObjectName(name.lower())
            button.clicked.connect(lambda _, n=name: self.handle_navigation(n))
            self.layout.addWidget(button)

        self.layout.addStretch()
        self.setLayout(self.layout)

        apply_sidebar_styles(self)
        self.update_active_button("Chat")  # Default selection

    def handle_navigation(self, screen_name):
        if screen_name == "Chat":
            self.main_window.load_chat_screen()
        elif screen_name == "Settings":
            self.main_window.load_settings_screen()
        elif screen_name == "Setup":
            self.main_window.load_setup_screen()

        self.update_active_button(screen_name)

    def update_active_button(self, active_name):
        for name, button in self.buttons.items():
            if name == active_name:
                button.setStyleSheet("background-color: #0078D7; color: white;")
            else:
                button.setStyleSheet("background-color: #333333; color: white;")
