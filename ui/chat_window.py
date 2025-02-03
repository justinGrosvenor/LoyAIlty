from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QPushButton, QProgressBar, QLabel, QHBoxLayout, QSizePolicy
from ui.chat_worker import ChatWorker
from styles import apply_chat_input_styles, apply_chat_send_button_styles


class ChatWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.layout = QVBoxLayout()

        # ✅ Chat Display (Expands Fully)
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # ✅ Input Field (Multi-line)
        self.input_field = QTextEdit()
        apply_chat_input_styles(self.input_field)
        self.input_field.setPlaceholderText("Type your message here...")

        # ✅ Send Button
        self.send_button = QPushButton("Send")
        apply_chat_send_button_styles(self.send_button)  # Apply styles

        # ✅ Bottom Layout (Input + Send Button)
        self.bottom_layout = QHBoxLayout()
        self.bottom_layout.addWidget(self.input_field)
        self.bottom_layout.addWidget(self.send_button)

        # ✅ Add Components to Main Layout
        self.layout.addWidget(self.chat_display)
        self.layout.addLayout(self.bottom_layout)
        self.setLayout(self.layout)

        # ✅ Connect Signals
        self.input_field.textChanged.connect(self.adjust_input_height)
        self.send_button.clicked.connect(self.send_message)

    def adjust_input_height(self):
        """Dynamically adjusts input field height up to 6 lines max."""
        doc = self.input_field.document()
        line_count = doc.blockCount()
        max_height = 100  # Expands up to 5 lines
        min_height = 60  # Default height for 4 lines

        new_height = min(max_height, max(min_height, line_count * 20))
        self.input_field.setFixedHeight(new_height)

    def send_message(self):
        user_input = self.input_field.toPlainText().strip()
        if not user_input:
            return

        self.chat_display.append(f"You: {user_input}")
        self.input_field.clear()
        self.input_field.setFixedHeight(80)  # Reset height after sending

        # ✅ Prevent AI responses from being fed back
        if "Agent:" in user_input:
            print("⚠️ Detected AI response in input—ignoring!")
            return

        self.worker = ChatWorker(user_input)
        self.worker.response_received.connect(self.display_response)
        self.worker.start()

    def display_response(self, response):
        self.chat_display.append(f"Agent: {response}")