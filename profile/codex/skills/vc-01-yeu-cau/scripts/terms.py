"""Tra từ khóa theo số hoặc tên trong bảng của VC01. Chỉ đọc dữ liệu cục bộ."""
import argparse
from pathlib import Path
import re
import sys
import unicodedata

TABLE = Path(__file__).resolve().parents[1] / "references" / "tu-khoa.md"


def key(text):
    normalized = unicodedata.normalize("NFC", text).casefold()
    words = re.sub(r"(?<=\w)[‐‑-](?=\w)", " ", normalized)
    return " ".join(words.split())


def read_table(path):
    index = {}
    number = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not re.match(r"^\|\s*\d+", line):
            continue
        row = [value.strip() for value in line.strip("|").split("|")]
        number += 1
        if len(row) != 5 or row[0] != str(number) or not all(row):
            raise ValueError("invalid entry")
        for label in row[:3]:
            alias = key(label)
            if not alias or alias in index:
                raise ValueError("ambiguous entry")
            index[alias] = row
    if number != 43:
        raise ValueError("incomplete table")
    return index


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", nargs="+", metavar="TỪ", help="Số, cụm tiếng Anh hoặc nhãn tiếng Việt")
    args = parser.parse_args()
    try:
        index = read_table(TABLE)
    except (OSError, ValueError):
        print("Không đọc được bảng 43 mục hợp lệ trong references/tu-khoa.md.", file=sys.stderr)
        return 2
    matches = {}
    for position, term in enumerate(args.terms, 1):
        row = index.get(key(term))
        if row is None:
            print(f"Không tìm thấy mục ở đối số {position}. Xem references/tu-khoa.md.", file=sys.stderr)
            return 1
        matches[row[0]] = row
    for number, term, label, check, control in matches.values():
        print(f"{number} · {term} · {label}")
        print(f"Thử — {check}")
        print(f"Đối chứng — {control}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
