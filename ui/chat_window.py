from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTextBrowser, QTextEdit, QPushButton, QHBoxLayout, QComboBox
from PyQt6.QtGui import QTextCursor
from PyQt6.QtCore import Qt, QEvent
import markdown2
import re
from styles import apply_chat_styles, apply_chat_input_styles, apply_chat_send_button_styles, format_chat_message
from ui.chat_worker import ChatWorker
from core.agent import Agent


class ChatWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.worker = None
        self.layout = QVBoxLayout()
        self.main_window = main_window

        # Chat Display
        self.chat_display = QTextBrowser()
        apply_chat_styles(self.chat_display)
        self.chat_display.setReadOnly(True)

        # Input Field: using plain QTextEdit now
        self.input_field = QTextEdit()
        apply_chat_input_styles(self.input_field)
        self.input_field.setFixedHeight(80)
        self.input_field.setPlaceholderText("Type your message here...")

        # Install the event filter on the input field
        self.input_field.installEventFilter(self)

        # Send Button
        self.send_button = QPushButton("Send")
        apply_chat_send_button_styles(self.send_button)

        # Role Selector Dropdown
        self.role_selector = QComboBox()
        self.role_selector.addItems(["General Assistant", "Python Expert", "Data Scientist", "BOT"])
        self.role_selector.setCurrentIndex(0)

        # Bottom Layout
        self.bottom_layout = QHBoxLayout()
        self.bottom_layout.addWidget(self.input_field)
        self.bottom_layout.addWidget(self.send_button)

        # Role Selector Layout
        self.role_layout = QHBoxLayout()
        self.role_layout.addWidget(self.role_selector)

        # Add Components to Main Layout
        self.layout.addWidget(self.chat_display)
        self.layout.addLayout(self.role_layout)
        self.layout.addLayout(self.bottom_layout)
        self.setLayout(self.layout)

        # Connect the Send Button signal to send_message
        self.send_button.clicked.connect(self.send_message)
        self.agent = Agent()

    def eventFilter(self, source, event):
        if source == self.input_field and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not (
                    event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
                self.send_message()
                return True
        return super().eventFilter(source, event)

    def send_message(self):
        """Handles user input and starts processing with ChatWorker."""
        user_input = self.input_field.toPlainText().strip()
        if not user_input:
            return

        # Retrieve the selected agent from the database
        selected_agent = self.main_window.get_selected_agent()
        if not selected_agent:
            print("⚠️ No agent selected!")
            return

        agent_id = selected_agent.id
        session_id = self.main_window.get_or_create_session(agent_id)

        # Display the user's message in the chat display
        self.chat_display.append(
            format_chat_message(message=user_input, sender='user'))
        self.input_field.clear()

        # Prevent accidental re-submission if the user types "Agent:" in the input
        if "Agent:" in user_input:
            print("⚠️ Detected AI response in input—ignoring!")
            return

        # Use ChatWorker to process the message
        self.worker = ChatWorker(user_input, agent_id, session_id=session_id, role=selected_agent.name, agent=self.agent)
        self.worker.response_received.connect(self.display_response)
        self.worker.start()

    def extract_final_response(self, response):
        """Extracts only the final AI response, removing reasoning steps enclosed in <think> tags."""
        response_parts = response.split("</think>")
        if len(response_parts) > 1:
            print(f"\n🔍 AI Reasoning:{response_parts[0]}")
        response = response_parts[-1]
        return response.strip()

    def display_response(self, response):
        """Displays the AI's response with Markdown formatting."""
        cleaned_response = self.extract_final_response(response)
        formatted_html = self.markdown_to_html(cleaned_response)
        self.chat_display.append(
            format_chat_message(message=formatted_html, sender="agent")
        )
        self.chat_display.moveCursor(QTextCursor.MoveOperation.End)

    def markdown_to_html(self, text):
        """Converts Markdown to properly formatted HTML for QTextBrowser."""
        text = re.sub(r"```(.*?)```", r"<pre><code>\1</code></pre>", text, flags=re.DOTALL)
        html = markdown2.markdown(text, extras=["fenced-code-blocks", "tables", "break-on-newline"])
        return html
