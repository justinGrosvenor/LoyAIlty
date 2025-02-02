from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout
from ui.sidebar import Sidebar
from ui.setup_window import SetupWindow
from ui.chat_window import ChatWindow
from ui.settings_window import SettingsWindow
from database import Database


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("LoyAIlty - Your Personal AI Companion")
        self.setGeometry(100, 100, 900, 600)

        self.container = QWidget()
        self.setCentralWidget(self.container)

        self.db = Database()
        self.sidebar = Sidebar(self)

        self.main_layout = QHBoxLayout()
        self.main_layout.addWidget(self.sidebar)
        self.container.setLayout(self.main_layout)

        self.current_screen = None
        self.initialize_screen()

    def initialize_screen(self):
        ai_name = self.db.get_ai_name()
        if ai_name is None:
            self.load_setup_screen()
        else:
            self.load_chat_screen()

    def load_setup_screen(self):
        if self.current_screen != "setup":
            self.current_screen = "setup"
            self._load_screen(SetupWindow(self))

    def load_chat_screen(self):
        if self.current_screen != "chat":
            self.current_screen = "chat"
            self._load_screen(ChatWindow())

    def load_settings_screen(self):
        if self.current_screen != "settings":
            self.current_screen = "settings"
            self._load_screen(SettingsWindow(self))

    def _load_screen(self, screen):
        if hasattr(self, 'current_widget'):
            self.main_layout.removeWidget(self.current_widget)
            self.current_widget.deleteLater()

        self.current_widget = screen
        self.main_layout.addWidget(self.current_widget)
