import pymupdf
from pathlib import Path


def extract_pdf(pdf_path:Path, layout=False, textfallback=False) -> dict:

    pymupdf._layout_enabled = layout

    with pymupdf.open(pdf_path) as doc:
        content = _extract_content(doc, textfallback)
        return {
            "filename": pdf_path.name,
            "page_count": len(doc),
            "pdf_metadata": doc.metadata,
            "content": content
        }

def _extract_content(doc, textfallback=False) -> list:
    content: list = []

    for page_number, page in enumerate(doc, start=1):

        page_data = page.get_text("dict", sort=True)
        dict_blocks = [
            block
            for block in page_data.get("blocks", [])
            if block["type"] == 0
        ]

        tables = _extract_tables(page, textfallback)
        tables_rect = [
            (table, pymupdf.Rect(table["bbox"]))
            for table in tables
        ]

        sorted_blocks = []
        added_table = set()
        for item in dict_blocks:
            
            rect_text = pymupdf.Rect(item["bbox"])

            for table, rect_table in tables_rect:
                intersection = rect_text & rect_table
                if rect_text.get_area() > 0 and (intersection.get_area() / rect_text.get_area() >= 0.5):
                    table_id = id(table)
                    if table_id not in added_table:
                        sorted_blocks.append(table)
                        added_table.add(table_id)
                    break

            else:
                sorted_blocks.append(item)

        links = _extract_links(page)

        content.append({
            "page": page_number,
            "width": page.rect.width,
            "height": page.rect.height,
            "sorted_blocks": sorted_blocks,
            "links": links
        })
    return content

# Extract Tables
def _extract_tables(page, textfallback=False):
    tables = page.find_tables(strategy="lines")

    if textfallback and not tables.tables:
        tables = page.find_tables(strategy="text")

    if not tables.tables:
        return []

    return [
        {
            "type": 2,
            "bbox": table.bbox,
            "table_markdown": table.to_markdown(),
        }
        for table in tables.tables
    ]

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