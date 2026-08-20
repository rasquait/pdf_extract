import pymupdf


def _extract_links(page):
    links = []
    for link in page.get_links():
        bbox = list(link["from"])
    
        if link.get("uri"):
            links.append({
                "type": "external",
                "uri": link["uri"],
                "bbox": bbox
            })
        elif link.get("page") is not None:
            links.append({
                "type": "internal",
                "target_page": link["page"],
                "bbox": bbox
            })
    return links

def _extract_content(doc):
    from pdf_parser import extract_tables


    content = []

    for page_number, page in enumerate(doc, start=1):
        textpage = page.get_textpage()

        page_data = page.get_text("dict", textpage=textpage)
        dict_blocks = page_data.get("blocks", [])

        #x0, y0, x1, y1, text, block_no, block_type = item
        #sorted_layout_list.append(page_data["blocks"][block_no])

        tables = extract_tables(page) or []

        sorted_blocks = []
        for item in page.get_text("blocks", sort=True, textpage=textpage):
            is_inside_table = False
            for table in tables:
                rect_text = pymupdf.Rect(item[0:4])
                rect_table = pymupdf.Rect(table["bbox"])
                intersection = rect_text & rect_table
                if rect_text.get_area() > 0 and (intersection.get_area() / rect_text.get_area()):
                    if table not in sorted_blocks:
                        sorted_blocks.append(table)
                    is_inside_table = True
                    break

            if not is_inside_table and item[5] < len(dict_blocks):
                sorted_blocks.append(dict_blocks[item[5]])

        links = _extract_links(page)

        content.append({
            "page": page_number,
            "width": page.rect.width,
            "height": page.rect.height,
            "sorted_blocks": sorted_blocks,
            "links": links
        })
    return content


def extract_pdf(pdf_path):
    ###self.references = [] soon to be added
    with pymupdf.open(pdf_path) as doc:
        content = _extract_content(doc)
        return {
            "filename": pdf_path.name,
            "page_count": len(doc),
            "pdf_metadata": doc.metadata,
            "content": content
        }