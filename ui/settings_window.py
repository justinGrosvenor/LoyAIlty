from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from styles import apply_settings_styles
from core.memory import MemoryStore as Memory


class SettingsWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.memory = Memory()

        layout = QVBoxLayout()

        title=QLabel("Settings")
        layout.addWidget(title)

        reset_button = QPushButton("Reset & Start Over")
        reset_button.clicked.connect(self.reset_settings)
        layout.addWidget(reset_button)

        clear_memory_button = QPushButton("Clear Memory")  # ✅ Added button to clear memory
        clear_memory_button.clicked.connect(self.clear_memory)
        layout.addWidget(clear_memory_button)

        self.setLayout(layout)
        apply_settings_styles(self)

    def reset_settings(self):
        self.main_window.db.reset_ai_settings()
        self.main_window.load_setup_screen()

    def clear_memory(self):
        if hasattr(self.memory, 'clear_memory'):
            self.memory.clear_memory()
            print("✅ DuckDB memory cleared successfully!")  # Optional: Add UI feedback
        else:
            print("⚠️ Error: clear_memory method not found in Memory class!")
