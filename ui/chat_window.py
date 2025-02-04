from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTextBrowser, QTextEdit, QPushButton, QHBoxLayout, QComboBox
from ui.chat_worker import ChatWorker
from PyQt6.QtGui import QTextCursor
import markdown2
import re


class ChatWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.worker = None
        self.layout = QVBoxLayout()
        self.main_window = main_window

        # Chat Display
        self.chat_display = QTextBrowser()
        self.chat_display.setReadOnly(True)

        # Input Field
        self.input_field = QTextEdit()
        self.input_field.setFixedHeight(80)
        self.input_field.setPlaceholderText("Type your message here...")

        # Send Button
        self.send_button = QPushButton("Send")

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
        self.layout.addLayout(self.role_layout)  # ✅ Role selection on top
        self.layout.addLayout(self.bottom_layout)

        self.setLayout(self.layout)

        # Connect Signals
        self.send_button.clicked.connect(self.send_message)

    def send_message(self):
        user_input = self.input_field.toPlainText().strip()
        if not user_input:
            return

        # Retrieve the selected agent from the database
        selected_agent = self.main_window.get_selected_agent()
        if not selected_agent:
            print("⚠️ No agent selected!")
            return

        selected_role = selected_agent.name
        agent_id = selected_agent.id

        # Display user message in chat
        formatted_text = user_input
        self.chat_display.append(formatted_text)

        self.input_field.clear()
        self.input_field.setFixedHeight(80)  # Reset input height

        # Prevent AI responses from being fed back
        if "Agent:" in user_input:
            print("⚠️ Detected AI response in input—ignoring!")
            return

        session_id = self.main_window.get_or_create_session(selected_agent.id)
        self.worker = ChatWorker(user_input, agent_id=selected_agent.id, session_id=session_id, role=selected_role)
        self.worker.response_received.connect(self.display_response)
        self.worker.start()

    def extract_final_response(self, response):
        """
        Extracts only the final AI response, removing reasoning steps enclosed in <think> tags.
        """
        response_parts = response.split("</think>")
        if len(response_parts) > 1:
            print(f"\n🔍 AI Reasoning:\n{response_parts[0]}\n")
        response = response_parts[-1]
        return response.strip()

    def display_response(self, response):
        """Displays only the relevant AI response with Markdown formatting."""
        cleaned_response = self.extract_final_response(response)
        formatted_html = self.markdown_to_html(cleaned_response)

        self.chat_display.append("")
        self.chat_display.append(f"<b>Agent:</b><br>{formatted_html}")
        self.chat_display.moveCursor(QTextCursor.MoveOperation.End)

    def markdown_to_html(self, text):
        """Converts Markdown to properly formatted HTML for QTextBrowser."""

        # ✅ Fix code blocks: Convert ```code``` into <pre><code> for proper display
        text = re.sub(r"```(.*?)```", r"<pre><code>\1</code></pre>", text, flags=re.DOTALL)

        # ✅ Use markdown2 for better conversion
        html=markdown2.markdown(text, extras=["fenced-code-blocks", "tables", "break-on-newline"])

        return html
