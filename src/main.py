import cv2

from camera.webcam import Webcam
from vision.face_landmarker import FaceLandmarkerService
from vision.renderer import FaceRenderer
from vision.eye_detector import EyeDetector
from vision.eye_renderer import EyeRenderer
from vision.ear import EARCalculator
from vision.blink_detector import BlinkDetector

def main():

    webcam = Webcam()

    detector = FaceLandmarkerService()

    renderer = FaceRenderer()

    eye_detector = EyeDetector()
    eye_renderer = EyeRenderer()

    blink_detector = BlinkDetector()

    while True:

        frame = webcam.read()

        if frame is None:
            break

        result = detector.detect(frame)

        if result.face_landmarks:

            face = result.face_landmarks[0]

            left = eye_detector.get_left_ear_points(face)
            right = eye_detector.get_right_ear_points(face)

            left_ear = EARCalculator.calculate(left)
            right_ear = EARCalculator.calculate(right)

            ear = (left_ear + right_ear) / 2

            if blink_detector.is_blinking(ear):
                status = "BLINK"
            else:
                status = "OPEN"

            print(f"EAR: {ear:.3f} | {status}", end="\r")

            left_eye = eye_detector.get_left_eye(face)
            right_eye = eye_detector.get_right_eye(face)

            frame = eye_renderer.draw_eye(frame, left_eye)
            frame = eye_renderer.draw_eye(frame, right_eye)

        # frame = renderer.draw_landmarks(
        #     frame,
        #     result,
        # )

        cv2.imshow("BlinkWrite", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    webcam.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()