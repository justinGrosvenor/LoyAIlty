from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QTextBrowser, QPushButton, QProgressBar, QLabel, \
    QHBoxLayout, QSizePolicy
from PyQt6.QtCore import Qt, QEvent
from styles import apply_chat_styles, format_chat_message, apply_chat_send_button_styles
from ui.chat_worker import ChatWorker


class ChatWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.layout = QVBoxLayout()

        # ✅ Styled Chat Display
        self.chat_display = QTextBrowser()
        self.chat_display.setReadOnly(True)
        self.chat_display.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        apply_chat_styles(self.chat_display)

        # ✅ Input Field (More Compact)
        self.input_field = QTextEdit()
        self.input_field.setFixedHeight(80)
        self.input_field.setPlaceholderText("Type your message here...")
        self.input_field.setStyleSheet(
            "color: white; "
            "font-size: 16px; "
            "font-family: Arial, sans-serif; "
            "padding: 8px; "
            "border-radius: 6px; "
            "border: 1px solid #555555;"
        )

        # ✅ Send Button
        self.send_button = QPushButton("Send")
        self.send_button.setFixedHeight(80)
        apply_chat_send_button_styles(self.send_button)

        self.bottom_layout = QHBoxLayout()
        self.bottom_layout.addWidget(self.input_field)
        self.bottom_layout.addWidget(self.send_button)

        self.layout.addWidget(self.chat_display)
        self.layout.addLayout(self.bottom_layout)

        self.setLayout(self.layout)
        self.input_field.textChanged.connect(self.adjust_input_height)
        self.send_button.clicked.connect(self.send_message)
        self.input_field.installEventFilter(self)

    def adjust_input_height(self):
        """Dynamically adjusts input field height up to 6 lines max."""
        doc = self.input_field.document()
        line_count = doc.blockCount()
        max_height = 150
        min_height = 80

        new_height = min(max_height, max(min_height, line_count * 20))
        self.input_field.setFixedHeight(new_height)

    def send_message(self):
        user_input = self.input_field.toPlainText().strip()
        if not user_input:
            return

        # ✅ Apply text formatting before adding
        formatted_text = format_chat_message("You", user_input)
        self.chat_display.append(formatted_text)

        self.input_field.clear()

        # ✅ Prevent AI responses from being fed back
        if "Agent:" in user_input:
            print("⚠️ Detected AI response in input—ignoring!")
            return

        self.worker = ChatWorker(user_input)
        self.worker.response_received.connect(self.display_response)
        self.worker.start()

    def display_response(self, response):
        # ✅ Apply Agent text formatting
        formatted_response = format_chat_message("Agent", response)
        self.chat_display.append(formatted_response)

    def eventFilter(self, obj, event):
        """Handles Enter key press in QTextEdit."""
        if obj is self.input_field and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Return and not event.modifiers():
                self.send_message()
                return True  # ✅ Prevents new lines on Enter
        return super().eventFilter(obj, event)
