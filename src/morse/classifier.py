class MorseClassifier:

    DOT_THRESHOLD = 0.30

    def classify(self, duration):

        if duration < self.DOT_THRESHOLD:
            return "."

        return "-"