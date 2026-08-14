# EV PDF Extractor

A Python pipeline for extracting and structuring information from research PDFs.
The aim is to upload the .json files into an LLM for extracellular visicle (EV) research literature.
The pipeline extracts and normalises metadata from locally downloaded PDFs into a .json file. This .json file aims to preserve the format, outline and layout of the PDFs in organised forms of blocks, which contains positional data.
This positional data is used by the LLM to reconstruct the PDF files and for LLM-based analysis.

# Project Goals
- Extract text from PDFs to form a raw .json file
- Preserve page and positional information
- Detect document layout, including multiple columns
- Detect and extract images in a seperate folder
- Detect and reconstruct tables
- Detect metadata, embedded links, links, and pointers to headers
- Detect text information (e.g. font, size)
- Create a dict to store the headings from algorithms that generalises different headings
- Detect headers in the .json and split the .json file into clear distinct sections depending on the header
- Clean and normalise extracted text
- Create chucks with unique IDs (e.g. hash, index) to be sent to the LLM

# Project Structure
```text
PDF_EXTRACT/
│   .gitignore
│   README.md
│   
├───data/
│   ├───chunks/
│   ├───processed/
│   ├───raw_json/
│   └───raw_papers/
│
├───scripts/
│       main.py
│       
└───src/
    └───pdf_parser/
            clean.py
            text.py
            __init__.py
```