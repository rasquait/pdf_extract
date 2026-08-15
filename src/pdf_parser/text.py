import fitz


class TextExtractor:
    def __init__(self, pdf_path):
        self.pdf_path = pdf_path

        ###self.references = [] soon to be added

    def extract(self):
        with fitz.open(self.pdf_path) as doc:
            content = self.extract_pages(doc)
            return {
                "filename": self.pdf_path.name,
                "page_count": len(doc),
                "pdf_metadata": doc.metadata,
                "content": content
            }

    def extract_pages(self, doc):
        
        pages = []
        
        for page_number, page in enumerate(doc, start=1):
            page_data = page.get_text("dict")
            sorted_layout = page.get_text("blocks", sort=True)

            sorted_layout_list = []
            
            for item in sorted_layout:
                #x0, y0, x1, y1, text, block_no, block_type = item
                #sorted_layout_list.append(page_data["blocks"][block_no])
                sorted_layout_list.append(page_data["blocks"][item[5]])

            external_links = []
            internal_links = []
            for link in page.get_links():
                if link.get("uri"):
                    external_links.append({
                        "uri": link["uri"],
                        "bbox": list(link["from"])
                    })
                elif link.get("page") is not None:
                    internal_links.append({
                        "target_page": link["page"],
                        "bbox": list(link["from"])
                    })

            pages.append({
                "page": page_number,
                "width": page.rect.width,
                "height": page.rect.height,
                "sorted_blocks": sorted_layout_list,
                "internal_links": internal_links,
                "external_links": external_links
            })
        return pages

