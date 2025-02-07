from PyQt6.QtGui import QIcon, QColor, QCursor
from PyQt6.QtCore import QPropertyAnimation, QRect, QSize, Qt


def apply_setup_styles(widget):
    widget.setStyleSheet(
        "background-color: #1e1e1e; "
        "color: white;"
    )


def apply_chat_styles(widget):
    widget.setStyleSheet(
        "background-color: #252525; "
        "color: white; "
        "font-size: 16px; "
        "padding: 10px; "
        "border: none;"
    )


def format_chat_message(sender, message):
    """Applies different colors & formatting for User & Agent messages."""
    user_color = "#00AEEF"
    agent_color = "#28a745"
    border_radius = "8px"

    if sender == "user":
        return f"""
            <div style='color: {user_color}; 
                        font-size: 16px; font-weight: bold; 
                        padding: 6px 8px; border-radius: {border_radius};'>
                You:
            </div>
            <div style=' color: white; 
                        font-size: 16px; padding: 6px 8px; 
                        border-radius: {border_radius}; margin-bottom: 6px;'>
                {message}
            </div>
        """
    elif sender == 'agent':
        return f"""
            <div style='color: {agent_color}; 
                        font-size: 16px; font-weight: bold; 
                        padding: 6px 8px; border-radius: {border_radius};'>
                Agent:
            </div>
            <div style='color: white; 
                        font-size: 16px; padding: 6px 8px; 
                        border-radius: {border_radius}; margin-bottom: 6px;'>
                {message}
            </div>
        """


def apply_chat_input_styles(widget):
    widget.setStyleSheet(
        """
        QTextEdit {
            background-color: #2a2a2a;
            color: white;
            padding: 12px;
            border-radius: 8px;
            font-size: 14px;
            border: 1px solid #555555;
            height: 50px;
            max-height: 80px;
        }
        """
    )


def apply_chat_send_button_styles(button):
    button.setStyleSheet(
        """
        QPushButton {
            background-color: #0078D7;
            color: white;
            font-size: 16px;
            border-radius: 6px;
            padding: 4px;
            height: 60px;
            width: 60px;
        }
        QPushButton:hover {
            background-color: #005bb5;
        }
        """
    )


def apply_settings_styles(widget):
    widget.setStyleSheet(
        "background-color: #222222; "
        "color: white; "
        "padding: 15px; "
        "border-radius: 10px; "
        "border: 1px solid #444444;"
    )


def apply_profile_pic_styles(widget, default=False, selected=False):
    if selected:
        widget.setStyleSheet(
            "border: 4px solid #00D7A7; "
            "border-radius: 10px; "
            "min-width: 200px; "
            "min-height: 200px; "
            "max-width: 200px; "
            "max-height: 200px; "
        )
    elif default:
        widget.setStyleSheet(
            "border: 4px solid #0078D7; "
            "border-radius: 10px; "
            "min-width: 200px; "
            "min-height: 200px; "
            "max-width: 200px; "
            "max-height: 200px; "
        )


def apply_upload_button_styles(widget):
    widget.setStyleSheet(
        "background-color: #0078D7; "
        "color: white; "
        "padding: 12px; "
        "border-radius: 8px; "
        "font-size: 14px; "
    )


def apply_remove_button_styles(widget):
    widget.setStyleSheet(
        "background-color: #FF5555; "
        "color: white; "
        "padding: 10px; "
        "border-radius: 8px; "
        "font-size: 14px; "
    )


def apply_confirm_button_styles(widget):
    widget.setStyleSheet(
        "background-color: #28a745; "
        "color: white; "
        "padding: 15px; "
        "border-radius: 10px; "
        "font-size: 16px; "
    )


def apply_sidebar_styles(widget):
    widget.setStyleSheet(
        "background-color: #1e1e1e; "
        "border-right: 2px solid #444444; "
        "padding: 20px 10px 10px 10px;"
    )


def apply_sidebar_title_styles(widget):
    widget.setStyleSheet(
        "background-color: #192B44; "
        "color: white; "
        "font-size: 18px; "
        "font-weight: bold; "
        "padding: 15px 20px; "
        "border-radius: 16px; "
        "min-width: 140px; "  
        "min-height: 50px; "
        "max-width: 160px; "  
        "max-height: 60px; "
        "text-align: center;"
    )


def apply_sidebar_button_styles(button, active=False):
    button.setFixedHeight(40)  # ✅ Make buttons uniform in size
    button.setStyleSheet(
        f"""
        QPushButton {{
            background-color: {'#0078D7' if active else '#333333'};
            color: white;
            padding: 10px;
            border-radius: 8px;  /* ✅ Rounded edges */
            font-size: 14px;
            font-weight: bold;
            border: none;
        }}
        QPushButton:hover {{
            background-color: {'#005bb5' if active else '#444444'};
        }}
        """
    )
    button.setCursor(Qt.CursorShape.PointingHandCursor)


def apply_sidebar_animation(widget):
    animation = QPropertyAnimation(widget, b"geometry")
    animation.setDuration(200)
    animation.setStartValue(QRect(widget.x() - 5, widget.y(), widget.width(), widget.height()))
    animation.setEndValue(QRect(widget.x(), widget.y(), widget.width(), widget.height()))
    animation.start()


def apply_setup_button_styles(button):
    button.setStyleSheet(
        """
        QPushButton {
            background-color: #4CAF50;
            color: white;
            font-size: 16px;
            border-radius: 8px;
            padding: 10px;
        }
        QPushButton:hover {
            background-color: #45a049;
        }
        """
    )
    button.setCursor(Qt.CursorShape.PointingHandCursor)
