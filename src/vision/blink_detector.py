class BlinkDetector:

    def __init__(self):

        self.threshold = 0.23

    def is_blinking(self, ear):

        return ear < self.threshold