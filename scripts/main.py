from pdf_parser import TextExtractor
from pathlib import Path
import json

'''
modules/
    text.py
    cleaner.py### "blocks" instead of "text", then sort the position
    images.py
    tables.py
    references.py
    chunking.py??
'''
def get_input_file():
    return input("Full file name:\n").strip('"' + "'")

def get_output_file():
    filename = input('output file name: ').strip()
    return Path("data/raw_json") / f"{filename}.json"
    
def exclude_limits():
    exclude_first = int(input('exclude first x lines: '))
    exclude_last = int(input('exclude last x lines: '))
    return exclude_first, exclude_last    

def save_json(data, out_file):
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding = "utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=0)

def main():
    file_path = get_input_file()
    out_file = get_output_file()

    exclude_first, exclude_last = exclude_limits()
    
    data = TextExtractor(
        file_path,
        exclude_first,
        exclude_last
    ).extract()

    save_json(data, out_file)
    
    print(f"Loaded file: {file_path}\nSaved to: {out_file.resolve()}\n")

if __name__ == "__main__":
    main()