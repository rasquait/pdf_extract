import re


class Clean:
    def __init__(self, text):
        self.text = text

    def remove_hyphenation(self):
        self.text = self.text.replace("\u00ad", "")

        self.text = re.sub(
            r"(\w+)[-—–]\s*\n\s*(\w+)",
            r"\1\2",
            self.text
        )

        self.text = re.sub(
            r"\.\s+(?=[A-Z])",
            ".\n",
            self.text
        )

        self.text = re.sub(
            r"(?<=[A-Za-z0-9/();,:%+=-])\s*\n\s*+(?=[A-Za-z0-9/()])",
            " ",
            self.text
        )

        return self.text