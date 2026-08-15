import fitz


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

    content = []

    for page_number, page in enumerate(doc, start=1):
        page_data = page.get_text("dict")
        #x0, y0, x1, y1, text, block_no, block_type = item
        #sorted_layout_list.append(page_data["blocks"][block_no])

        sorted_blocks = [
            page_data["blocks"][item[5]]
            for item in page.get_text("blocks", sort=True)
        ]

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
    with fitz.open(pdf_path) as doc:
        content = _extract_content(doc)
        return {
            "filename": pdf_path.name,
            "page_count": len(doc),
            "pdf_metadata": doc.metadata,
            "content": content
        }