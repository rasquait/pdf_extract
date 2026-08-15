import re
import json


class Clean:
    def __init__(self, raw_json_file, upper_limit, lower_limit):
        self.upper_limit = upper_limit
        self.lower_limit = lower_limit
        with open(raw_json_file, "r", encoding="utf-8") as f:
            self.raw_json = json.load(f)

    def append_text(self):
        if len(self.body_text.strip()) >2:
            self.remove_hyphenation()
            self.body_text = " ".join(self.body_text.split())
            self.cleaned_text.append({
                "type": ("header" if self.is_header and len(self.body_text.split()) < 12 else "paragraph"),
                "page": self.page_no,
                "text": self.body_text
            })
        self.body_text = ""

    def clean_data(self):
        self.cleaned_text = []

        content = self.raw_json["content"]

        font_sizes = []
        for page in content:
            self.page_no = page["page"]
            for blocks in page["sorted_blocks"]:
                if blocks["type"] == 0:
                    for line in blocks["lines"]:
                        for span in line["spans"]:
                            if span["text"].strip():
                                font_sizes.append(span["size"])#see if need round(span["size"]) or not

            body_size = (
                max(set(font_sizes), key=font_sizes.count) if font_sizes else 10
            )
            for blocks in page["sorted_blocks"]:                           
                if blocks["type"] != 0: continue

                if blocks["bbox"][1] < self.upper_limit or blocks["bbox"][3] > page["height"] - self.lower_limit:
                    continue

                self.body_text = ""
                self.is_header = True
                for line in blocks["lines"]:

                    for span in line["spans"]:

                        if span["size"] > body_size + 1.5 and self.is_header == False:
                            
                            self.append_text()

                            self.is_header = True


                        elif span["size"] <= body_size + 1.5 and self.is_header == True:

                            self.append_text()

                            self.is_header = False


                        if "bold" in span["font"].lower():
                            self.body_text += f" **{span['text'].strip()}** "
                        else:
                            self.body_text += f" {span['text'].strip()} "

                self.append_text()

        return {
            "filename": self.raw_json["filename"],
            "page_count": self.raw_json["page_count"],
            "pdf_metadata": self.raw_json["pdf_metadata"],
            "content": self.cleaned_text
        }

    def remove_hyphenation(self):#deprecated
        self.body_text = self.body_text.replace("\u00ad", "")
        r'''
        self.body_text = re.sub(
            r"(\w+)[-—–]\s*\n\s*(\w+)",
            r"\1\2",
            self.body_text
        )
        '''
        self.body_text = re.sub(
            r"\.\s+(?=[A-Z])",
            ".\n",
            self.body_text
        )
        r'''
        self.body_text = re.sub(
            r"(?<=[A-Za-z0-9/();,:%+=-])\s*\n\s*+(?=[A-Za-z0-9/()])",
            " ",
            self.body_text
        )
        
        
        lines = self.body_text.splitlines()
        '''
        return self.body_text