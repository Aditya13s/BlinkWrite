from PyQt6.QtWidgets import QWidget
from PyQt6.QtWidgets import QTextEdit
from PyQt6.QtWidgets import QVBoxLayout


class TextPanel(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        self.editor = QTextEdit()

        self.editor.setReadOnly(True)

        layout.addWidget(self.editor)

        self.setLayout(layout)

    def update_text(self, text):

        self.editor.setPlainText(text)