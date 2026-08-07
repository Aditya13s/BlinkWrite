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
# from vision.renderer import FaceRenderer


def main():
    webcam = Webcam()

    detector = FaceLandmarkerService()

    eye_detector = EyeDetector()
    eye_renderer = EyeRenderer()

    blink_detector = BlinkDetector()
    state_machine = BlinkStateMachine()

    classifier = MorseClassifier()
    buffer = MorseBuffer()
    timeout = MorseTimeout()
    decoder = MorseDecoder()

    text_buffer = TextBuffer()

    word_timeout = WordTimeout()

    # renderer = FaceRenderer()

    while True:

        frame = webcam.read()

        if frame is None:
            break

        result = detector.detect(frame)

        if result.face_landmarks:

            face = result.face_landmarks[0]

            # -------------------------
            # EAR Calculation
            # -------------------------
            left = eye_detector.get_left_ear_points(face)
            right = eye_detector.get_right_ear_points(face)

            left_ear = EARCalculator.calculate(left)
            right_ear = EARCalculator.calculate(right)

            ear = (left_ear + right_ear) / 2

            # -------------------------
            # Blink Detection
            # -------------------------
            is_blinking = blink_detector.is_blinking(ear)

            blink_duration = state_machine.update(is_blinking)

            status = "BLINK" if is_blinking else "OPEN"

            print(
                f"EAR: {ear:.3f} | {status}",
                end="\r",
            )

            # -------------------------
            # Morse Classification
            # -------------------------
            if blink_duration is not None:

                symbol = classifier.classify(blink_duration)

                buffer.add(symbol)

                timeout.symbol_added()
                word_timeout.symbol_added()

                print(
                    f"\nBlink: {symbol} | Buffer: {buffer.get()}"
                )

            # -------------------------
            # Decode Letter After Pause
            # -------------------------
            if timeout.should_decode():

                code = buffer.get()

                if code:

                    letter = decoder.decode(code)

                    text_buffer.add(letter)

                    print(
                        "\n===================="
                    )

                    print(f"Decoded Letter : {letter}")

                    print(f"Typed Text    : {text_buffer.get()}")

                    print(
                        "===================="
                    )

                    buffer.clear()

                timeout.last_symbol_time = None

                if word_timeout.should_add_space():

                    text_buffer.add_space()

                    print(
                        f"\nTyped : {text_buffer.get()}"
                    )

                    word_timeout.reset()

            # -------------------------
            # Draw Eyes
            # -------------------------
            left_eye = eye_detector.get_left_eye(face)
            right_eye = eye_detector.get_right_eye(face)

            frame = eye_renderer.draw_eye(frame, left_eye)
            frame = eye_renderer.draw_eye(frame, right_eye)

            # Uncomment if you want to draw all face landmarks
            # frame = renderer.draw_landmarks(frame, result)

        cv2.imshow("BlinkWrite", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

    webcam.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()