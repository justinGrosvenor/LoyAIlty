from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from styles import apply_sidebar_styles, apply_sidebar_button_styles
from PyQt6.QtCore import Qt


class Sidebar(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

        self.layout = QVBoxLayout()

        # ✅ Improved Title Styling
        self.title = QLabel("LOYAILTY")
        self.title.setStyleSheet(
            "font-size: 20px; font-weight: bold; color: white; padding: 10px;"
        )
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.title)

        # ✅ Create Buttons
        self.buttons = {
            "Chat": QPushButton("Chat"),
            "Setup": QPushButton("Setup"),
            "Settings": QPushButton("Settings")

        }

        for name, button in self.buttons.items():
            button.setObjectName(name.lower())
            button.clicked.connect(lambda _, n=name: self.handle_navigation(n))
            apply_sidebar_button_styles(button, active=(name == "Chat"))  # ✅ Default to Chat
            self.layout.addWidget(button)

        self.layout.addStretch()
        self.setLayout(self.layout)

        apply_sidebar_styles(self)

    def handle_navigation(self, screen_name):
        if screen_name == "Chat":
            self.main_window.load_chat_screen()
        elif screen_name == "Setup":
            self.main_window.load_setup_screen()
        elif screen_name == "Settings":
            self.main_window.load_settings_screen()

        self.update_active_button(screen_name)

    def update_active_button(self, active_name):
        for name, button in self.buttons.items():
            apply_sidebar_button_styles(button, active=(name == active_name))
