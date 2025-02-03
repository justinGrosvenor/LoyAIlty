from PyQt6.QtGui import QIcon, QColor, QCursor
from PyQt6.QtCore import QPropertyAnimation, QRect, QSize, Qt


def apply_setup_styles(widget):
    widget.setStyleSheet(
        "background-color: #1e1e1e; "
        "color: white;"
    )


def apply_chat_styles(widget):
    widget.setStyleSheet(
        """
        QTextEdit {
            background-color: #252525;
            color: white;
            border: 1px solid #444444;
            padding: 10px;
            border-radius: 10px;
        }
        """
    )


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


def apply_chat_send_button_styles(widget):
    widget.setStyleSheet(
        """
        QPushButton {
            background-color: #0078D7;
            color: white;
            padding: 14px 20px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: bold;
            height: 48px;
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
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    widget.setStyleSheet(widget.styleSheet() + " QPushButton:hover { background-color: #005bb5; }")


def apply_remove_button_styles(widget):
    widget.setStyleSheet(
        "background-color: #FF5555; "
        "color: white; "
        "padding: 10px; "
        "border-radius: 8px; "
        "font-size: 14px; "
    )
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    widget.setStyleSheet(widget.styleSheet() + " QPushButton:hover { background-color: #cc4444; }")


def apply_confirm_button_styles(widget):
    widget.setStyleSheet(
        "background-color: #28a745; "
        "color: white; "
        "padding: 15px; "
        "border-radius: 10px; "
        "font-size: 16px; "
    )
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    widget.setStyleSheet(widget.styleSheet() + " QPushButton:hover { background-color: #218838; }")


def apply_sidebar_styles(widget):
    widget.setStyleSheet(
        "background-color: #1e1e1e; "
        "border-right: 2px solid #444444; "
        "padding: 15px;"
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
