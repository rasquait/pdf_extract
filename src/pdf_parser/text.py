import fitz
from pdf_parser import Clean
from pathlib import Path


class TextExtractor:
    def __init__(self, pdf_path, exclude_first, exclude_last):
        self.pdf_path = Path(pdf_path)

        self.exclude_first = exclude_first
        self.exclude_last = exclude_last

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
            text = page.get_text("text")
            text = Clean(text).remove_hyphenation()
            lines = text.splitlines()
            
            external_links = []
            internal_links = []
            for link in page.get_links():
                if link.get("uri"):
                    external_links.append(link["uri"])
                elif link.get("page") is not None:
                    internal_links.append({
                        "target_page": link["page"],
                        "bbox": list(link["from"])
                    })

            lines = lines[self.exclude_first:]
            if self.exclude_last:
                lines = lines[:-self.exclude_last]

            pages.append({
                "page": page_number,
                "content": lines,
                "internal_links": internal_links,
                "external_links": external_links
            })
        return pages

