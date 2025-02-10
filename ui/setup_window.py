from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QFileDialog, QHBoxLayout, QFrame, \
    QSizePolicy
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt
from styles import apply_setup_styles, apply_profile_pic_styles, apply_upload_button_styles, apply_remove_button_styles, \
    apply_confirm_button_styles
from core.db.database import create_agent, get_agent


class SetupWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.profile_pic_path = None
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header Section (Fixed to Top)
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #1e1e1e; padding: 10px; border-radius: 0px;")
        header_layout = QVBoxLayout()
        header_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("🚀 Welcome to LoyAIlty!")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: #FFFFFF; margin-bottom: 3px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Customize your AI companion with a name and profile picture.")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setStyleSheet("color: #BBBBBB;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        header_frame.setLayout(header_layout)
        main_layout.addWidget(header_frame)

        # Center Section (Takes up Remaining Space)
        center_frame = QFrame()
        center_frame.setStyleSheet("background-color: #252525; padding: 25px; border-radius: 0px;")
        center_layout = QVBoxLayout()
        center_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addStretch()

        self.profile_pic_label = QLabel()
        self.profile_pic_label.setPixmap(
            QPixmap("default_avatar.png").scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio,
                                                 Qt.TransformationMode.SmoothTransformation))
        apply_profile_pic_styles(self.profile_pic_label, default=True)
        self.profile_pic_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        upload_button = QPushButton("Upload Profile Picture")
        apply_upload_button_styles(upload_button)
        upload_button.clicked.connect(self.upload_profile_picture)

        center_layout.addWidget(self.profile_pic_label)
        center_layout.addWidget(upload_button)

        remove_button = QPushButton("Remove Profile Picture")
        apply_remove_button_styles(remove_button)
        remove_button.clicked.connect(self.remove_profile_picture)
        center_layout.addWidget(remove_button)
        center_layout.addStretch()
        center_frame.setLayout(center_layout)
        main_layout.addWidget(center_frame, 1)

        # Bottom Section (Fixed at Bottom)
        bottom_frame = QFrame()
        bottom_frame.setStyleSheet("background-color: #252525; padding: 15px; border-radius: 0px;")
        bottom_layout = QVBoxLayout()
        bottom_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your AI's name...")
        self.name_input.setStyleSheet("padding: 12px; border-radius: 8px; font-size: 14px;")
        self.name_input.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        confirm_button = QPushButton("Confirm & Start Chat")
        apply_confirm_button_styles(confirm_button)
        confirm_button.clicked.connect(self.save_ai_details)
        confirm_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        bottom_layout.addWidget(self.name_input)
        bottom_layout.addWidget(confirm_button)
        bottom_frame.setLayout(bottom_layout)
        main_layout.addWidget(bottom_frame)

        self.setLayout(main_layout)
        apply_setup_styles(self)

    def upload_profile_picture(self):
        apply_profile_pic_styles(self.profile_pic_label, selected=True)
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(self, "Select Profile Picture", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.profile_pic_label.setPixmap(QPixmap(file_path).scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio,
                                                                       Qt.TransformationMode.SmoothTransformation))
            apply_profile_pic_styles(self.profile_pic_label, default=True)
            self.profile_pic_path = file_path

    def remove_profile_picture(self):
        self.profile_pic_label.setPixmap(
            QPixmap("default_avatar.png").scaled(
                200, 200, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )
        apply_profile_pic_styles(self.profile_pic_label, default=True)
        self.profile_pic_path = None

    def save_ai_details(self):
        ai_name = self.name_input.text().strip()
        profile_pic = getattr(self, 'profile_pic_path', None)

        if ai_name:
            # Check if agent already exists
            existing_agent = get_agent(ai_name)
            if not existing_agent:
                create_agent(ai_name, profile_pic)
                print(f"✅ Created new AI agent: {ai_name}")
            else:
                print(f"Loaded Agent: {existing_agent.name}")
            self.main_window.set_agent_name(ai_name)
            self.main_window.load_chat_screen()
