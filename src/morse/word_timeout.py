import time


class WordTimeout:

    WORD_TIMEOUT = 3.0

    def __init__(self):
        self.last_symbol_time = None

    def symbol_added(self):
        self.last_symbol_time = time.time()

    def should_add_space(self):

        if self.last_symbol_time is None:
            return False

        return (
            time.time() - self.last_symbol_time
            >= self.WORD_TIMEOUT
        )

    def reset(self):
        self.last_symbol_time = None