from PyQt6.QtWidgets import (
    QWidget,
    QTextEdit,
    QVBoxLayout,
    QLabel,
    QHBoxLayout,
    QPushButton,
    QFrame,
    QGraphicsDropShadowEffect,
    QScrollArea,
    QTextBrowser,
    QApplication,
    QStyle,
)
from PyQt6.QtGui import (
    QFont,
    QGuiApplication,
)
from PyQt6.QtCore import (
    QTimer,
    Qt,
)

from morse.decoder import MORSE_CODE


class TextPanel(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("textPanel")

        # =========================================================
        # STATE
        # =========================================================

        self._typing_timer = None
        self._typing_index = 0
        self._typing_src = ""
        self._typing_appended = ""

        self._caret_visible = False

        # =========================================================
        # MAIN LAYOUT
        # =========================================================

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        # =========================================================
        # HEADER
        # =========================================================

        header_row = QHBoxLayout()
        header_row.setSpacing(10)

        header = QLabel("Decoded Text")
        header.setObjectName("textPanelTitle")

        subtitle = QLabel("Live Morse output")
        subtitle.setObjectName("textPanelSubtitle")

        title_column = QVBoxLayout()
        title_column.setSpacing(2)
        title_column.addWidget(header)
        title_column.addWidget(subtitle)

        self.char_count = QLabel("0 characters")
        self.char_count.setObjectName("characterCount")
        self.char_count.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        header_row.addLayout(title_column)
        header_row.addStretch()
        header_row.addWidget(self.char_count)

        layout.addLayout(header_row)

        # =========================================================
        # TEXT CONTAINER
        # =========================================================

        container = QFrame()
        container.setObjectName("textContainer")

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(22)
        shadow.setOffset(0, 5)
        shadow.setColor(Qt.GlobalColor.black)
        container.setGraphicsEffect(shadow)

        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(18, 18, 18, 14)
        container_layout.setSpacing(12)

        # =========================================================
        # CURRENT SYMBOL BAR
        # =========================================================

        symbol_row = QHBoxLayout()
        symbol_row.setSpacing(10)

        symbol_title = QLabel("CURRENT SYMBOL")
        symbol_title.setObjectName("symbolTitle")

        self.current_symbol = QLabel("—")
        self.current_symbol.setObjectName("currentSymbol")
        self.current_symbol.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        symbol_row.addWidget(symbol_title)
        symbol_row.addStretch()
        symbol_row.addWidget(self.current_symbol)

        container_layout.addLayout(symbol_row)

        # =========================================================
        # LARGE TEXT EDITOR
        # =========================================================

        self.editor = QTextEdit()
        self.editor.setObjectName("decodedText")

        self.editor.setReadOnly(True)

        # Very large and readable text.
        text_font = QFont("Fira Code", 26)
        text_font.setStyleHint(QFont.StyleHint.Monospace)
        text_font.setWeight(QFont.Weight.Medium)

        self.editor.setFont(text_font)

        self.editor.setPlaceholderText(
            "Start blinking to compose text..."
        )

        self.editor.setLineWrapMode(
            QTextEdit.LineWrapMode.WidgetWidth
        )

        self.editor.setMinimumHeight(300)

        # Make the text area pleasant to use.
        self.editor.setAcceptRichText(False)

        container_layout.addWidget(
            self.editor,
            stretch=1,
        )

        # =========================================================
        # ACTION BUTTONS
        # =========================================================

        actions = QHBoxLayout()
        actions.setSpacing(8)

        self.info_btn = QPushButton("Info")
        self.copy_btn = QPushButton("Copy")
        self.undo_btn = QPushButton("Undo")
        self.clear_btn = QPushButton("Clear")

        self.info_btn.setObjectName("textActionButton")
        self.copy_btn.setObjectName("textActionButton")
        self.clear_btn.setObjectName("dangerActionButton")

        self.info_btn.setMinimumHeight(42)
        self.copy_btn.setMinimumHeight(42)
        self.clear_btn.setMinimumHeight(42)

        self.info_btn.setMinimumWidth(90)
        self.copy_btn.setMinimumWidth(90)
        self.clear_btn.setMinimumWidth(90)

        actions.addStretch()
        actions.addWidget(self.info_btn)
        actions.addWidget(self.copy_btn)
        actions.addWidget(self.clear_btn)

        container_layout.addLayout(actions)

        layout.addWidget(container)

        # =========================================================
        # INFORMATION PANEL
        # =========================================================

        self.info_scroll = QScrollArea()
        self.info_scroll.setObjectName("infoScroll")

        self.info_scroll.setWidgetResizable(True)
        self.info_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.info_area = QFrame()
        self.info_area.setObjectName("infoArea")

        info_layout = QVBoxLayout(self.info_area)
        info_layout.setContentsMargins(18, 18, 18, 18)
        info_layout.setSpacing(10)

        info_header = QLabel("Morse Reference")
        info_header.setObjectName("infoTitle")

        info_subtitle = QLabel(
            "Blink patterns, keyboard shortcuts, and Morse codes"
        )
        info_subtitle.setObjectName("infoSubtitle")

        self.info_browser = QTextBrowser()
        self.info_browser.setReadOnly(True)
        self.info_browser.setOpenExternalLinks(False)
        self.info_browser.setObjectName("infoBrowser")

        info_font = QFont("Fira Code", 12)
        info_font.setStyleHint(QFont.StyleHint.Monospace)
        self.info_browser.setFont(info_font)

        self._populate_morse_reference()

        info_layout.addWidget(info_header)
        info_layout.addWidget(info_subtitle)
        info_layout.addWidget(self.info_browser)

        self.info_scroll.setWidget(self.info_area)
        self.info_scroll.setMinimumHeight(220)

        layout.addWidget(self.info_scroll)

        # =========================================================
        # BUTTON SIGNALS
        # =========================================================

        self.copy_btn.clicked.connect(
            self._copy_text
        )

        self.clear_btn.clicked.connect(
            self._clear_text
        )

        self.info_btn.clicked.connect(
            self._toggle_info
        )

        # =========================================================
        # BUTTON ICONS
        # =========================================================

        style = QApplication.style()

        if style is not None:

            self.copy_btn.setIcon(
                style.standardIcon(
                    QStyle.StandardPixmap.SP_DialogSaveButton
                )
            )

            self.clear_btn.setIcon(
                style.standardIcon(
                    QStyle.StandardPixmap.SP_DialogCloseButton
                )
            )

            self.info_btn.setIcon(
                style.standardIcon(
                    QStyle.StandardPixmap.SP_MessageBoxInformation
                )
            )

        # =========================================================
        # KEYBOARD SHORTCUTS
        # =========================================================

        self.copy_btn.setShortcut("Ctrl+C")
        self.clear_btn.setShortcut("Ctrl+L")
        self.info_btn.setShortcut("Ctrl+I")

        # =========================================================
        # CARET
        # =========================================================

        self.caret = QFrame(
            parent=self.editor.viewport()
        )

        self.caret.setObjectName("editorCaret")

        self.caret.setFixedWidth(4)
        self.caret.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.caret.hide()

        self._caret_timer = QTimer(self)
        self._caret_timer.setInterval(450)

        self._caret_timer.timeout.connect(
            self._toggle_caret
        )

        self._caret_timer.start()

        # =========================================================
        # INITIAL STATE
        # =========================================================

        self.info_scroll.hide()
        self.current_symbol.setText("—")

    # =============================================================
    # MORSE REFERENCE
    # =============================================================

    def _populate_morse_reference(self):

        reverse = {
            value: key
            for key, value in MORSE_CODE.items()
        }

        letters = []
        numbers = []
        punctuation = []

        for character, code in sorted(
            reverse.items()
        ):

            if character.isalpha():
                letters.append(
                    f"{character:<4} {code}"
                )

            elif character.isdigit():
                numbers.append(
                    f"{character:<4} {code}"
                )

            else:
                punctuation.append(
                    f"{character:<4} {code}"
                )

        content = []

        content.append(
            "HOW TO USE\n"
            "──────────\n"
            "• Short blink  →  DOT      .\n"
            "• Long blink   →  DASH     -\n"
            "• Pause        →  next symbol / letter\n"
            "• Longer pause →  next word\n"
        )

        content.append(
            "KEYBOARD SHORTCUTS\n"
            "──────────────────\n"
            "Ctrl+C    Copy text\n"
            "Ctrl+L    Clear text\n"
            "Ctrl+I    Toggle this information panel\n"
            "Ctrl+T    Toggle dark / light theme\n"
            "Ctrl+M    Toggle animations\n"
        )

        content.append(
            "AUDIO FEEDBACK\n"
            "───────────────\n"
            "DOT       Short beep\n"
            "DASH      Double short beep\n"
        )

        content.append(
            "LETTERS\n"
            "───────\n"
            + "\n".join(letters)
        )

        content.append(
            "NUMBERS\n"
            "───────\n"
            + "\n".join(numbers)
        )

        content.append(
            "PUNCTUATION\n"
            "───────────\n"
            + "\n".join(punctuation)
        )

        self.info_browser.setPlainText(
            "\n\n".join(content)
        )

    # =============================================================
    # UPDATE TEXT
    # =============================================================

    def update_text(self, text):

        # Stop any previous animation.
        self._stop_typing_animation()

        self.editor.setPlainText(text)

        # Character count.
        count = len(text)

        self.char_count.setText(
            f"{count} character"
            + ("" if count == 1 else "s")
        )

        # Move cursor to the end.
        cursor = self.editor.textCursor()

        cursor.movePosition(
            cursor.MoveOperation.End
        )

        self.editor.setTextCursor(cursor)

        self._update_overlay_caret()

    # =============================================================
    # TYPEWRITER ANIMATION
    # =============================================================

    def typewriter_animate(
        self,
        old_text: str,
        new_text: str,
        interval_ms: int = 24,
    ):

        """
        Animate only newly appended characters.

        If the text changed in a non-appending way,
        update immediately.
        """

        if not new_text.startswith(old_text):

            self.update_text(new_text)
            return

        appended = new_text[
            len(old_text):
        ]

        if not appended:
            return

        self._stop_typing_animation()

        self._typing_index = 0
        self._typing_src = old_text
        self._typing_appended = appended

        self.caret.show()
        self._caret_visible = True

        self._typing_timer = QTimer(self)

        self._typing_timer.setInterval(
            interval_ms
        )

        self._typing_timer.timeout.connect(
            self._typewriter_step
        )

        self._typing_timer.start()

    def _typewriter_step(self):

        if self._typing_timer is None:
            return

        self._typing_index += 1

        current = (
            self._typing_src
            + self._typing_appended[
                :self._typing_index
            ]
        )

        self._set_text_without_animation(
            current
        )

        if (
            self._typing_index
            >= len(self._typing_appended)
        ):

            self._stop_typing_animation()

    def _set_text_without_animation(
        self,
        text,
    ):

        self.editor.setPlainText(text)

        count = len(text)

        self.char_count.setText(
            f"{count} character"
            + ("" if count == 1 else "s")
        )

        cursor = self.editor.textCursor()

        cursor.movePosition(
            cursor.MoveOperation.End
        )

        self.editor.setTextCursor(cursor)

        self._update_overlay_caret()

    def _stop_typing_animation(self):

        if self._typing_timer is not None:

            try:
                self._typing_timer.stop()
                self._typing_timer.deleteLater()
            except Exception:
                pass

        self._typing_timer = None

    # =============================================================
    # COPY
    # =============================================================

    def _copy_text(self):

        try:

            text = self.editor.toPlainText()

            if not text:
                return

            clipboard = (
                QGuiApplication.clipboard()
            )

            clipboard.setText(text)

            self.copy_btn.setText("Copied!")

            QTimer.singleShot(
                1200,
                lambda: self.copy_btn.setText(
                    "Copy"
                ),
            )

        except Exception as exc:

            print(
                f"Copy error: {exc}"
            )

    # =============================================================
    # CLEAR
    # =============================================================

    def _clear_text(self):
        """Clear the visible text and reset the typing state."""

        # Stop any typewriter animation
        self._stop_typing_animation()

        # Clear the editor
        self.editor.clear()

        # Reset character count
        self.char_count.setText("0 characters")

        # Reset current Morse symbol
        self.current_symbol.setText("—")

        # Reset typewriter state
        self._typing_src = ""
        self._typing_appended = ""
        self._typing_index = 0

        # Reset caret
        self._caret_visible = True
        self._update_overlay_caret()

    # =============================================================
    # INFO
    # =============================================================

    def _toggle_info(self):

        visible = self.info_scroll.isVisible()

        self.info_scroll.setVisible(
            not visible
        )

        self.info_btn.setText(
            "Hide Info"
            if not visible
            else "Info"
        )

    # =============================================================
    # CURRENT MORSE SYMBOL
    # =============================================================

    def set_current_symbol(
        self,
        symbol,
    ):

        if symbol in (".", "-"):

            self.current_symbol.setText(
                symbol
            )

        else:

            self.current_symbol.setText(
                "—"
            )

    # =============================================================
    # CARET
    # =============================================================

    def _toggle_caret(self):

        try:

            self._caret_visible = (
                not self._caret_visible
            )

            self.caret.setVisible(
                self._caret_visible
            )

            if self._caret_visible:
                self._update_overlay_caret()

        except Exception:
            pass

    def _update_overlay_caret(self):

        try:

            rect = self.editor.cursorRect()

            height = max(
                rect.height() + 4,
                24,
            )

            self.caret.setFixedHeight(
                height
            )

            self.caret.move(
                rect.x(),
                rect.y() - 2,
            )

            if not self._caret_visible:

                self.caret.show()

                self._caret_visible = True

        except Exception:
            pass

    # =============================================================
    # RESIZE
    # =============================================================

    def resizeEvent(self, event):

        super().resizeEvent(event)

        self._update_overlay_caret()