#import re
from collections import Counter


def apply_hyperlinks_to_span(span_text, span_bbox, page_links):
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

    return span_text

def _remove_hyphenation(body_text):
    body_text = body_text.replace("\u00ad", "")
    #make it compare between differnet spans, not needed, already indirectly implemented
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

    '''
    return body_text

def _append_text(cleaned_text, body_text, page_no, *, is_header: bool = False, force_header: str | None = None):
    if force_header is not None:
        cleaned_text.append({
            "type": str(force_header),
            "page": page_no,
            "text": body_text
        })
        return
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
    for page_data in content:
        for block in page_data["sorted_blocks"]:

            if block["type"] == 0:
                lines = block["lines"] # if isinstance(block, dict) else getattr(block, "lines", [])
                for line in lines:
                    for span in line["spans"]:
                        if span["text"].strip():
                            font_sizes.append(span["size"])#see if need round(span["size"]) or not
    
    return Counter(font_sizes).most_common(1)[0][0] if font_sizes else 10#(max(set(font_sizes), key=font_sizes.count) if font_sizes else 10)

def clean_text(raw_json, upper_limit = 0, lower_limit = 0):
    cleaned_text = []
    
    content = raw_json["content"]

    body_size = _get_body_size(content)

    for page_data in content:
        page_no = page_data["page"]

        page_links = page_data.get("links", [])
        for block in page_data["sorted_blocks"]:
            if block["type"] == 2:# use getattr or get to prevent error (change block["type"] to block.get("type")) or also use isinstance
                _append_text(cleaned_text, block["table_markdown"], page_no, force_header = "table")
                continue

            if block["type"] != 0:continue
    
            if block["bbox"][1] < upper_limit or block["bbox"][3] > page_data["height"] - lower_limit:continue
    
            body_text = ""
            is_header = block["lines"][0]["spans"][0]["size"] > body_size + 1.5
            for line in block["lines"]:
    
                for span in line["spans"]:
    
                    if (span["size"] > body_size + 1.5) != is_header:
    
                        _append_text(cleaned_text, body_text, page_no, is_header = is_header)
                        is_header = not is_header
                        body_text = ""

                    span_text = apply_hyperlinks_to_span(span["text"], span["bbox"], page_links)
    
                    if "bold" in span["font"].lower():##use flags binary thing for the bold text
                        body_text += f" **{span_text}** "
                    else:
                        body_text += f" {span_text} "
    
            _append_text(cleaned_text, body_text, page_no, is_header = is_header)
    
    return {
        "filename": raw_json["filename"],
        "page_count": raw_json["page_count"],
        "pdf_metadata": raw_json["pdf_metadata"],
        "content": cleaned_text
    }