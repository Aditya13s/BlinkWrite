from PyQt6.QtWidgets import QWidget
from PyQt6.QtWidgets import QLabel
from PyQt6.QtWidgets import QVBoxLayout
from PyQt6.QtWidgets import QProgressBar
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt
from PyQt6.QtCore import QVariantAnimation
from PyQt6.QtWidgets import QGraphicsDropShadowEffect


class StatusPanel(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        # EAR progress and value
        self.ear_bar = QProgressBar()
        self.ear_bar.setRange(0, 1000)
        self.ear_bar.setValue(0)
        self.ear_bar.setTextVisible(True)

        self.status = QLabel("Status : OPEN")

        # Large symbol indicator (dot/dash)
        self.symbol = QLabel("")
        self.symbol.setObjectName("bigSymbol")
        self.symbol.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.symbol.setFont(QFont("Segoe UI", 32, QFont.Weight.Bold))

        # Visual effects: pulsing animation and glow
        self._shadow = QGraphicsDropShadowEffect(self)
        self._shadow.setBlurRadius(0)
        self._shadow.setOffset(0, 0)
        self.symbol.setGraphicsEffect(self._shadow)

        self._pulse = QVariantAnimation(self)
        self._pulse.setStartValue(24)
        self._pulse.setEndValue(40)
        self._pulse.setDuration(350)
        # Loop while a symbol is active; stop when symbol clears
        self._pulse.setLoopCount(-1)
        self._pulse.valueChanged.connect(self._on_pulse)

        self.buffer = QLabel("Current Buffer :")
        self.letter = QLabel("Current Letter :")

        layout.addWidget(self.ear_bar)
        layout.addWidget(self.status)
        layout.addWidget(self.symbol)
        layout.addWidget(self.buffer)
        layout.addWidget(self.letter)

        layout.addStretch()

        self.setLayout(layout)

    def update_status(
        self,
        ear,
        status,
        symbol,
        buffer,
        letter,
    ):

        # Update EAR progress (scaled to 0-1 range -> 0-1000)
        try:
            val = max(0.0, min(1.0, float(ear)))
        except Exception:
            val = 0.0

        self.ear_bar.setValue(int(val * 1000))
        self.ear_bar.setFormat(f"EAR: {ear:.3f}")

        # Color the ear bar from green (low) to yellow (mid) to red (high)
        try:
            v = val
            if v < 0.5:
                # green -> yellow
                t = v / 0.5
                r = int(126 + (255 - 126) * t)
                g = int(231 - (231 - 215) * t)
                b = int(135 - (135 - 0) * t)
            else:
                # yellow -> red
                t = (v - 0.5) / 0.5
                r = int(255)
                g = int(215 - (215 - 60) * t)
                b = int(0)

            color = f"#{r:02x}{g:02x}{b:02x}"
            self.ear_bar.setStyleSheet(f"QProgressBar::chunk {{ background: {color}; border-radius: 8px; }}")
        except Exception:
            pass

        self.status.setText(f"Status : {status}")

        # symbol is expected to be '.' or '-'; show a friendly glyph
        glyph = ""
        if symbol == ".":
            glyph = "•"
            self.symbol.setStyleSheet("color: #ffd166;")
            self._start_pulse(QColor("#ffd166"))
        elif symbol == "-":
            glyph = "—"
            self.symbol.setStyleSheet("color: #7ee787;")
            self._start_pulse(QColor("#7ee787"))
        else:
            glyph = ""
            self.symbol.setStyleSheet("color: #cbd5e1;")
            self._stop_pulse()

        self.symbol.setText(glyph)

        self.buffer.setText(f"Current Buffer : {buffer}")

        self.letter.setText(f"Current Letter : {letter}")

    def _on_pulse(self, value):
        try:
            size = int(value)
            f = self.symbol.font()
            f.setPointSize(size)
            self.symbol.setFont(f)
            # map size to blur radius for glow
            blur = max(0, (size - 24) * 2)
            self._shadow.setBlurRadius(blur)
        except Exception:
            pass

    def _start_pulse(self, color: QColor):
        # set glow color
        self._shadow.setColor(color)
        # restart animation
        self._pulse.stop()
        self._pulse.start()

    def _stop_pulse(self):
        self._pulse.stop()
        # reset font and shadow
        f = self.symbol.font()
        f.setPointSize(32)
        self.symbol.setFont(f)
        self._shadow.setBlurRadius(0)