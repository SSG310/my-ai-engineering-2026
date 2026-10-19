# Imports and the stopword set.
import argparse
import json
from pathlib import Path
from collections import Counter
import re

STOPWORDS = {
    "the", "and", "is", "in", "to", "of", "a", "that", "it", "on", "for", "with", "as", "this", "by", "an", "be",
    "are", "from", "or", "at", "which", "but", "not", "have", "has", "was", "were", "they", "their", "its", "if",
    "we", "you", "all","been","being","can","do","does","did","will","would","should","could","may","might","must",
    "shall","there","here","when","where","why","how","what","who","whom","whose"
}

# A dataclass to hold the report for each file.
from dataclasses import dataclass, asdict
@dataclass
class FileReport:
    filename: str
    word_count: int
    top_keywords: list[str]

# The function that processes a single file and returns a FileReport.
def analyze_file(path: Path) -> FileReport | None:
    try:
        text = path.read_text(encoding="utf-8")
    except(UnicodeDecodeError, PermissionError) as e:
        print(f"Skipping {path.name}:{e}")
        return None

    words = re.findall(r"\b[a-zA-Z']+\b", text.lower())
    total_words = len(words)

    meaningful_words = [w for w in words if w not in STOPWORDS and len(w) > 2]
    top_keywords = [word for word, _ in Counter(meaningful_words).most_common(10)]

    return FileReport(
        filename =path.name,
        word_count =total_words,
        top_keywords=top_keywords,
    )

# The function that processes a whole folder.
def analyze_folder(folder: Path) -> list[FileReport]:
    reports: list[FileReport] = []

    for path in folder.glob("*"):
        if path.suffix in (".txt",".md") and path.is_file():
            report = analyze_file(path)
            if report is not None:
                reports.append(report)
    return reports


# Saving the JSON report.
def save_report(reports: list[FileReport], output_path: Path) -> None:
    data = [asdict(r) for r in reports]
    output_path.write_text(json.dumps(data, indent =2), encoding="utf-8")
    print(f"Reports saved to {output_path} ({len(reports)} files processed)")

# The CLI entry point.
def main() -> None:
    parser = argparse.ArgumentParser(description ="Count words and find top keywords in a folder of text files.")
    parser.add_argument("folder", type=str, help="Path to the folder to analyze")
    parser.add_argument("-o", "--output", type =str, default="report.json", help="Output JSON file path")
    args = parser.parse_args()

    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"Error: {folder} is not a valid folder")
        return
    reports = analyze_folder(folder)
    save_report(reports, Path(args.output))

if __name__ == "__main__":
    main()