import cv2


class EyeRenderer:

    def draw_eye(self, frame, eye):

        h, w, _ = frame.shape

        for point in eye:

            x = int(point.x * w)
            y = int(point.y * h)

            cv2.circle(
                frame,
                (x, y),
                2,
                (0, 0, 255),
                -1,
            )

        return frame