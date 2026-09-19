# EV PDF Extractor

A Python pipeline for extracting and structuring information from research PDFs.
The aim is to upload the JSON files into an LLM for extracellular vesicle (EV) research literature.
The pipeline extracts and normalises metadata from locally downloaded PDFs into a JSON file. This JSON file aims to preserve the format, outline and layout of the PDFs in organised forms of blocks, which contains positional data.
This positional data is used by the LLM to reconstruct the PDF files and for LLM-based analysis.

# Project Goals
- Extract text from PDFs to form a raw JSON file
- Preserve page and positional information
- Detect document layout, including multiple columns
- Detect and extract images in a separate folder
- Detect and reconstruct tables
- Detect metadata, embedded links, links, and pointers to headers
- Detect text information (e.g. font, size)
- Create a dict to store the headings from algorithms that generalises different headings
- Detect headers in the JSON and split the JSON file into clear distinct sections depending on the header
- Clean and normalise extracted text
- Create chunks with unique IDs (e.g. hash, index) to be sent to the LLM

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

# Test Project Running
: C:\Users\User\Documents\Python\pdf_extract>
python -m cProfile -s cumulative scripts/main.py > data/cprofile/profile_results_dict_test6.txt

# Project Roadmap

## Legend
[0] haven't started
[1] started
[2] testing/debugging
[3] works for now, improving
[4] completed

## General
modules/
    text.py###
    cleaner.py### - "blocks" instead of "text", then sort the position
    images.py - extract raw binary data directly from raw dictionary block and save to asset folder
    handle hyperlinks and citations
    tables.py###
    references.py
    chunking.py??

## Next in Pipeline
- [4] add internal and external links in processed
- [4] table implementation
    add new text type: table or text
    add table bbox raw list and sort together
    ensure table text does not get redetected again

## High Priority
 - 

## Mid Priority
- [0] use pymupdf4llm and/or pymupdf_layout instead (performance and capabilities)

## Low Priority
 - [0] add .venv file to have .toml dependencies instead of global
 - [0] make file creation chromatic automatically (e.g. <text>#, where # increases depending on availability)
 - [0] improve code structure
    no 'any' data types
- [4] optimisation is to change pymupdf to pymupdf-layout
- [0] change pymupdf to pymupdf4llm