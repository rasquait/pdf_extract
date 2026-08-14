import fitz
from pathlib import Path


class TextExtractor:
    def __init__(self, pdf_path):
        self.pdf_path = Path(pdf_path)

        ###self.references = [] soon to be added

    def extract(self):
        with fitz.open(self.pdf_path) as doc:
            pages = self.extract_pages(doc)
            return {
                "filename": self.pdf_path.name,
                "page_count": len(doc),
                "pdf_metadata": doc.metadata,
                "pages": pages
            }

    def extract_pages(self, doc):
        
        pages = []
        
        for page_number, page in enumerate(doc, start=1):
            page_data = page.get_text("dict")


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
                "blocks": page_data["blocks"],
                "internal_links": internal_links,
                "external_links": external_links
            })
        return pages

