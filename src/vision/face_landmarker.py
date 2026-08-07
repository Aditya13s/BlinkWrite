from pathlib import Path

import cv2
import mediapipe as mp

# Aliases
BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode


class FaceLandmarkerService:
    """
    Detects facial landmarks using MediaPipe Face Landmarker.
    """

    def __init__(self):

        model_path = Path("models/face_landmarker.task")

        if not model_path.exists():
            raise FileNotFoundError(
                f"Model not found: {model_path}"
            )

        options = FaceLandmarkerOptions(
            base_options=BaseOptions(
                model_asset_path=str(model_path)
            ),
            running_mode=VisionRunningMode.IMAGE,
            num_faces=1,
        )

        self.detector = FaceLandmarker.create_from_options(options)

    def detect(self, frame):

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb,
        )

        result = self.detector.detect(mp_image)

        return result