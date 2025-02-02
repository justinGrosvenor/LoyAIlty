from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QLineEdit, QPushButton
from ui.chat_worker import ChatWorker


class ChatWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.layout = QVBoxLayout()
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.input_field = QLineEdit()
        self.send_button = QPushButton("Send")

        self.layout.addWidget(self.chat_display)
        self.layout.addWidget(self.input_field)
        self.layout.addWidget(self.send_button)
        self.setLayout(self.layout)

        self.send_button.clicked.connect(self.send_message)

    def send_message(self):
        user_input = self.input_field.text().strip()
        if not user_input:
            return

        self.chat_display.append(f"You: {user_input}")
        self.input_field.clear()

        # Instantiate worker and connect the signal
        self.worker = ChatWorker(user_input)
        self.worker.response_received.connect(self.display_response)  # Connect signal
        self.worker.start()

    def display_response(self, response):
        """Receives AI response and updates the UI"""
        self.chat_display.append(f"Agent: {response}")
