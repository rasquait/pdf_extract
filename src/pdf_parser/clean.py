#import re
from collections import Counter


'''def apply_hyperlinks_to_span(span_text, span_bbox, page_links):
    """
    Checks if a text span falls inside a hyperlink boundary box.
    If yes, converts the text into a Markdown link format: [text](url)
    """
    sx0, sy0, sx1, sy1 = span_bbox

    for link in page_links:
        lx0, ly0, lx1, ly1 = link["bbox"]

        # Check for spatial coordinate intersection (overlap)
        if (sx0 >= lx0 - 2 and sx1 <= lx1 + 2) and (sy0 >= ly0 - 2 and sy1 <= ly1 + 2):
            if "uri" in link: # External link
                return f" [{span_text.strip()}]({link['uri']}) "
            elif "target_page" in link: # Internal document reference
                return f" [{span_text.strip()}](#page_{link['target_page']}) "

    return span_text'''

def _remove_hyphenation(body_text):
    body_text = body_text.replace("\u00ad", "")
    #make it compare between differnet spans
    r'''
    self.body_text = re.sub(
        r"(\w+)[-—–]\s*\n\s*(\w+)",
        r"\1\2",
        self.body_text
    )
    body_text = re.sub(
        r"\.\s+(?=[A-Z])",
        ".\n",
        body_text
    )
    self.body_text = re.sub(
        r"(?<=[A-Za-z0-9/();,:%+=-])\s*\n\s*+(?=[A-Za-z0-9/()])",
        " ",
        self.body_text
    )


    lines = self.body_text.splitlines()
    '''
    return body_text

def _append_text(cleaned_text, body_text, page_no, is_header):
    if len(body_text.strip()) > 2:
        body_text = _remove_hyphenation(body_text)
        body_text = " ".join(body_text.split())
        cleaned_text.append({
                "type": ("header" if is_header and len(body_text.split()) < 12 else "paragraph"),
                "page": page_no,
                "text": body_text
            })

def _get_body_size(content):
    font_sizes = []
    for page in content:
        for blocks in page["sorted_blocks"]:
            if blocks["type"] == 0:
                for line in blocks["lines"]:
                    for span in line["spans"]:
                        if span["text"].strip():
                            font_sizes.append(span["size"])#see if need round(span["size"]) or not
    
    return Counter(font_sizes).most_common(1)[0][0] if font_sizes else 10#(max(set(font_sizes), key=font_sizes.count) if font_sizes else 10)

def clean_text(raw_json, upper_limit, lower_limit):
    cleaned_text = []
    
    content = raw_json["content"]

    body_size = _get_body_size(content)
    
    for page in content:
        page_no = page["page"]
        for blocks in page["sorted_blocks"]:                           
            if blocks["type"] != 0: continue
    
            if blocks["bbox"][1] < upper_limit or blocks["bbox"][3] > page["height"] - lower_limit:
                continue
    
            body_text = ""
            is_header = blocks["lines"][0]["spans"][0]["size"] > body_size + 1.5
            for line in blocks["lines"]:
    
                for span in line["spans"]:
    
                    if (span["size"] > body_size + 1.5) != is_header:
    
                        _append_text(cleaned_text, body_text, page_no, is_header)
                        is_header = not is_header
                        body_text = ""
    
                    # span_text = apply_hyperlinks_to_span(span["text"], span["bbox"], external_links + internal_links)
    
                    if "bold" in span["font"].lower():
                        body_text += f" **{span['text'].strip()}** "
                    else:
                        body_text += f" {span['text'].strip()} "
    
            _append_text(cleaned_text, body_text, page_no, is_header)
    
    return {
        "filename": raw_json["filename"],
        "page_count": raw_json["page_count"],
        "pdf_metadata": raw_json["pdf_metadata"],
        "content": cleaned_text
    }