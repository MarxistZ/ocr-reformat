from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PaperSpec:
    number: int
    start_line: int
    marker: str
    note: str | None = None


ROOT = Path(__file__).resolve().parents[3]
COLLECTION = "GK_MATH_2026_42_LXS"
COLLECTION_ROOT = ROOT / "collections" / COLLECTION
SOURCE = COLLECTION_ROOT / "sources" / "ocr" / "2026《理想树·高考必刷卷42套》.tex"
PAPERS_DIR = COLLECTION_ROOT / "sources" / "ocr" / "papers"
SUBCOLLECTIONS_DIR = COLLECTION_ROOT / "sources" / "ocr" / "subcollections"
SUMMARY_PATH = COLLECTION_ROOT / "sources" / "ocr" / "SPLIT_SUMMARY.md"

PAPER_SPECS = [
    PaperSpec(1, 49, "卷 1)辽宁省沈阳市 2025 年高中三年级教学质量监测 (一)"),
    PaperSpec(2, 233, "卷 2 重庆市 2025 年高三第一次联合诊断检测"),
    PaperSpec(
        3,
        409,
        "卷 >四川省成都市 2025 年高中毕业班摸底测试",
        "OCR 标题缺失卷号，按卷序补定为卷 3；卷内题序存在错位，后续重排需人工校正。",
    ),
    PaperSpec(4, 552, "卷 4 > 湖南省长沙市 2025 年新高考适应性考试"),
    PaperSpec(5, 740, "卷 5 山西省大同市 2025 年高三第一次学情调研测试"),
    PaperSpec(6, 917, "卷 6 陕西省宝鸡市 2025 年高考模拟检测(一)"),
    PaperSpec(7, 1088, "卷 7  \\textbackslash x南省昆明市 2025 年高三“三诊一模”摸底诊断测试"),
    PaperSpec(8, 1278, "卷 8 广东省广州市 2025 年普通高中毕业班综合测试 (一)"),
    PaperSpec(9, 1439, "卷 9 吉林省长春市 2025 年高三质量监测(一)"),
    PaperSpec(10, 1632, "卷 10 安徽省合肥市 2025 年高三第一次教学质量检测"),
    PaperSpec(11, 1841, "卷 11)浙江省杭州市 2025 年高三年级教学质量检测"),
    PaperSpec(12, 2021, "卷 12 广西南宁市 2025 年高中毕业班第一次适应性测试"),
    PaperSpec(13, 2177, "卷 13 )贵州省贵阳市 2025 年高三年级适应性考试(一)"),
    PaperSpec(14, 2330, "卷 14 东北三省三校"),
    PaperSpec(15, 2481, "鄂南高中 黄冈中学 黄石二中 荆州中学", "卷 15 前有学校名单前缀，一并纳入卷首。"),
    PaperSpec(16, 2659, "卷 16)7河南、四川、陕西等八省(区)2025 年高考综合改革适应性演练"),
    PaperSpec(17, 2872, "卷 17 四川省绵阳市 2025 年高中第二次诊断性考试"),
    PaperSpec(18, 3035, "卷 18 叶肃省兰州市 2025 年高三诊断考试"),
    PaperSpec(
        19,
        3208,
        "卷 1941IIT省青岛市 2025 年高三年级调研检测",
        "OCR 将卷号与标题粘连，按卷序补定为卷 19；卷首说明存在缺失。",
    ),
    PaperSpec(20, 3375, "卷 20 河南省郑州市 2025 年高中毕业年级第一次质量预测"),
    PaperSpec(21, 3547, "卷 21 >辽宁省大连市 2025 年高三双基测试"),
    PaperSpec(22, 3720, "长沙市一中湖南师大附中株洲市二中", "卷 22 前有学校名单前缀，一并纳入卷首。"),
    PaperSpec(23, 3884, "卷 23 湖北省八市 2025 年高三联考"),
    PaperSpec(24, 4083, "卷 24 陕西省 2025 年高考适应性检测(二)"),
    PaperSpec(25, 4263, "卷 25 题方案有南京市、盐城市 2025 年高三年级第一次模拟考试"),
    PaperSpec(26, 4416, "卷 26 江西省南昌市 2025 年高三模拟测试"),
    PaperSpec(27, 4584, "卷 27 >山西省 2025 年高考考前适应性测试"),
    PaperSpec(28, 4738, "卷 28 湖北省武汉市 2025 年高中毕业生调研考试"),
    PaperSpec(29, 4914, "卷 29 安徽省江南十校 2025 年新高三第一次综合素质检测"),
    PaperSpec(30, 5071, "卷 30 ●重庆市九龙坡区高 2025 年学业质量调研抽测 (第一次)"),
    PaperSpec(31, 5224, "卷 31 广东省佛山市 2025 年普通高中教学质量检测(一)"),
    PaperSpec(32, 5381, "卷 32 江苏省南京市、盐城市 2025 年高三年级第二次模拟考试"),
    PaperSpec(33, 5542, "卷 33 四川省九市 2025 年高三第一次诊断性考试"),
    PaperSpec(34, 5718, "卷 34 9河北省石家庄市 2025 年普通高中毕业年级教学质量检测(一)"),
    PaperSpec(35, 5867, "卷 35 山东省济南市 2025 年高三模拟考试"),
    PaperSpec(36, 6046, "卷 36 > 四川省成都市 2025 年高中毕业班第二次诊断性检测"),
    PaperSpec(37, 6203, "卷 37 广东省深圳市 2025 年高三年级第一次调研考试"),
    PaperSpec(38, 6390, "卷 38)东北三省四城市联考暨沈阳市 2025 年高三质量监测(二)"),
    PaperSpec(39, 6560, "卷 39 2024 年普通高等学校招生全国统一考试(全国新课标I卷)"),
    PaperSpec(40, 6708, "卷 40 2024 年普通高等学校招生全国统一考试(全国新课标II卷)"),
    PaperSpec(41, 6895, "卷 41 2023 年普通高等学校招生全国统一考试(全国新课标I卷)"),
    PaperSpec(42, 7071, "卷 42 2023 年普通高等学校招生全国统一考试(全国新课标II卷)"),
]

SUBCOLLECTION_SPECS = [
    ("intro", "入门", range(1, 5)),
    ("basic", "初级", range(5, 17)),
    ("intermediate", "中级", range(17, 29)),
    ("advanced", "高级", range(29, 39)),
]


def load_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines(keepends=True)


def find_preamble_end(lines: list[str]) -> int:
    for idx, line in enumerate(lines):
        if line.strip() == r"\begin{document}":
            return idx
    raise ValueError(r"未找到 \begin{document}")


def find_document_end(lines: list[str]) -> int:
    for idx in range(len(lines) - 1, -1, -1):
        if lines[idx].strip() == r"\end{document}":
            return idx
    raise ValueError(r"未找到 \end{document}")


def validate_specs(lines: list[str]) -> None:
    numbers = [spec.number for spec in PAPER_SPECS]
    if numbers != list(range(1, 43)):
        raise ValueError("卷号列表不是连续的 1-42。")

    starts = [spec.start_line for spec in PAPER_SPECS]
    if starts != sorted(starts):
        raise ValueError("分割起点未按行号递增。")

    for spec in PAPER_SPECS:
        actual = lines[spec.start_line - 1].rstrip("\n")
        if spec.marker not in actual:
            raise ValueError(
                f"卷 {spec.number} 分割点校验失败: line {spec.start_line} 不包含标记 {spec.marker!r}，实际为 {actual!r}"
            )


def build_document(preamble: list[str], body: list[str]) -> str:
    normalized_body = list(body)
    if normalized_body and normalized_body[-1] and not normalized_body[-1].endswith("\n"):
        normalized_body[-1] = normalized_body[-1] + "\n"
    return "".join([*preamble, *normalized_body, "\n\\end{document}\n"])


def extract_body_from_document(path: Path) -> tuple[list[str], list[str]]:
    lines = load_lines(path)
    preamble_end = find_preamble_end(lines)
    document_end = find_document_end(lines)
    return lines[: preamble_end + 1], lines[preamble_end + 1 : document_end]


def write_subcollections(preamble: list[str], paper_bodies: dict[int, list[str]]) -> None:
    SUBCOLLECTIONS_DIR.mkdir(parents=True, exist_ok=True)

    for file_stub, _label, paper_range in SUBCOLLECTION_SPECS:
        merged_body: list[str] = []
        for number in paper_range:
            merged_body.extend(paper_bodies[number])
            if merged_body and not merged_body[-1].endswith("\n"):
                merged_body[-1] = merged_body[-1] + "\n"
            merged_body.append("\n")

        output_path = SUBCOLLECTIONS_DIR / f"{file_stub}.tex"
        output_path.write_text(build_document(preamble, merged_body), encoding="utf-8")


def split_from_source() -> None:
    lines = load_lines(SOURCE)
    preamble_end = find_preamble_end(lines)
    document_end = find_document_end(lines)
    preamble = lines[: preamble_end + 1]

    validate_specs(lines)

    PAPERS_DIR.mkdir(parents=True, exist_ok=True)
    paper_bodies: dict[int, list[str]] = {}
    summary_lines = [
        "# OCR Split Summary\n\n",
        f"- source: `{SOURCE.relative_to(ROOT)}`\n",
        "- validation: manually anchored 42 paper start points, including OCR-corrupted headers.\n\n",
        "## Papers\n\n",
    ]

    for idx, spec in enumerate(PAPER_SPECS):
        start_idx = spec.start_line - 1
        next_start_idx = PAPER_SPECS[idx + 1].start_line - 1 if idx + 1 < len(PAPER_SPECS) else document_end
        body = lines[start_idx:next_start_idx]
        paper_bodies[spec.number] = body

        output_path = PAPERS_DIR / f"paper{spec.number:02d}.tex"
        output_path.write_text(build_document(preamble, body), encoding="utf-8")

        note_suffix = f" ({spec.note})" if spec.note else ""
        summary_lines.append(
            f"- paper {spec.number:02d}: lines {spec.start_line}-{next_start_idx} -> `{output_path.relative_to(ROOT)}`{note_suffix}\n"
        )

    summary_lines.extend(["\n## Subcollections\n\n"])
    write_subcollections(preamble, paper_bodies)

    for file_stub, label, paper_range in SUBCOLLECTION_SPECS:
        paper_numbers = list(paper_range)
        output_path = SUBCOLLECTIONS_DIR / f"{file_stub}.tex"
        summary_lines.append(
            f"- {label}: papers {paper_numbers[0]:02d}-{paper_numbers[-1]:02d} -> `{output_path.relative_to(ROOT)}`\n"
        )

    SUMMARY_PATH.write_text("".join(summary_lines), encoding="utf-8")


def merge_from_papers() -> None:
    preamble: list[str] | None = None
    paper_bodies: dict[int, list[str]] = {}

    for spec in PAPER_SPECS:
        paper_path = PAPERS_DIR / f"paper{spec.number:02d}.tex"
        if not paper_path.exists():
            raise FileNotFoundError(f"缺少单卷文件: {paper_path}")
        current_preamble, body = extract_body_from_document(paper_path)
        if preamble is None:
            preamble = current_preamble
        paper_bodies[spec.number] = body

    if preamble is None:
        raise ValueError("未读取到任何单卷文件。")

    write_subcollections(preamble, paper_bodies)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--merge-only",
        action="store_true",
        help="只根据 sources/ocr/papers/paper*.tex 重新生成 subcollections，不重新拆分总 OCR 稿。",
    )
    args = parser.parse_args()

    if args.merge_only:
        merge_from_papers()
        return

    split_from_source()


if __name__ == "__main__":
    main()
