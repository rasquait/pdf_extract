from pdf_parser import extract_pdf
from pdf_parser import clean_text
from pathlib import Path
import json
from os import path


def get_input_file():
    return input("Full file name:\n").strip('"' + "'")

def get_output_file():
    filename = input('output file name: ').strip()
    return path.splitext(filename)[0] + ".json"

def save_json(data, out_file, raw_paper_file_path=None):
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding = "utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    if raw_paper_file_path is not None:
        print(f"Loaded file: {raw_paper_file_path}\nSaved to: {out_file.resolve()}\n")

def main():
    # raw_paper_file_path = get_input_file()
    # out_filename = get_output_file()
    
    raw_paper_file_path = Path.cwd() / r"data\raw_papers\Anchor\evtrack-transparent-reporting-and-centralizing-knowledge-in-extr-2017.pdf"
    out_filename = "dict_test7.json"

    raw_data = extract_pdf(Path(raw_paper_file_path))
    save_json(raw_data, Path("data/raw_json/") / out_filename, raw_paper_file_path)

    clean_data = clean_text(raw_data)
    save_json(clean_data, Path("data/processed") / out_filename, raw_paper_file_path)

if __name__ == "__main__":
    main()