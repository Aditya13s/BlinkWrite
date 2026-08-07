import cv2

from camera.webcam import Webcam
from vision.face_landmarker import FaceLandmarkerService
from vision.renderer import FaceRenderer

def main():

    webcam = Webcam()

    detector = FaceLandmarkerService()

    renderer = FaceRenderer()

    while True:

        frame = webcam.read()

        if frame is None:
            break

        result = detector.detect(frame)

        frame = renderer.draw_landmarks(
            frame,
            result,
        )

        cv2.imshow("BlinkWrite", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    webcam.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()