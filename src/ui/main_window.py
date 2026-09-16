from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QApplication,
    QPushButton,
    QStyle,
)
from PyQt6.QtGui import (
    QFont,
    QIcon,
    QShortcut,
    QKeySequence,
    QColor,
)
from PyQt6.QtCore import QTimer

from core.app import BlinkWriteApp
from ui.camera_widget import CameraWidget
from ui.status_panel import StatusPanel
from ui.text_panel import TextPanel


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        # ---------------------------------------------------------
        # Application
        # ---------------------------------------------------------
        self.app = BlinkWriteApp()

        self.setWindowTitle("BlinkWrite")
        self.resize(1400, 850)
        self.setMinimumSize(1100, 700)

        # ---------------------------------------------------------
        # UI state
        # ---------------------------------------------------------
        self.animations_enabled = True
        self._theme = "dark"

        self._prev_text = ""
        self._prev_symbol = ""

        # Keep shortcut objects alive
        self.shortcuts = []

        # ---------------------------------------------------------
        # Global application styling
        # ---------------------------------------------------------
        qt = QApplication.instance()

        if qt is not None:
            qt.setFont(QFont("Inter", 11))
            qt.setStyleSheet(self._app_stylesheet())

        # ---------------------------------------------------------
        # Central widget
        # ---------------------------------------------------------
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        # Main root layout
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(24, 20, 24, 24)
        root_layout.setSpacing(18)

        # ---------------------------------------------------------
        # Top toolbar
        # ---------------------------------------------------------
        top_layout = QHBoxLayout()
        top_layout.setSpacing(12)

        # Application title
        title = QPushButton("BlinkWrite")
        title.setObjectName("appTitle")
        title.setEnabled(False)

        # Theme button
        self.theme_btn = QPushButton("  Toggle Theme")
        self.theme_btn.setObjectName("toolbarButton")

        # Animation button
        self.anim_btn = QPushButton("  Animations: ON")
        self.anim_btn.setObjectName("toolbarButton")

        # Icons
        style = QApplication.style()

        if style is not None:
            self.theme_btn.setIcon(
                style.standardIcon(
                    QStyle.StandardPixmap.SP_TitleBarMenuButton
                )
            )

            self.anim_btn.setIcon(
                style.standardIcon(
                    QStyle.StandardPixmap.SP_MediaPlay
                )
            )

        # Button actions
        self.theme_btn.clicked.connect(self._toggle_theme)
        self.anim_btn.clicked.connect(self._toggle_animations)

        # Toolbar
        top_layout.addWidget(title)
        top_layout.addStretch()
        top_layout.addWidget(self.theme_btn)
        top_layout.addWidget(self.anim_btn)

        root_layout.addLayout(top_layout)

        # ---------------------------------------------------------
        # Main content
        # ---------------------------------------------------------
        main_layout = QHBoxLayout()
        main_layout.setSpacing(20)

        # Camera
        self.camera = CameraWidget()

        self.camera.setMinimumWidth(350)
        self.camera.setMaximumWidth(550)

        # Right side
        right_layout = QVBoxLayout()
        right_layout.setSpacing(16)

        self.status = StatusPanel()
        self.text = TextPanel()

        right_layout.addWidget(self.status)
        right_layout.addWidget(self.text, stretch=1)

        # Camera takes more space
        main_layout.addWidget(
            self.camera,
            stretch=4,
        )

        # Right panel
        main_layout.addLayout(
            right_layout,
            stretch=6,
        )

        root_layout.addLayout(
            main_layout,
            stretch=1,
        )

        # ---------------------------------------------------------
        # Timer
        # ---------------------------------------------------------
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_ui)
        self.timer.start(30)

        # ---------------------------------------------------------
        # Keyboard shortcuts
        # ---------------------------------------------------------
        self._setup_shortcuts()

    # =============================================================
    # SHORTCUTS
    # =============================================================

    def _setup_shortcuts(self):

        shortcut_theme = QShortcut(
            QKeySequence("Ctrl+T"),
            self,
        )
        shortcut_theme.activated.connect(
            self._toggle_theme
        )

        shortcut_animation = QShortcut(
            QKeySequence("Ctrl+M"),
            self,
        )
        shortcut_animation.activated.connect(
            self._toggle_animations
        )

        shortcut_info = QShortcut(
            QKeySequence("Ctrl+I"),
            self,
        )
        shortcut_info.activated.connect(
            self._toggle_info_panel
        )

        shortcut_copy = QShortcut(
            QKeySequence("Ctrl+C"),
            self,
        )
        shortcut_copy.activated.connect(
            self._copy_text
        )

        shortcut_clear = QShortcut(
            QKeySequence("Ctrl+L"),
            self,
        )
        shortcut_clear.activated.connect(
            self._clear_text
        )

        self.shortcuts.extend(
            [
                shortcut_theme,
                shortcut_animation,
                shortcut_info,
                shortcut_copy,
                shortcut_clear,
            ]
        )

    def _toggle_info_panel(self):

        try:
            widget = self.text.info_scroll

            widget.setVisible(
                not widget.isVisible()
            )

        except Exception:
            pass

    def _copy_text(self):

        try:
            self.text._copy_text()
        except Exception:
            pass

    def _clear_text(self):
        """Hard reset BlinkWrite typing state and UI."""

        print("\n========== CLEAR CLICKED ==========")

        # ---------------------------------------------------------
        # 1. Stop any text animation
        # ---------------------------------------------------------
        try:
            self.text._stop_typing_animation()
        except Exception:
            pass

        # ---------------------------------------------------------
        # 2. Clear the actual Morse buffer
        # ---------------------------------------------------------
        try:
            self.app.buffer.clear()
        except Exception as exc:
            print("Morse buffer clear error:", exc)

        # ---------------------------------------------------------
        # 3. Create a completely fresh TextBuffer
        # ---------------------------------------------------------
        try:
            from morse.text_buffer import TextBuffer
            self.app.text_buffer = TextBuffer()
        except Exception as exc:
            print("TextBuffer reset error:", exc)

        # ---------------------------------------------------------
        # 4. Reset ALL application text state
        # ---------------------------------------------------------
        self.app.current_text = ""
        self.app.current_buffer = ""
        self.app.current_letter = ""
        self.app.current_symbol = ""

        # ---------------------------------------------------------
        # 5. Reset Morse timers
        # ---------------------------------------------------------
        try:
            self.app.timeout.reset()
        except Exception as exc:
            print("Morse timeout reset error:", exc)

        try:
            self.app.word_timeout.reset()
        except Exception as exc:
            print("Word timeout reset error:", exc)

        # ---------------------------------------------------------
        # 6. Reset MainWindow state
        # ---------------------------------------------------------
        self._prev_text = ""
        self._prev_symbol = ""

        # ---------------------------------------------------------
        # 7. Clear visible TextPanel
        # ---------------------------------------------------------
        try:
            self.text._clear_text()
        except Exception as exc:
            print("Text panel clear error:", exc)

        # ---------------------------------------------------------
        # 8. Verify
        # ---------------------------------------------------------
        print(
            "TextBuffer:",
            repr(self.app.text_buffer.get())
        )

        print(
            "current_text:",
            repr(self.app.current_text)
        )

        print(
            "current_buffer:",
            repr(self.app.current_buffer)
        )

        print(
            "current_letter:",
            repr(self.app.current_letter)
        )

        print(
            "current_symbol:",
            repr(self.app.current_symbol)
        )

        print("===================================\n")

    # =============================================================
    # UI UPDATE
    # =============================================================

    def update_ui(self):

        try:
            frame = self.app.process_next_frame()
        except Exception as exc:
            print(f"Application processing error: {exc}")
            return

        if frame is None:
            return

        # ---------------------------------------------------------
        # Camera
        # ---------------------------------------------------------

        try:
            self.camera.update_frame(frame)
        except Exception as exc:
            print(f"Camera update error: {exc}")

        # ---------------------------------------------------------
        # Application state
        # ---------------------------------------------------------

        state = self.app.current_state

        if not state:
            return

        # ---------------------------------------------------------
        # Status panel
        # ---------------------------------------------------------

        try:
            self.status.update_status(
                state.get("ear", 0.0),
                state.get("status", ""),
                state.get("symbol", ""),
                state.get("buffer", ""),
                state.get("letter", ""),
            )
        except Exception as exc:
            print(f"Status update error: {exc}")

        # ---------------------------------------------------------
        # Camera glow
        # ---------------------------------------------------------

        try:

            ear_val = float(
                state.get("ear", 0.0)
            )

            if ear_val < 0.5:
                glow_color = QColor("#7ee787")
            else:
                glow_color = QColor("#ffd166")

            if self.animations_enabled:

                self.camera.set_glow_level(
                    ear_val,
                    color=glow_color,
                )

            else:

                self.camera.set_glow_level(0.0)

        except Exception:
            pass

        # ---------------------------------------------------------
        # Symbol animation
        # ---------------------------------------------------------

        symbol = state.get("symbol")

        try:
            self.text.set_current_symbol(symbol)
        except Exception:
            pass

        if (
            self.animations_enabled
            and symbol
            and symbol in (".", "-")
            and symbol != self._prev_symbol
        ):

            color = (
                QColor("#ffd166")
                if symbol == "."
                else QColor("#7ee787")
            )

            # Camera pulse
            try:
                self.camera.pulse_border(
                    color=color,
                    duration=300,
                )
            except Exception:
                pass

            # Audio feedback
            try:

                if symbol == ".":

                    QApplication.beep()

                else:

                    QApplication.beep()

                    QTimer.singleShot(
                        140,
                        QApplication.beep,
                    )

            except Exception:
                pass

        # ---------------------------------------------------------
        # Text update
        # ---------------------------------------------------------

        new_text = state.get("text", "")

        if new_text != self._prev_text:

            try:

                if self.animations_enabled:

                    self.text.typewriter_animate(
                        self._prev_text,
                        new_text,
                    )

                else:

                    self.text.update_text(
                        new_text
                    )

            except Exception:

                try:
                    self.text.update_text(
                        new_text
                    )
                except Exception:
                    pass

        # ---------------------------------------------------------
        # Track previous state
        # ---------------------------------------------------------

        self._prev_text = new_text
        self._prev_symbol = symbol

    # =============================================================
    # ANIMATIONS
    # =============================================================

    def _toggle_animations(self):

        self.animations_enabled = (
            not self.animations_enabled
        )

        state = (
            "ON"
            if self.animations_enabled
            else "OFF"
        )

        self.anim_btn.setText(
            f"  Animations: {state}"
        )

    # =============================================================
    # THEME
    # =============================================================

    def _toggle_theme(self):

        if self._theme == "dark":
            self._theme = "light"
        else:
            self._theme = "dark"

        qt = QApplication.instance()

        if qt is not None:

            qt.setStyleSheet(
                self._app_stylesheet(
                    self._theme
                )
            )

    # =============================================================
    # CLOSE
    # =============================================================

    def closeEvent(self, event):

        try:
            self.timer.stop()
        except Exception:
            pass

        try:
            self.app.cleanup()
        except Exception:
            pass

        event.accept()

    # =============================================================
    # STYLESHEET
    # =============================================================

    def _app_stylesheet(
        self,
        theme: str = "dark",
    ) -> str:

        if theme == "light":

            return """
            /* =====================================================
               GLOBAL
               ===================================================== */

            QWidget {
                background: #f4f7fb;
                color: #172033;
                font-family: "Inter", "Segoe UI", Arial;
                font-size: 11pt;
            }

            QMainWindow {
                background: #f4f7fb;
            }

            QWidget#centralWidget {
                background:
                    qlineargradient(
                        spread:pad,
                        x1:0,
                        y1:0,
                        x2:1,
                        y2:1,
                        stop:0 #f8fafc,
                        stop:1 #e8eef7
                    );
            }

            /* =====================================================
               APPLICATION TITLE
               ===================================================== */

            QPushButton#appTitle {
                background: transparent;
                border: none;
                color: #172033;
                font-size: 22pt;
                font-weight: 800;
                padding: 4px 8px;
            }

            QPushButton#appTitle:disabled {
                color: #172033;
            }

            /* =====================================================
               TOOLBAR BUTTONS
               ===================================================== */

            QPushButton#toolbarButton {
                background: #ffffff;
                color: #172033;
                border: 1px solid #d9e0ea;
                border-radius: 10px;
                padding: 11px 18px;
                min-height: 22px;
                font-size: 11pt;
                font-weight: 600;
            }

            QPushButton#toolbarButton:hover {
                background: #eef4fb;
                border: 1px solid #b9c8dc;
            }

            QPushButton#toolbarButton:pressed {
                background: #e1eaf5;
            }

            /* =====================================================
               LABELS
               ===================================================== */

            QLabel {
                font-size: 11pt;
            }

            QLabel#titleLabel {
                font-size: 22pt;
                font-weight: 800;
                color: #172033;
            }

            /* =====================================================
               TEXT EDIT
               ===================================================== */

            QTextEdit {
                background: #ffffff;
                color: #172033;
                border: 1px solid #d9e0ea;
                border-radius: 12px;
                padding: 16px;
                font-size: 17pt;
                font-weight: 500;
                selection-background-color: #cfe8df;
            }

            QTextEdit:focus {
                border: 2px solid #2fd7b7;
            }

            /* =====================================================
               PROGRESS BAR
               ===================================================== */

            QProgressBar {
                background: #e9eef5;
                border: 1px solid #d9e0ea;
                border-radius: 8px;
                text-align: center;
                color: #172033;
                min-height: 18px;
                font-size: 10pt;
                font-weight: 600;
            }

            QProgressBar::chunk {
                background:
                    qlineargradient(
                        x1:0,
                        y1:0,
                        x2:1,
                        y2:0,
                        stop:0 #2fd7b7,
                        stop:1 #7ee787
                    );
                border-radius: 7px;
            }

            /* =====================================================
               CAMERA
               ===================================================== */

            QLabel#cameraLabel {
                border-radius: 16px;
                background: #ffffff;
            }

            /* =====================================================
               SCROLLBARS
               ===================================================== */

            QScrollBar:vertical {
                background: transparent;
                width: 10px;
                margin: 4px;
            }

            QScrollBar::handle:vertical {
                background: #c5cfdd;
                border-radius: 5px;
                min-height: 30px;
            }

            QScrollBar::handle:vertical:hover {
                background: #9eacbf;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
            """

        # =========================================================
        # DARK THEME
        # =========================================================

        return """
        /* =========================================================
           GLOBAL
           ========================================================= */

        QWidget {
            background: #0b1220;
            color: #e6eef6;
            font-family: "Inter", "Segoe UI", Arial;
            font-size: 11pt;
        }

        QMainWindow {
            background: #0b1220;
        }

        QWidget#centralWidget {
            background:
                qlineargradient(
                    spread:pad,
                    x1:0,
                    y1:0,
                    x2:1,
                    y2:1,
                    stop:0 #101a2c,
                    stop:0.55 #0c1525,
                    stop:1 #071021
                );
        }

        /* =========================================================
           APPLICATION TITLE
           ========================================================= */

        QPushButton#appTitle {
            background: transparent;
            border: none;
            color: #ffffff;
            font-size: 22pt;
            font-weight: 800;
            padding: 4px 8px;
        }

        QPushButton#appTitle:disabled {
            color: #ffffff;
        }

        /* =========================================================
           TOOLBAR BUTTONS
           ========================================================= */

        QPushButton#toolbarButton {
            background: rgba(255, 255, 255, 0.055);
            color: #e6eef6;
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-radius: 10px;
            padding: 11px 18px;
            min-height: 22px;
            font-size: 11pt;
            font-weight: 600;
        }

        QPushButton#toolbarButton:hover {
            background: rgba(255, 255, 255, 0.10);
            border: 1px solid rgba(126, 231, 135, 0.35);
        }

        QPushButton#toolbarButton:pressed {
            background: rgba(126, 231, 135, 0.12);
        }

        /* =========================================================
           LABELS
           ========================================================= */

        QLabel {
            font-size: 11pt;
        }

        QLabel#titleLabel {
            font-size: 22pt;
            font-weight: 800;
            color: #ffffff;
        }

        /* =========================================================
           TEXT EDIT
           ========================================================= */

        QTextEdit {
            background: rgba(255, 255, 255, 0.045);
            color: #f4f8fc;
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-radius: 12px;
            padding: 16px;
            font-size: 17pt;
            font-weight: 500;
            selection-background-color: #235e52;
        }

        QTextEdit:focus {
            border: 2px solid #2fd7b7;
            background: rgba(255, 255, 255, 0.06);
        }

        /* =========================================================
           PROGRESS BAR
           ========================================================= */

        QProgressBar {
            background: rgba(255, 255, 255, 0.045);
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-radius: 8px;
            text-align: center;
            color: #e6eef6;
            min-height: 18px;
            font-size: 10pt;
            font-weight: 600;
        }

        QProgressBar::chunk {
            background:
                qlineargradient(
                    x1:0,
                    y1:0,
                    x2:1,
                    y2:0,
                    stop:0 #7ee787,
                    stop:1 #2fd7b7
                );
            border-radius: 7px;
        }

        /* =========================================================
           CAMERA
           ========================================================= */

        QLabel#cameraLabel {
            border-radius: 16px;
            background: #02050a;
        }

        /* =========================================================
           SCROLLBARS
           ========================================================= */

        QScrollBar:vertical {
            background: transparent;
            width: 10px;
            margin: 4px;
        }

        QScrollBar::handle:vertical {
            background: rgba(255, 255, 255, 0.18);
            border-radius: 5px;
            min-height: 30px;
        }

        QScrollBar::handle:vertical:hover {
            background: rgba(255, 255, 255, 0.30);
        }

        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {
            height: 0px;
        }

        /* =========================================================
           HORIZONTAL SCROLLBAR
           ========================================================= */

        QScrollBar:horizontal {
            background: transparent;
            height: 10px;
            margin: 4px;
        }

        QScrollBar::handle:horizontal {
            background: rgba(255, 255, 255, 0.18);
            border-radius: 5px;
            min-width: 30px;
        }

        QScrollBar::handle:horizontal:hover {
            background: rgba(255, 255, 255, 0.30);
        }

        QScrollBar::add-line:horizontal,
        QScrollBar::sub-line:horizontal {
            width: 0px;
        }
        """