import re


class Clean:
    def __init__(self, text, exclude_first, exclude_last):
        return text
        #self.text = text
        #self.exclude_first = exclude_first
        #self.exclude_last = exclude_last

    def exclude(self):
        lines = lines[self.exclude_first:]
        if self.exclude_last:
            lines = lines[:-self.exclude_last]

    def remove_hyphenation(self):#deprecated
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

        
        lines = self.text.splitlines()

        return self.text