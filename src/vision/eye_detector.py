"""
Eye landmark extraction.

This module is responsible for extracting only the
landmarks that belong to the eyes.
"""

LEFT_EYE = [
    33, 7, 163, 144, 145, 153,
    154, 155, 133, 173, 157,
    158, 159, 160, 161, 246
]

RIGHT_EYE = [
    362, 382, 381, 380, 374, 373,
    390, 249, 263, 466, 388,
    387, 386, 385, 384, 398
]


class EyeDetector:

    def get_left_eye(self, face_landmarks):
        return [face_landmarks[i] for i in LEFT_EYE]

    def get_right_eye(self, face_landmarks):
        return [face_landmarks[i] for i in RIGHT_EYE]