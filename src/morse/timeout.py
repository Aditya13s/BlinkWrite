import time


class MorseTimeout:

    LETTER_TIMEOUT = 1.0

    def __init__(self):
        self.last_symbol_time = None

    def symbol_added(self):
        self.last_symbol_time = time.time()

    def should_decode(self):

        if self.last_symbol_time is None:
            return False

        return (
            time.time() - self.last_symbol_time
            >= self.LETTER_TIMEOUT
        )

    def reset(self):
        self.last_symbol_time = None