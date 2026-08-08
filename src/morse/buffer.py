class MorseBuffer:

    def __init__(self):
        self.buffer = ""

    def add(self, symbol):
        self.buffer += symbol

    def get(self):
        return self.buffer

    def clear(self):
        self.buffer = ""