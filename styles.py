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
        "color: white; border: 1px solid #444444; "
        "padding: 10px; "
        "border-radius: 10px;"
    )


def apply_chat_input_styles(widget):
    widget.setStyleSheet(
        "background-color: #333333; "
        "color: white; "
        "padding: 10px; "
        "border-radius: 5px; "
        "font-size: 14px; "
        "border: 1px solid #555555;"
    )


def apply_chat_send_button_styles(widget):
    widget.setStyleSheet(
        "background-color: #0078D7; "
        "color: white; padding: 12px; "
        "border-radius: 8px; "
        "font-size: 14px; "
        "transition: background-color 0.3s ease;"
    )
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    widget.setStyleSheet(widget.styleSheet() + " QPushButton:hover { background-color: #005bb5; }")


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
            "box-shadow: 0px 4px 10px rgba(0, 0, 0, 0.3);"
        )
    elif default:
        widget.setStyleSheet(
            "border: 4px solid #0078D7; "
            "border-radius: 10px; "
            "min-width: 200px; "
            "min-height: 200px; "
            "max-width: 200px; "
            "max-height: 200px; "
            "box-shadow: 0px 4px 10px rgba(0, 0, 0, 0.2);"
        )


def apply_upload_button_styles(widget):
    widget.setStyleSheet(
        "background-color: #0078D7; "
        "color: white; "
        "padding: 12px; "
        "border-radius: 8px; "
        "font-size: 14px; "
        "transition: background-color 0.3s ease;"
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
        "transition: background-color 0.3s ease;"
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
        "transition: background-color 0.3s ease;"
    )
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    widget.setStyleSheet(widget.styleSheet() + " QPushButton:hover { background-color: #218838; }")


def apply_sidebar_styles(widget):
    widget.setStyleSheet("background-color: #1e1e1e; border-right: 2px solid #444444; padding: 10px;")


def apply_sidebar_button_styles(button, icon_path, active=False):
    button.setIcon(QIcon(icon_path))
    button.setIconSize(QSize(20, 20))
    if active:
        button.setStyleSheet(
            "background-color: #0078D7; color: white; padding: 10px; border-radius: 5px; font-size: 14px;"
        )
    else:
        button.setStyleSheet(
            "background-color: #333333; "
            "color: white; "
            "padding: 10px; "
            "border-radius: 5px; "
            "font-size: 14px; "
            "transition: background-color 0.3s ease;"
        )
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setStyleSheet(button.styleSheet() + " QPushButton:hover { background-color: #444444; }")


def apply_sidebar_animation(widget):
    animation = QPropertyAnimation(widget, b"geometry")
    animation.setDuration(200)
    animation.setStartValue(QRect(widget.x() - 5, widget.y(), widget.width(), widget.height()))
    animation.setEndValue(QRect(widget.x(), widget.y(), widget.width(), widget.height()))
    animation.start()
