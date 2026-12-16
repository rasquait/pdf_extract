# PDF Extractor

A Python pipeline using PyMuPDF for extracting and structuring information from PDFs.

## Description

Process PDF files into JSON files which can be used to be uploaded to an LLM.
Uses each block's position on the page to order text and to match it with tables and links. The processed output keeps page numbers and reading order, but not coordinates.
Texts are preserved as headers, paragraphs, or tables and have their hyperlinks preserved.
- images are not preserved

## Installation

### Prerequisites
- Python 3.13 or later
- [UV](https://docs.astral.sh/uv/) - An extremely fast Python package and project manager, written in Rust.

### Download GitHub repo

```
# Downloads repo and makes the current directory the project root
git clone https://github.com/rasquait/pdf_extract/
cd pdf_extract

# Installs all dependencies
uv sync
```
UV reads from `pyproject.toml`
If you're not sure you're in the right place, `dir` (Windows) or `ls` (Mac/Linux) should show `pyproject.toml` and `src/`.

## Key Dependencies

| Package | Role in project |
| :--- | :--- |
| pymupdf | Fast Python library built on the MuPDF C engine for extracting text, tables, and images. |

## Usage
```
uv run main.py data/raw_papers/sample.pdf [-outfile name.json] [-layout] [-textfallback] [-excludeprocess]
```
| Argument | Description | Default |
| :--- | :--- | :---: |
| -outfile | Output JSON file name | `<file>.json` |
| -layout | Use PyMuPDF built-in AI layout to detect tables (slower) | `False` |
| -textfallback | Redetects pages with text strategy when no tables are found with lines strategy (slower) | `False` |
| -excludeprocess | Excludes saving raw-json file (verbose) | `False` |

run `uv run main.py -h` for more info

## Output

Each run writes two files with the same name:
- `data/raw_json/`: unprocessed blocks and links, useful for debugging
- `data/processed/`: cleaned headers, paragraphs and tables

```json
{
  "filename": "sample.pdf",
  "page_count": 5,
  "pdf_metadata": {},
  "content": [
    {"type": "header", "page": 1, "text": "Introduction"},
    {"type": "paragraph", "page": 1, "text": "..."}
  ]
}
```

## Limitations

- Tables without ruled lines may be missed unless `-textfallback` is on, which can also mistake normal text for tables.
- Multi-column pages may come out in the wrong reading order.
- Scanned PDFs are not supported (no OCR).
- Images are not extracted.

## Project Structure
```text
pdf_extract/
│   .gitignore
│   uv.lock
│   pyproject.toml
│   README.md
│
│   main.py
│
├───data/
│   ├───processed/
│   ├───raw_json/
│   └───raw_papers/
│       └───sample.pdf
└───src/
    └───pdf_parser/
            __init__.py
            clean.py
            extract.py
```
