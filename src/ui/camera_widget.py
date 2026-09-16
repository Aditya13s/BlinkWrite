from PyQt6.QtWidgets import QLabel
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import Qt

import cv2
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QGraphicsDropShadowEffect
from PyQt6.QtCore import QVariantAnimation


class CameraWidget(QLabel):

    def __init__(self):

        super().__init__()

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.setMinimumSize(640, 480)

        self.setObjectName("cameraLabel")
        self.setText("Waiting for camera...")
        self.setStyleSheet("border-radius:12px;")

        # Drop shadow effect for glow animation
        self._shadow = QGraphicsDropShadowEffect(self)
        self._shadow.setBlurRadius(0)
        self._shadow.setOffset(0, 0)
        self.setGraphicsEffect(self._shadow)

        # Animation for glow/blur
        self._pulse = QVariantAnimation(self)
        self._pulse.setStartValue(0)
        self._pulse.setEndValue(24)
        self._pulse.setDuration(300)
        self._pulse.valueChanged.connect(self._on_pulse)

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

        pix = QPixmap.fromImage(image)
        # Scale to widget while preserving aspect ratio for a polished look
        pix = pix.scaled(self.width(), self.height(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.setPixmap(pix)

    def _on_pulse(self, value):
        try:
            blur = int(value)
            self._shadow.setBlurRadius(blur)
        except Exception:
            pass

    def pulse_border(self, color: QColor = None, duration: int = 300):
        """Pulse the camera border with an optional `QColor` glow."""
        if color is not None:
            self._shadow.setColor(color)
        self._pulse.setDuration(duration)
        # single-shot pulse: animate forward then reverse
        self._pulse.setLoopCount(1)
        self._pulse.setEasingCurve  # keep default
        self._pulse.start()

    def set_glow_level(self, level: float, color: QColor = None, max_blur: int = 40):
        """Set a continuous glow level from 0.0 to 1.0. Optionally set color."""
        try:
            lvl = max(0.0, min(1.0, float(level)))
        except Exception:
            lvl = 0.0

        blur = int(lvl * max_blur)
        self._shadow.setBlurRadius(blur)
        if color is not None:
            self._shadow.setColor(color)