from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout,
    QVBoxLayout, QLabel, QProgressBar,
    QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer
from ui.sidebar import Sidebar
from ui.setup_window import SetupWindow
from ui.chat_window import ChatWindow
from ui.settings_window import SettingsWindow
from core.db.database import (
    init_db, get_session, get_or_create_session, get_agent
)
from core.llm.LLMEngine import LLMEngine
import threading


class MainWindow(QMainWindow):
    agent_name: str = None

    def __init__(self):
        super().__init__()
        self.setWindowTitle("LoyAIlty - Your Personal AI Companion")
        self.setGeometry(100, 100, 900, 600)

        self.container = QWidget()
        self.setCentralWidget(self.container)
        init_db()
        with get_session() as session:
            self.session = session

        self.sidebar = Sidebar(self)

        # Main Layout (Sidebar + Content)
        self.main_layout = QHBoxLayout()
        self.main_layout.addWidget(self.sidebar)

        # Content Layout (Chat + Loading Bar)
        self.content_layout = QVBoxLayout()
        self.content_layout.setSpacing(0)  # No gaps

        # Chat Screen
        self.chat_screen = QWidget()
        self.chat_screen.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.content_layout.addWidget(self.chat_screen)  # Initially empty, chat loads here

        # Loading UI
        self.loading_widget = QWidget()
        self.loading_layout = QHBoxLayout(self.loading_widget)
        self.loading_layout.setContentsMargins(10, 0, 10, 5)

        self.loading_label = QLabel("🚀 Loading AI model... Please wait...")
        self.loading_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        # Arrange Loading UI in a Row
        self.loading_layout.addWidget(self.loading_label)
        self.loading_layout.addWidget(self.progress_bar)

        self.content_layout.addWidget(self.loading_widget)

        # Apply Layout
        self.main_layout.addLayout(self.content_layout)
        self.container.setLayout(self.main_layout)

        # Preload AI Model
        self.preload_model()
        self.initialize_screen()
        self.get_or_create_session = get_or_create_session

    def preload_model(self):
        """Preloads the LLM model in a background thread to improve UX."""
        def load_model():
            print("🚀 Preloading LLM model...")
            self.agent = LLMEngine()
            print("✅ Model preloaded and ready!")
            QTimer.singleShot(100, self.on_model_loaded)

        threading.Thread(target=load_model, daemon=True).start()

    def on_model_loaded(self):
        """Removes the loading UI components and ensures chat fully expands."""
        self.loading_widget.hide()
        self.content_layout.removeWidget(self.loading_widget)
        self.chat_screen.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.initialize_screen()

    def initialize_screen(self):
        """Checks if an agent exists before determining which screen to show."""
        with get_session() as session:
            agent = get_agent(self.agent_name)
            if agent is None:
                self.load_setup_screen()
            else:
                self.load_chat_screen()

    def load_setup_screen(self):
        """Loads setup UI."""
        self._clear_chat_screen()
        self.chat_screen.layout().addWidget(SetupWindow(self))

    def load_chat_screen(self):
        if self.chat_screen.layout() is not None:
            QWidget().setLayout(self.chat_screen.layout())
        self.chat_screen.setLayout(QVBoxLayout())
        self.chat_screen.layout().addWidget(ChatWindow(self))

    def load_settings_screen(self):
        """Loads settings UI."""
        self._clear_chat_screen()
        self.chat_screen.layout().addWidget(SettingsWindow(self))

    def _clear_chat_screen(self):
        """Clears the chat screen before loading a new screen."""
        if self.chat_screen.layout() is not None:
            QWidget().setLayout(self.chat_screen.layout())
        self.chat_screen.setLayout(QVBoxLayout())

    def set_agent_name(self, agent_name):
        self.agent_name = agent_name

    def get_selected_agent(self):
        """Retrieves the currently selected agent from the database."""
        agent = get_agent(name=self.agent_name)
        return agent
