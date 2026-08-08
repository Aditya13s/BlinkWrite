from PyQt6.QtWidgets import QMainWindow
from PyQt6.QtWidgets import QWidget
from PyQt6.QtWidgets import QHBoxLayout
from PyQt6.QtWidgets import QVBoxLayout

from core.app import BlinkWriteApp
from ui.camera_widget import CameraWidget
from ui.status_panel import StatusPanel
from ui.text_panel import TextPanel

from PyQt6.QtCore import QTimer


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.app = BlinkWriteApp()

        self.setWindowTitle("BlinkWrite")

        self.resize(1200, 700)

        central = QWidget()

        self.setCentralWidget(central)

        main_layout = QHBoxLayout()

        self.camera = CameraWidget()

        right = QVBoxLayout()

        self.status = StatusPanel()

        self.text = TextPanel()

        right.addWidget(self.status)

        right.addWidget(self.text)

        main_layout.addWidget(
            self.camera,
            stretch=2,
        )

        main_layout.addLayout(
            right,
            stretch=1,
        )

        central.setLayout(main_layout)

        self.timer = QTimer()

        self.timer.timeout.connect(self.update_ui)

        self.timer.start(30)

    def update_ui(self):

        frame = self.app.process_next_frame()

        if frame is None:
            return

        # Update camera
        self.camera.update_frame(frame)

        # Read application state
        state = self.app.current_state

        # Update status panel
        self.status.update_status(
            state["ear"],
            state["status"],
            state["symbol"],
            state["buffer"],
            state["letter"],
        )

        # Update typed text
        self.text.update_text(
            state["text"]
        )

    def closeEvent(self, event):
        self.app.cleanup()
        event.accept()