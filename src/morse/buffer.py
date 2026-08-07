class MorseBuffer:
    """
    Stores the current Morse symbols for a single letter.
    """

    def __init__(self):
        self.buffer = ""

    def add(self, symbol: str):
        self.buffer += symbol

    def get(self):
        return self.buffer

    def clear(self):
        self.buffer = ""