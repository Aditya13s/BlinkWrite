webcam = Webcam()

detector = FaceLandmarkerService()

eye_detector = EyeDetector()
eye_renderer = EyeRenderer()

blink_detector = BlinkDetector()
state_machine = BlinkStateMachine()

classifier = MorseClassifier()
buffer = MorseBuffer()
timeout = MorseTimeout()
decoder = MorseDecoder()

text_buffer = TextBuffer()

word_timeout = WordTimeout()