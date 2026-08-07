import cv2


class FaceRenderer:
    """Draws facial landmarks on frames."""

    def draw_landmarks(self, frame, detection_result):

        if not detection_result.face_landmarks:
            return frame

        h, w, _ = frame.shape

        for face in detection_result.face_landmarks:

            for landmark in face:

                x = int(landmark.x * w)
                y = int(landmark.y * h)

                cv2.circle(
                    frame,
                    (x, y),
                    1,
                    (0, 255, 0),
                    -1,
                )

        return frame