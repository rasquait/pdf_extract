from pdf_parser import TextExtractor
from pdf_parser import Clean
from pathlib import Path
import json
from os import path

### add .venv file to have .toml dependencies instead of global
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
    #basename, _ = path.splitext(filename)
    #return basename + ".json"
    return path.splitext(filename)[0] + ".json"
    #return Path("data/raw_json") / f"{filename}.json"
    
def exclude_limits():
    upper_limit = int(input('upper y limit: '))
    lower_limit = int(input('lower y limit: '))
    return upper_limit, lower_limit

def save_json(data, out_file, raw_paper_file_path=None):
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding = "utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=0)
    if raw_paper_file_path is not None:
        print(f"Loaded file: {raw_paper_file_path}\nSaved to: {out_file.resolve()}\n")

def main():
    raw_paper_file_path = get_input_file()
    out_filename = get_output_file()

    upper_limit, lower_limit = exclude_limits()
    
    raw_data = TextExtractor(
        Path(raw_paper_file_path)
    ).extract()

    save_json(raw_data, Path("data/raw_json/") / out_filename, raw_paper_file_path)

    clean_data = Clean(Path("data/raw_json") / out_filename, upper_limit, lower_limit).clean_data()
    save_json(clean_data, Path("data/processed") / out_filename, raw_paper_file_path)

if __name__ == "__main__":
    main()