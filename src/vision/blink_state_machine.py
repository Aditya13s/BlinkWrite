import time


class BlinkStateMachine:
    """
    Tracks the lifecycle of a blink.
    """

    def __init__(self):

        self.eye_closed = False
        self.blink_start_time = None

    def update(self, is_blinking: bool):

        # Eye just closed
        if is_blinking and not self.eye_closed:

            self.eye_closed = True
            self.blink_start_time = time.time()

            return None

        # Eye just opened
        if not is_blinking and self.eye_closed:

            self.eye_closed = False

            blink_duration = (
                time.time() - self.blink_start_time
            )

            self.blink_start_time = None

            return blink_duration

        return None