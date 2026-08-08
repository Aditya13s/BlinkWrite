from PyQt6.QtWidgets import QWidget
from PyQt6.QtWidgets import QLabel
from PyQt6.QtWidgets import QVBoxLayout


class StatusPanel(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        self.ear = QLabel("EAR : 0.00")
        self.status = QLabel("Status : OPEN")
        self.symbol = QLabel("Current Symbol :")
        self.buffer = QLabel("Current Buffer :")
        self.letter = QLabel("Current Letter :")

        layout.addWidget(self.ear)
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

        self.ear.setText(
            f"EAR : {ear:.3f}"
        )

        self.status.setText(
            f"Status : {status}"
        )

        self.symbol.setText(
            f"Current Symbol : {symbol}"
        )

        self.buffer.setText(
            f"Current Buffer : {buffer}"
        )

        self.letter.setText(
            f"Current Letter : {letter}"
        )