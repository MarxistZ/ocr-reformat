from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
COLLECTION = "GK_MATH_2026_10YREAL_LXS"
SOURCE = ROOT / "collections" / COLLECTION / "sources" / "ocr" / "master.tex"
OUTPUT_DIR = ROOT / "collections" / COLLECTION / "sources" / "ocr" / "subcollections"
YEARS = list(range(2025, 2015, -1))

YEAR_TITLE_RE = re.compile(r"普通高等学校招生全国统一考试")
APPENDIX_RE = re.compile(r"^\s*\\section\*\{附录\}|^\s*附录\s*$")
ANSWERS_RE = re.compile(r"^\s*\\section\*\{参考答案及解析\}")


def load_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines(keepends=True)


def find_preamble_end(lines: list[str]) -> int:
    for idx, line in enumerate(lines):
        if line.strip() == r"\begin{document}":
            return idx
    raise ValueError(r"未找到 \begin{document}")


def find_year_starts(lines: list[str]) -> dict[int, int]:
    starts: dict[int, int] = {}
    for idx, line in enumerate(lines):
        if not YEAR_TITLE_RE.search(line):
            continue
        for year in YEARS:
            if year in starts:
                continue
            if f"{year} 年普通高等学校招生全国统一考试" in line:
                starts[year] = idx
                break
    missing = [str(year) for year in YEARS if year not in starts]
    if missing:
        raise ValueError(f"未找到年份起点: {', '.join(missing)}")
    return starts


def find_next_appendix(lines: list[str], start: int) -> int | None:
    for idx in range(start + 1, len(lines)):
        if APPENDIX_RE.search(lines[idx]):
            return idx
    return None


def find_next_answers(lines: list[str], start: int) -> int | None:
    for idx in range(start + 1, len(lines)):
        if ANSWERS_RE.search(lines[idx]):
            return idx
    return None


def find_next_same_year_reset(lines: list[str], start: int, year: int) -> int | None:
    # 答案块通常会以“卷1/卷 1/卷()”重新开始同一年的条目。
    reset_patterns = [
        re.compile(rf"^\s*\\section\*\{{卷\s*1(?!\d)[^\n]*{year} 年普通高等学校招生全国统一考试"),
        re.compile(rf"^\s*卷\s*1(?!\d)[^\n]*{year} 年普通高等学校招生全国统一考试"),
        re.compile(rf"^\s*卷\(\)[^\n]*{year} 年普通高等学校招生全国统一考试"),
    ]
    for idx in range(start + 1, len(lines)):
        line = lines[idx]
        if any(pattern.search(line) for pattern in reset_patterns):
            return idx
    return None


def build_document(preamble: list[str], body: list[str]) -> str:
    return "".join([*preamble, *body, "\n\\end{document}\n"])


def main() -> None:
    lines = load_lines(SOURCE)
    preamble_end = find_preamble_end(lines)
    preamble = lines[: preamble_end + 1]
    year_starts = find_year_starts(lines)

    OUTPUT_DIR.mkdir(exist_ok=True)

    summary_lines = ["# Yearly Exam Extraction\n\n"]

    for idx, year in enumerate(YEARS):
        start = year_starts[year]
        next_year_start = year_starts[YEARS[idx + 1]] if idx + 1 < len(YEARS) else None
        appendix_start = find_next_appendix(lines, start)
        answers_start = find_next_answers(lines, start)
        same_year_reset = find_next_same_year_reset(lines, start, year)

        candidates = [
            value for value in (next_year_start, appendix_start, answers_start, same_year_reset) if value is not None
        ]
        if not candidates:
            raise ValueError(f"未找到 {year} 年的结束边界")
        end = min(candidates)

        body = lines[start:end]
        output_path = OUTPUT_DIR / f"{year}.tex"
        output_path.write_text(build_document(preamble, body), encoding="utf-8")

        summary_lines.append(
            f"- {year}: lines {start + 1}-{end} -> `{output_path.relative_to(ROOT)}`\n"
        )

    (OUTPUT_DIR / "README.md").write_text("".join(summary_lines), encoding="utf-8")


if __name__ == "__main__":
    main()
