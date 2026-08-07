class TextBuffer:

    def __init__(self):
        self.text = ""

    def add(self, letter):
        self.text += letter

    def add_space(self):

        if self.text and not self.text.endswith(" "):
            self.text += " "

    def backspace(self):

        if self.text:
            self.text = self.text[:-1]

    def clear(self):
        self.text = ""

    def get(self):
        return self.text