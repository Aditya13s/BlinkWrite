import cv2

from camera.webcam import Webcam

from vision.face_landmarker import FaceLandmarkerService
from vision.eye_detector import EyeDetector
from vision.eye_renderer import EyeRenderer
from vision.ear import EARCalculator
from vision.blink_detector import BlinkDetector
from vision.blink_state_machine import BlinkStateMachine

from morse.classifier import MorseClassifier
from morse.buffer import MorseBuffer
from morse.timeout import MorseTimeout
from morse.word_timeout import WordTimeout
from morse.decoder import MorseDecoder
from morse.text_buffer import TextBuffer


class BlinkWriteApp:

    def log(self, *args, **kwargs):
        if self.debug:
            print(*args, **kwargs)
    
    def __init__(self):
        self.debug = True
        # -----------------------------
        # Camera
        # -----------------------------
        self.webcam = Webcam()

        # -----------------------------
        # Vision
        # -----------------------------
        self.detector = FaceLandmarkerService()

        self.eye_detector = EyeDetector()
        self.eye_renderer = EyeRenderer()

        self.blink_detector = BlinkDetector()
        self.state_machine = BlinkStateMachine()

        # -----------------------------
        # Morse
        # -----------------------------
        self.classifier = MorseClassifier()

        self.buffer = MorseBuffer()
        self.timeout = MorseTimeout()
        self.word_timeout = WordTimeout()

        self.decoder = MorseDecoder()
        self.text_buffer = TextBuffer()

        # -----------------------------
        # Runtime State
        # -----------------------------
        self.current_frame = None

        self.current_ear = 0.0
        self.current_status = "OPEN"

        self.current_symbol = ""
        self.current_buffer = ""

        self.current_letter = ""
        self.current_text = ""
        self.clear_generation = 0

    # ==========================================================
    # Main Loop
    # ==========================================================

    def run(self):
        try:
            while True:
                frame = self.process_next_frame()
                if frame is None:
                    break

        finally:
            self.cleanup()

    def process_next_frame(self):
        frame = self.webcam.read()

        if frame is None:
            return None

        return self.process_frame(frame)

    # ==========================================================
    # Frame Processing
    # ==========================================================

    def process_frame(self, frame):

        result = self.detector.detect(frame)

        # DEBUG: verify current text on every frame
        self.log(
            f"STATE TEXT: {self.current_text!r}",
        )

        if not result.face_landmarks:
            self.current_status = "NO FACE"
            self.current_frame = frame
            return self.current_frame

        face = result.face_landmarks[0]

        ear = self.calculate_ear(face)

        self.process_blink(ear)

        self.process_morse()

        frame = self.draw_eyes(frame, face)
        self.current_frame = frame
        return frame

    # ==========================================================
    # EAR
    # ==========================================================

    def calculate_ear(self, face):

        left = self.eye_detector.get_left_ear_points(face)
        right = self.eye_detector.get_right_ear_points(face)

        left_ear = EARCalculator.calculate(left)
        right_ear = EARCalculator.calculate(right)

        return (left_ear + right_ear) / 2

    # ==========================================================
    # Blink Processing
    # ==========================================================

    def process_blink(self, ear):

        self.current_ear = ear

        is_blinking = self.blink_detector.is_blinking(ear)

        blink_duration = self.state_machine.update(is_blinking)

        self.current_status = "BLINK" if is_blinking else "OPEN"

        self.log(f"EAR: {self.current_ear:.3f} | {self.current_status}",end="\r")

        if blink_duration is None:
            return

        symbol = self.classifier.classify(blink_duration)
        self.current_symbol = symbol
        self.buffer.add(symbol)
        self.current_buffer = self.buffer.get()
        self.timeout.symbol_added()
        self.word_timeout.symbol_added()
        self.log(f"\nBlink: {symbol} | Buffer: {self.current_buffer}")

    # ==========================================================
    # Morse Processing
    # ==========================================================

    def process_morse(self):

        # ----------------------------------------------------------
        # Decode letter
        # ----------------------------------------------------------

        if self.timeout.should_decode():

            code = self.buffer.get()

            if code:

                letter = self.decoder.decode(code)

                if letter:

                    self.current_letter = letter

                    self.text_buffer.add(letter)

                    self.current_text = self.text_buffer.get()

                    self.print_status()

                # Always clear Morse buffer after decoding
                self.buffer.clear()
                self.current_buffer = ""
                self.current_symbol = ""

            self.timeout.reset()

        # ----------------------------------------------------------
        # Add space
        # ----------------------------------------------------------

        if self.word_timeout.should_add_space():

            # Only add a space if we actually have text
            if self.current_text:

                self.text_buffer.add_space()

                self.current_text = self.text_buffer.get()

                self.log(
                    f"\nTyped Text : {self.current_text}"
                )

            self.word_timeout.reset()

    # ==========================================================
    # Rendering
    # ==========================================================

    def draw_eyes(self, frame, face):

        left_eye = self.eye_detector.get_left_eye(face)
        right_eye = self.eye_detector.get_right_eye(face)

        frame = self.eye_renderer.draw_eye(frame, left_eye)
        frame = self.eye_renderer.draw_eye(frame, right_eye)

        return frame

    # ==========================================================
    # Console Output
    # ==========================================================

    def print_status(self):

        self.log("\n==============================")
        self.log(f"Decoded Letter : {self.current_letter}")
        self.log(f"Current Symbol : {self.current_symbol}")
        self.log(f"Current Buffer : {self.current_buffer}")
        self.log(f"Typed Text     : {self.current_text}")
        self.log("==============================")

    def clear_text(self):
        """Completely reset all typing and Morse state."""

        # Change generation so any pending input belongs
        # to the old session and must be ignored.
        self.clear_generation += 1

        self.text_buffer.clear()
        self.current_text = ""

        self.buffer.clear()
        self.current_buffer = ""

        self.current_symbol = ""
        self.current_letter = ""

        self.timeout.reset()
        self.word_timeout.reset()

        self.current_status = "OPEN"

        print(">>> FULL CLEAR <<<")

    # ==========================================================
    # Cleanup
    # ==========================================================

    def cleanup(self):
        self.webcam.release()
        cv2.destroyAllWindows()

    @property
    def frame(self):
        return self.current_frame

    @property
    def typed_text(self):
        return self.current_text

    @property
    def current_state(self):
        return {
            "ear": self.current_ear,
            "status": self.current_status,
            "symbol": self.current_symbol,
            "buffer": self.current_buffer,
            "letter": self.current_letter,
            "text": self.current_text,
        }