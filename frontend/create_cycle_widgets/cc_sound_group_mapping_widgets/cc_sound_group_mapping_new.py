from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QSlider,
    QAbstractItemView
)
from PySide6.QtCore import Qt, QPoint, QTimer
from PySide6.QtGui import (
    QPixmap,
    QFont,
)
from frontend.helpers import ReadOnlySlider

from frontend.help_widgets.help_screen import HelpOverlay
from frontend.help_widgets.help_button import HelpButton

# Import SoundConfig at the top for reliability
from backend.sound_config import SoundConfig

class CCSoundGroupMappingPage(QWidget):
    """
    This class builds the sound group mapping page for the custom cycle creation flow.
    
    Args:
        controller: the page/controller reference used by CCSoundGroupMappingPage
        parent: the parent widget for this page
    """
    SAMPLE_PLAYBACK_ACTIVE = False
    SAMPLE_PLAYBACK_REMAINING = 0
    SAMPLE_PLAYBACK_TIMER = None
    _dropdown_style = None

    def __init__(self, controller, parent=None):

        """
        This function initializes the sound group mapping page

        Args:
            controller: the application controller for mapping logic
            parent: the parent widget for navigation handling
        """
        super().__init__(parent)
        self.parent = parent
        self.controller = controller
        self.setFixedSize(1024, 600)

        self.set_background("resources/cycle_running_page_assets/running_cycle.png")
        self.main_layout = QVBoxLayout()
        self.main_layout.setAlignment(Qt.AlignCenter)
        self.main_layout.setContentsMargins(40, 0, 40, 16)
        self.main_layout.setSpacing(4)
        self.setLayout(self.main_layout)

        self.cancel_home_btn = QPushButton("Cancel", self)
        self.cancel_home_btn.setGeometry(20, 20, 120, 44)
        self.cancel_home_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #FFA630;
                color: white;
                border: none;
                border-radius: 22px;
                font-family: Ubuntu;
                font-size: 20px;
            }
            QPushButton:hover {
                background-color: #FFA630;
            }
            QPushButton:pressed {
                background-color: #FF8410;
            }
            """
        )
        self.cancel_home_btn.clicked.connect(self.cancel_to_home)
        self.cancel_home_btn.raise_()

        self.back_btn = QPushButton("Back", self)
        self.back_btn.setGeometry(20, 536, 120, 44)
        self.back_btn.setStyleSheet(self.cancel_home_btn.styleSheet())
        self.back_btn.clicked.connect(self.mapping_cancelled)
        self.back_btn.raise_()

        self.next_btn = QPushButton("Next", self)
        self.next_btn.setGeometry(884, 536, 120, 44)
        self.next_btn.setStyleSheet(self.cancel_home_btn.styleSheet())
        self.next_btn.clicked.connect(self.mapping_confirmed)
        self.next_btn.raise_()

        self.help_manual_path = "resources/manuals/create_cycle_manual.pdf"
        self.help_overlay = HelpOverlay(self.help_manual_path,self)
        #setting up help button
        self.help_button = HelpButton(self)
        self.help_button.move(140, 20)
        self.help_button.raise_()
        self.help_button.clicked.connect(self.help_pressed)


        self.default_btn = QPushButton("Default", self)
        self.default_btn.setGeometry(752, 536, 120, 44)
        self.default_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #0474BA;
                color: white;
                border: none;
                border-radius: 22px;
                font-family: Ubuntu;
                font-size: 20px;
            }
            QPushButton:hover {
                background-color: #0474BA;
            }
            QPushButton:pressed {
                background-color: #035f98;
            }
            """
        )
        self.default_btn.clicked.connect(self.default_button_pressed)
        self.default_btn.raise_()

        self.page_title = QLabel("Custom Cycle")
        self.page_title.setFont(QFont("Ubuntu", 32))
        self.page_title.setStyleSheet("color: white; background: transparent;")
        self.page_title.setAlignment(Qt.AlignCenter)

        self.step_title = QLabel("Step 4: Set brightness")
        self.step_title.setFont(QFont("Ubuntu", 14))
        self.step_title.setStyleSheet("color: white; background: transparent;")
        self.step_title.setAlignment(Qt.AlignCenter)

        self.title_layout = QVBoxLayout()
        self.title_layout.setSpacing(0)
        self.title_layout.addWidget(self.page_title)
        self.title_layout.addWidget(self.step_title)
        self.main_layout.addLayout(self.title_layout)

        self.content_box = QWidget()
        self.content_box.setStyleSheet(
            """
            QWidget {
                background-color: white;
                border-radius: 15px;
            }
            """
        )
        self.content_box.setFixedSize(700, 320)

        content_layout = QVBoxLayout()
        content_layout.setAlignment(Qt.AlignCenter)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(40)

        self.page_status = QLabel("Step 4: Map sounds to groups")
        self.page_status.setFont(QFont("Ubuntu", 24))
        self.page_status.setStyleSheet("color: #0474BA;")
        self.page_status.setAlignment(Qt.AlignCenter)
        content_layout.addWidget(self.page_status)

        self.content_box.setLayout(content_layout)
        self.main_layout.addWidget(self.content_box)

    def help_pressed(self):
        """
        Shows the help screen overlay for this page
        """
        self.help_overlay.show()
        self.help_overlay.raise_()
        
    def set_background(self, image_path):
        self.bg_label = QLabel(self)
        self.bg_label.setPixmap(
            QPixmap(image_path).scaled(
                self.size(),
                Qt.IgnoreAspectRatio,
                Qt.SmoothTransformation,
            )
        )
        self.bg_label.setGeometry(0, 1, self.width(), self.height())
        self.bg_label.lower()

    def mapping_cancelled(self):
        print("back was pressed")
        self._reset_lights()
        if self.parent and hasattr(self.parent, "back_pressed"):
            self.parent.back_pressed()

    def mapping_confirmed(self):
        print("next was pressed")
        if self.parent and hasattr(self.parent, "next_pressed"):
            self.parent.next_pressed()

    def cancel_to_home(self):
        print("cancel was pressed")
        current = self.parent
        while current is not None:
            if hasattr(current, "show_home"):
                current.show_home()
                return
            if hasattr(current, "parent"):
                current = current.parent()
            else:
                current = None

    def default_button_pressed(self):
        """
        This function resets brightness to default value when default button is pressed
        """
        print("default button was pressed")