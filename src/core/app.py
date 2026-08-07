import cv2

from camera.webcam import Webcam
from morse.buffer import MorseBuffer
from morse.classifier import MorseClassifier
from morse.decoder import MorseDecoder
from morse.text_buffer import TextBuffer
from morse.timeout import MorseTimeout
from morse.word_timeout import WordTimeout
from vision.blink_detector import BlinkDetector
from vision.blink_state_machine import BlinkStateMachine
from vision.ear import EARCalculator
from vision.eye_detector import EyeDetector
from vision.eye_renderer import EyeRenderer
from vision.face_landmarker import FaceLandmarkerService


class BlinkWriteApp:

    def __init__(self):

        self.webcam = Webcam()

        self.detector = FaceLandmarkerService()

        self.eye_detector = EyeDetector()
        self.eye_renderer = EyeRenderer()

        self.blink_detector = BlinkDetector()
        self.state_machine = BlinkStateMachine()

        self.classifier = MorseClassifier()
        self.buffer = MorseBuffer()

        self.timeout = MorseTimeout()
        self.decoder = MorseDecoder()

        self.text_buffer = TextBuffer()

        self.word_timeout = WordTimeout()

    def cleanup(self):
        self.webcam.release()
        cv2.destroyAllWindows()

    def draw(self, frame):
        cv2.imshow("BlinkWrite", frame)
        return cv2.waitKey(1) & 0xFF

    def run(self):
        while True:
            frame = self.webcam.read()
            if frame is None:
                break
            self.draw(frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
        self.cleanup()