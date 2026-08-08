import sys

from PyQt6.QtWidgets import QApplication

from ui import MainWindow


def main():

    qt = QApplication(sys.argv)

    window = MainWindow()

    window.show()

    sys.exit(qt.exec())


if __name__ == "__main__":
    main()