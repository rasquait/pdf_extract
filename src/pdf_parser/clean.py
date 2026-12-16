from collections import Counter
from bisect import bisect_left


DEFAULT_BODY_FONT_SIZE = 10
BODY_FONT_SIZE_MARGIN = 1.5
LINK_BBOX_TOLERANCE = 2
UPPER_LIMIT, LOWER_LIMIT = 0, 0
MIN_TEXT_LENGTH = 2

def _apply_hyperlinks_to_span(span_text, span_bbox, page_links, link_y, tolerance=LINK_BBOX_TOLERANCE):
    """
    Checks if a text span falls inside a hyperlink boundary box.
    If yes, converts the text into a Markdown link format: [text](url)
    """
    sx0, sy0, sx1, sy1 = span_bbox

    if not page_links: return span_text

    start = bisect_left(link_y, sy0 - tolerance)

    for i in range(start, len(page_links)):
        link = page_links[i]
        lx0, ly0, lx1, ly1 = link["bbox"]

        # Check for spatial coordinate intersection (overlap)

        if ly0 > sy1 + LINK_BBOX_TOLERANCE:
            break

        is_inside_link = (
            sx0 >= lx0 - tolerance
            and sx1 <= lx1 + tolerance
            and sy0 >= ly0 - tolerance
            and sy1 <= ly1 + tolerance
        )
        if is_inside_link:
            if "uri" in link and link["uri"].lower().startswith(("http://", "https://", "mailto:")): # External link
                return f"[{span_text.strip()}]({link['uri']})"
            if "target_page" in link: # Internal document reference
                return f"[{span_text.strip()}](page_{link['target_page']})"

    return span_text

def _append_text(cleaned_text, body_text, page_no, *, is_header: bool = False, force_type: str | None = None):
    if force_type is not None:
        cleaned_text.append({
            "type": str(force_type),
            "page": page_no,
            "text": body_text
        })
        return
    
    if len(body_text.strip()) <= MIN_TEXT_LENGTH:
        return
    
    body_text = body_text.replace("\u00ad", "")
    words = body_text.split()
    body_text = " ".join(words)
    cleaned_text.append({
            "type": ("header" if is_header and len(words) < 12 else "paragraph"),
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

    body_size = _get_body_size(content) + BODY_FONT_SIZE_MARGIN

    for page_data in content:
        page_no = page_data["page"]

        page_links = page_data.get("links", [])
        page_links.sort(key=lambda link: link["bbox"][1])
        link_y = [link["bbox"][1] for link in page_links]

        lower_limit = page_data["height"] - LOWER_LIMIT

        for block in page_data["sorted_blocks"]:
            block_type: int = block["type"]

            if block_type == 2:# use getattr or get to prevent error (change block_type to block.get("type")) or also use isinstance
                _append_text(cleaned_text, block["table_markdown"], page_no, force_type="table")
                continue

            block_bbox = block["bbox"]
            is_image = block_type == 1
            is_block_outside_tolerance = block_bbox[1] < UPPER_LIMIT or block_bbox[3] > lower_limit

            if is_image or is_block_outside_tolerance: continue
    
            body_text = []
            lines = block["lines"]
            if not lines or not lines[0].get("spans"): continue
            is_header = lines[0]["spans"][0]["size"] > body_size

            prev_bold = False
            
            for line in lines:
    
                for span in line["spans"]:
    
                    if (span["size"] > body_size) != is_header:

                        if prev_bold and body_text:
                            body_text[-1] += "**"
                            prev_bold = False
    
                        _append_text(
                            cleaned_text,
                            " ".join(body_text),
                            page_no,
                            is_header=is_header
                        )
                        is_header = not is_header
                        body_text.clear()

                    span_text = _apply_hyperlinks_to_span(span["text"], span["bbox"], page_links, link_y=link_y)

                    is_bold = "bold" in span["font"].lower()
    
                    if is_bold:
                        if prev_bold:
                            body_text.append(span_text)##use flags binary thing for the bold text
                        else:
                            body_text.append("**" + span_text)
                    else:
                        if prev_bold:
                            body_text[-1] += "**"
                        body_text.append(span_text)

                    prev_bold = is_bold
            if prev_bold:
                body_text[-1] += "**"
            if body_text:
                _append_text(cleaned_text, " ".join(body_text), page_no, is_header = is_header)
    
    return {
        "filename": raw_json["filename"],
        "page_count": raw_json["page_count"],
        "pdf_metadata": raw_json["pdf_metadata"],
        "content": cleaned_text
    }