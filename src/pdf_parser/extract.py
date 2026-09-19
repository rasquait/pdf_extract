import pymupdf
from pathlib import Path


def extract_pdf(pdf_path:Path) -> dict:
    with pymupdf.open(pdf_path) as doc:
        content = _extract_content(doc)
        return {
            "filename": pdf_path.name,
            "page_count": len(doc),
            "pdf_metadata": doc.metadata,
            "content": content
        }

def _extract_content(doc) -> list:


    content: list = []

    for page_number, page in enumerate(doc, start=1):
        page_number: int
        textpage = page.get_textpage()

        page_data = page.get_text("dict", sort=True, textpage=textpage)
        dict_blocks = page_data.get("blocks", [])

        #x0, y0, x1, y1, text, block_no, block_type = item
        #sorted_layout_list.append(page_data["blocks"][block_no])

        tables = _extract_tables(page) or []

        sorted_blocks = []
        for item in dict_blocks:
            
            rect_text = pymupdf.Rect(item["bbox"])

            is_inside_table = False

            for table in tables:
                rect_table = pymupdf.Rect(table["bbox"])
                intersection = rect_text & rect_table
                if rect_text.get_area() > 0 and (intersection.get_area() / rect_text.get_area() >= 0.5):
                    if table not in sorted_blocks:
                        sorted_blocks.append(table)
                    is_inside_table = True
                    break

            if not is_inside_table:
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
def _extract_tables(page):
    tables = page.find_tables(
        strategy="lines",
        vertical_strategy="lines",
        horizontal_strategy="lines"
    )
    
    # if not tables or len(tables.tables) == 0:
    #     tables = page.find_tables(strategy="text")
    
    tables_markdown = []
    if tables and tables.tables:
        for table in tables.tables:
            tables_markdown.append({
                "type": 2,
                "bbox": table.bbox,
                "table_markdown": table.to_markdown()
            })
    return tables_markdown

'''
# Transform the list of lists into a standard Markdown table string
        headers = [str(h).strip() if h else "" for h in raw_table_data[0]]
        markdown_str = f"\n| {' | '.join(headers)} |\n"
        markdown_str += f"| {' | '.join(['---'] * len(headers))} |\n"
        
        for row in raw_table_data[1:]:
            cells = [str(c).strip() if c else "" for c in row]
            markdown_str += f"| {' | '.join(cells)} |\n"

'''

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