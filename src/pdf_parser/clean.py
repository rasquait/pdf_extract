from collections import Counter


DEFAULT_BODY_FONT_SIZE = 10
LINK_BBOX_TOLERANCE = 2
UPPER_LIMIT, LOWER_LIMIT = 0, 0
MIN_TEXT_LENGTH = 2

def _apply_hyperlinks_to_span(span_text, span_bbox, page_links, tolerance=LINK_BBOX_TOLERANCE):
    """
    Checks if a text span falls inside a hyperlink boundary box.
    If yes, converts the text into a Markdown link format: [text](url)
    """
    sx0, sy0, sx1, sy1 = span_bbox

    for link in page_links:
        lx0, ly0, lx1, ly1 = link["bbox"]

        # Check for spatial coordinate intersection (overlap)
        is_inside_link = (
            sx0 >= lx0 - tolerance
            and sx1 <= lx1 + tolerance
            and sy0 >= ly0 - tolerance
            and sy1 <= ly1 + tolerance
        )
        if is_inside_link:
            if "uri" in link: # External link
                return f" [{span_text.strip()}]({link['uri']}) "
            elif "target_page" in link: # Internal document reference
                return f" [{span_text.strip()}](page_{link['target_page']}) "

    return span_text

def _append_text(cleaned_text, body_text, page_no, *, is_header: bool = False, force_type: str | None = None):
    if force_type is not None:
        cleaned_text.append({
            "type": str(force_type),
            "page": page_no,
            "text": body_text
        })
        return
    if len(body_text.strip()) > MIN_TEXT_LENGTH:
        body_text = body_text.replace("\u00ad", "")
        body_text = " ".join(body_text.split())
        cleaned_text.append({
                "type": ("header" if is_header and len(body_text.split()) < 12 else "paragraph"),
                "page": page_no,
                "text": body_text
            })

def _get_body_size(content: dict) -> int:
    font_sizes = [
        round(span.get("size", 0))
        for page in content
        for block in page.get("sorted_blocks", [])
        if block.get("type") == 0
        for line in block.get("lines", [])
        for span in line.get("spans", [])
        if span.get("text", "").strip()
    ]
    if not font_sizes: return DEFAULT_BODY_FONT_SIZE

    return Counter(font_sizes).most_common(1)[0][0]

def clean_text(raw_json: dict):
    cleaned_text = []
    
    content = raw_json["content"]

    body_size = _get_body_size(content)

    for page_data in content:
        page_no = page_data["page"]

        page_links = page_data.get("links", [])
        for block in page_data["sorted_blocks"]:
            if block["type"] == 2:# use getattr or get to prevent error (change block["type"] to block.get("type")) or also use isinstance
                _append_text(cleaned_text, block["table_markdown"], page_no, force_type="table")
                continue

            is_image = block["type"] == 1
            is_block_outside_tolerance = block["bbox"][1] < UPPER_LIMIT or block["bbox"][3] > page_data["height"] - LOWER_LIMIT

            if is_image or is_block_outside_tolerance: continue
    
            body_text = ""
            lines = block["lines"]
            is_header = lines[0]["spans"][0]["size"] > body_size + 1.5
            for line in lines:
    
                for span in line["spans"]:
    
                    if (span["size"] > body_size + 1.5) != is_header:
    
                        _append_text(cleaned_text, body_text, page_no, is_header = is_header)
                        is_header = not is_header
                        body_text = ""

                    span_text = _apply_hyperlinks_to_span(span["text"], span["bbox"], page_links)
    
                    if "bold" in span["font"].lower():##use flags binary thing for the bold text
                        if len(body_text) > 3 and body_text[-3:] == "** ":
                            body_text = body_text[:-3] + f" {span_text}** "
                        else: body_text += f" **{span_text}** "
                    else:
                        body_text += f" {span_text} "
    
            _append_text(cleaned_text, body_text, page_no, is_header = is_header)
    
    return {
        "filename": raw_json["filename"],
        "page_count": raw_json["page_count"],
        "pdf_metadata": raw_json["pdf_metadata"],
        "content": cleaned_text
    }