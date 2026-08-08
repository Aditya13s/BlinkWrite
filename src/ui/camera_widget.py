from PyQt6.QtWidgets import QLabel
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import Qt

import cv2


class CameraWidget(QLabel):

    def __init__(self):

        super().__init__()

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.setMinimumSize(640, 480)

        self.setText("Waiting for camera...")

    def update_frame(self, frame):

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        h, w, ch = rgb.shape

        image = QImage(
            rgb.data,
            w,
            h,
            ch * w,
            QImage.Format.Format_RGB888,
        )

        self.setPixmap(
            QPixmap.fromImage(image)
        )