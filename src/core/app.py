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

    def __init__(self):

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
        self.current_ear = 0.0
        self.current_status = "OPEN"
        self.current_symbol = ""
        self.current_letter = ""

    # ==========================================================
    # Main Loop
    # ==========================================================

    def run(self):

        while True:

            frame = self.webcam.read()

            if frame is None:
                break

            frame = self.process_frame(frame)

            key = self.draw(frame)

            if key == ord("q"):
                break

        self.cleanup()

    # ==========================================================
    # Frame Processing
    # ==========================================================

    def process_frame(self, frame):

        result = self.detector.detect(frame)

        if not result.face_landmarks:
            return frame

        face = result.face_landmarks[0]

        ear = self.calculate_ear(face)

        self.process_blink(ear)

        self.process_morse()

        frame = self.draw_eyes(frame, face)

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

        print(
            f"EAR: {self.current_ear:.3f} | {self.current_status}",
            end="\r"
        )

        if blink_duration is None:
            return

        symbol = self.classifier.classify(blink_duration)

        self.current_symbol = symbol

        self.buffer.add(symbol)

        self.timeout.symbol_added()
        self.word_timeout.symbol_added()

        print(
            f"\nBlink: {symbol} | Buffer: {self.buffer.get()}"
        )

    # ==========================================================
    # Morse Processing
    # ==========================================================

    def process_morse(self):

        # ---------- Decode Letter ----------

        if self.timeout.should_decode():

            code = self.buffer.get()

            if code:

                letter = self.decoder.decode(code)

                if letter:

                    self.current_letter = letter

                    self.text_buffer.add(letter)

                    self.print_status()

                    self.buffer.clear()

            self.timeout.reset()

        # ---------- Add Space ----------

        if self.word_timeout.should_add_space():

            self.text_buffer.add_space()

            self.word_timeout.reset()

            print(
                f"\nTyped Text : {self.text_buffer.get()}"
            )

    # ==========================================================
    # Rendering
    # ==========================================================

    def draw_eyes(self, frame, face):

        left_eye = self.eye_detector.get_left_eye(face)
        right_eye = self.eye_detector.get_right_eye(face)

        frame = self.eye_renderer.draw_eye(frame, left_eye)
        frame = self.eye_renderer.draw_eye(frame, right_eye)

        return frame

    def draw(self, frame):

        cv2.imshow("BlinkWrite", frame)

        return cv2.waitKey(1) & 0xFF

    # ==========================================================
    # Console Output
    # ==========================================================

    def print_status(self):

        print("\n==============================")
        print(f"Decoded Letter : {self.current_letter}")
        print(f"Current Symbol : {self.current_symbol}")
        print(f"Current Buffer : {self.buffer.get()}")
        print(f"Typed Text     : {self.text_buffer.get()}")
        print("==============================")

    # ==========================================================
    # Cleanup
    # ==========================================================

    def cleanup(self):

        self.webcam.release()

        cv2.destroyAllWindows()