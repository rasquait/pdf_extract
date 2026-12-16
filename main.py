from pdf_parser import extract_pdf, clean_text
from pathlib import Path
import json
import argparse


parser = argparse.ArgumentParser(prog="PDF Extract", description="Extract PDF data with PyMuPDF")

parser.add_argument("input", help="Put the full/relative input file path")
parser.add_argument("-outfile", default=None, help="Output JSON file name. Default: <file>.json")
parser.add_argument("-layout", action="store_true", help="Use PyMuPDF built-in AI layout to detect tables (slower). Default: False")
parser.add_argument("-textfallback", action="store_true", help="Redetects pages with text strategy when no tables are found with lines strategy (slower). Default: False")
parser.add_argument("-excludeprocess", action="store_true", help="Excludes saving raw-json file (verbose). Default: False")

args = parser.parse_args()
args.outfile = args.outfile or f"{Path(args.input).stem}.json"

def save_json(data, out_file, raw_paper_file_path=None, override=False):
    if override: return

    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    if raw_paper_file_path is not None:
        print(f"Loaded file: {raw_paper_file_path}\nSaved to: {out_file.resolve()}\n")

def main():
    raw_data = extract_pdf(Path(args.input), args.layout, args.textfallback)
    save_json(raw_data, Path("data/raw_json/") / args.outfile, args.input, args.excludeprocess)

    clean_data = clean_text(raw_data)
    save_json(clean_data, Path("data/processed") / args.outfile, args.input)

if __name__ == "__main__":
    main()