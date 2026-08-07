from camera.webcam import Webcam
import cv2


def main():

    webcam = Webcam()

    while True:

        frame = webcam.read()

        if frame is None:
            break

        cv2.imshow("BlinkWrite", frame)

        if cv2.waitKey(1) == ord("q"):
            break

    webcam.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()