from __future__ import annotations

import argparse
import json
import re
import sqlite3
from abc import ABC, abstractmethod
from bisect import bisect_right
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = REPO_ROOT / "db" / "schema.sql"

QUESTION_BLOCK_RE = re.compile(
    r"\\begin\{(question|problem)\}(?:\[(.*?)\])?(.*?)\\end\{\1\}",
    re.DOTALL,
)
SECTION_RE = re.compile(r"\\section\*\{([^}]*)\}")
PAPER_ANCHOR_RE = re.compile(r"\\hypertarget\{([^}]*)\}\{\}")
PAPER_TITLE_RE = re.compile(r"\\PaperTitle\s*\{(.*?)\}\s*\{(.*?)\}", re.DOTALL)
OPTION_PAIR_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_-]*)\s*=\s*([^,\]]+)")
INCLUDEGRAPHICS_RE = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")


@dataclass(frozen=True)
class ExtractionContract:
    name: str
    allowed_question_envs: tuple[str, ...]
    required_options_by_env: dict[str, tuple[str, ...]]
    optional_options_by_env: dict[str, tuple[str, ...]]
    require_paper_anchor: bool = True
    require_paper_title: bool = True


@dataclass(frozen=True)
class CollectionProfile:
    collection_id: str
    title: str
    template: str
    source_type: str
    subcollection_key: str
    root_path: str
    subject: str
    stage: str
    origin_type: str
    subcollections: list[str]


@dataclass(frozen=True)
class PaperContext:
    paper_id: str
    paper_title: str
    file_name: str
    file_path: Path
    source_anchor_prefix: str
    display_title: str
    subtitle: str
    sections: list[tuple[int, str]]
    text: str


@dataclass(frozen=True)
class SubcollectionContext:
    subcollection_id: str
    directory: Path
    meta: dict[str, Any]


class ContractViolation(ValueError):
    pass


class CollectionAdapter(ABC):
    def __init__(self, collection_root: Path):
        self.collection_root = collection_root.resolve()
        self.repo_root = REPO_ROOT

    @property
    @abstractmethod
    def contract(self) -> ExtractionContract:
        raise NotImplementedError

    def load_collection_profile(self) -> CollectionProfile:
        meta = load_yaml_subset(self.collection_root / "collection.meta.yaml")
        required_fields = (
            "id",
            "title",
            "template",
            "source_type",
            "subcollection_key",
            "subject",
            "stage",
            "origin_type",
            "subcollections",
        )
        missing = [field for field in required_fields if field not in meta]
        if missing:
            joined = ", ".join(missing)
            raise ContractViolation(f"{self.collection_root / 'collection.meta.yaml'} 缺少字段: {joined}")

        return CollectionProfile(
            collection_id=str(meta["id"]),
            title=str(meta["title"]),
            template=str(meta["template"]),
            source_type=str(meta["source_type"]),
            subcollection_key=str(meta["subcollection_key"]),
            root_path=str(self.collection_root.relative_to(self.repo_root)),
            subject=str(meta["subject"]),
            stage=str(meta["stage"]),
            origin_type=str(meta["origin_type"]),
            subcollections=[str(item) for item in meta.get("subcollections", [])],
        )

    def iter_subcollections(self, selected_ids: list[str] | None = None) -> list[SubcollectionContext]:
        profile = self.load_collection_profile()
        target_ids = selected_ids or profile.subcollections
        contexts: list[SubcollectionContext] = []
        for subcollection_id in profile.subcollections:
            if subcollection_id not in target_ids:
                continue
            subcollection_dir = self.collection_root / "tex" / subcollection_id
            if not subcollection_dir.exists():
                raise FileNotFoundError(f"未找到子单元目录: {subcollection_dir}")
            meta = load_yaml_subset(subcollection_dir / "metainfo.yaml")
            meta["papers"] = [dict(item) for item in meta.get("papers", [])]
            context = SubcollectionContext(
                subcollection_id=subcollection_id,
                directory=subcollection_dir,
                meta=meta,
            )
            self.validate_subcollection_meta(profile, context)
            contexts.append(context)
        missing_targets = [sub_id for sub_id in target_ids if sub_id not in {ctx.subcollection_id for ctx in contexts}]
        if missing_targets:
            joined = ", ".join(missing_targets)
            raise FileNotFoundError(f"未找到子单元: {joined}")
        return contexts

    def expected_subcollection_title(self, subcollection: SubcollectionContext) -> str | None:
        return None

    def expected_entry_file(self) -> str:
        return "main.tex"

    def expected_question_index_file(self) -> str:
        return "questions.jsonl"

    def expected_risks_file(self) -> str:
        return "RISKS.md"

    def expected_output_pdf(self, subcollection: SubcollectionContext) -> str:
        return f"../../dist/{subcollection.subcollection_id}.pdf"

    def validate_subcollection_meta(self, profile: CollectionProfile, subcollection: SubcollectionContext) -> None:
        meta = subcollection.meta
        meta_path = subcollection.directory / "metainfo.yaml"
        required_fields = (
            "id",
            "collection_id",
            "title",
            "entry",
            "papers",
            "question_index",
            "risks_file",
            "output_pdf",
        )
        missing = [field for field in required_fields if field not in meta]
        if missing:
            joined = ", ".join(missing)
            raise ContractViolation(f"{meta_path} 缺少字段: {joined}")

        if str(meta["id"]) != subcollection.subcollection_id:
            raise ContractViolation(f"{meta_path} 的 id 必须等于 {subcollection.subcollection_id}")
        if str(meta["collection_id"]) != profile.collection_id:
            raise ContractViolation(f"{meta_path} 的 collection_id 必须等于 {profile.collection_id}")

        expected_title = self.expected_subcollection_title(subcollection)
        if expected_title and str(meta["title"]) != expected_title:
            raise ContractViolation(f"{meta_path} 的 title 必须等于 {expected_title}")

        if str(meta["entry"]) != self.expected_entry_file():
            raise ContractViolation(f"{meta_path} 的 entry 必须等于 {self.expected_entry_file()}")
        if str(meta["question_index"]) != self.expected_question_index_file():
            raise ContractViolation(
                f"{meta_path} 的 question_index 必须等于 {self.expected_question_index_file()}"
            )
        if str(meta["risks_file"]) != self.expected_risks_file():
            raise ContractViolation(f"{meta_path} 的 risks_file 必须等于 {self.expected_risks_file()}")
        if str(meta["output_pdf"]) != self.expected_output_pdf(subcollection):
            raise ContractViolation(
                f"{meta_path} 的 output_pdf 必须等于 {self.expected_output_pdf(subcollection)}"
            )

        entry_path = subcollection.directory / self.expected_entry_file()
        if not entry_path.exists():
            raise ContractViolation(f"{meta_path} 依赖的入口文件不存在: {entry_path}")

        risks_path = subcollection.directory / self.expected_risks_file()
        if not risks_path.exists():
            raise ContractViolation(f"{meta_path} 依赖的风险文件不存在: {risks_path}")

        actual_paper_files = sorted(path.name for path in subcollection.directory.glob("paper*.tex"))
        paper_entries = meta.get("papers", [])
        if not isinstance(paper_entries, list) or not paper_entries:
            raise ContractViolation(f"{meta_path} 的 papers 必须是非空列表")

        declared_paper_files: list[str] = []
        seen_paper_ids: set[str] = set()
        for item in paper_entries:
            if not isinstance(item, dict):
                raise ContractViolation(f"{meta_path} 的 papers 列表项必须是对象")
            for key in ("id", "title", "file"):
                if key not in item:
                    raise ContractViolation(f"{meta_path} 的 papers 列表项缺少字段: {key}")

            paper_id = str(item["id"])
            paper_title = str(item["title"]).strip()
            paper_file = str(item["file"])

            if not re.fullmatch(r"paper\d+", paper_id):
                raise ContractViolation(f"{meta_path} 的 paper id 非法: {paper_id}")
            if paper_id in seen_paper_ids:
                raise ContractViolation(f"{meta_path} 中存在重复的 paper id: {paper_id}")
            seen_paper_ids.add(paper_id)

            expected_file = f"{paper_id}.tex"
            if paper_file != expected_file:
                raise ContractViolation(f"{meta_path} 中 {paper_id} 的 file 必须等于 {expected_file}")
            if not paper_title:
                raise ContractViolation(f"{meta_path} 中 {paper_id} 的 title 不能为空")

            paper_no = int(paper_id.removeprefix("paper"))
            if not re.match(rf"^卷\s*{paper_no}\s*：", paper_title):
                raise ContractViolation(
                    f"{meta_path} 中 {paper_id} 的 title 必须以“卷 {paper_no}：”开头"
                )

            declared_paper_files.append(paper_file)

        if declared_paper_files != actual_paper_files:
            raise ContractViolation(
                f"{meta_path} 的 papers/file 与实际 paper*.tex 不一致: "
                f"声明={declared_paper_files}, 实际={actual_paper_files}"
            )

    def resolve_year(self, subcollection: SubcollectionContext) -> int | None:
        if subcollection.subcollection_id.isdigit():
            return int(subcollection.subcollection_id)
        return None

    def classify_question_type(
        self,
        environment: str,
        latex_source: str,
        section_title: str | None,
        options: dict[str, str],
    ) -> str:
        if environment == "problem":
            return "problem"
        if "\\fillin" in latex_source or (section_title and "填空题" in section_title):
            return "fillin"
        if "\\begin{choices}" in latex_source or (section_title and "选择题" in section_title):
            return "choice"
        return "question"

    def build_question_id(
        self,
        profile: CollectionProfile,
        subcollection: SubcollectionContext,
        paper: PaperContext,
        question_no: str,
    ) -> str:
        return f"{profile.collection_id}/{subcollection.subcollection_id}/{paper.paper_id}/q{normalize_question_key(question_no)}"

    def build_source_anchor(self, paper: PaperContext, question_no: str) -> str:
        return f"{paper.source_anchor_prefix}:q{normalize_question_key(question_no)}"

    def parse_paper_context(self, subcollection: SubcollectionContext, paper_meta: dict[str, Any]) -> PaperContext:
        paper_id = str(paper_meta["id"])
        file_name = str(paper_meta["file"])
        paper_title = str(paper_meta.get("title") or paper_id)
        file_path = subcollection.directory / file_name
        text = file_path.read_text(encoding="utf-8")

        anchor_match = PAPER_ANCHOR_RE.search(text)
        if self.contract.require_paper_anchor and not anchor_match:
            raise ContractViolation(f"{file_path} 缺少顶层 \\hypertarget{{...}}{{}} 锚点")
        paper_anchor = anchor_match.group(1) if anchor_match else f"paper:{subcollection.subcollection_id}:{paper_id}"

        paper_title_match = PAPER_TITLE_RE.search(text)
        if self.contract.require_paper_title and not paper_title_match:
            raise ContractViolation(f"{file_path} 缺少 \\PaperTitle{{...}}{{...}}")
        display_title = normalize_tex_whitespace(paper_title_match.group(1)) if paper_title_match else paper_title
        subtitle = normalize_tex_whitespace(paper_title_match.group(2)) if paper_title_match else ""
        sections = [(match.start(), match.group(1).strip()) for match in SECTION_RE.finditer(text)]

        return PaperContext(
            paper_id=paper_id,
            paper_title=paper_title,
            file_name=file_name,
            file_path=file_path,
            source_anchor_prefix=paper_anchor,
            display_title=display_title,
            subtitle=subtitle,
            sections=sections,
            text=text,
        )


class ExamZhCollectionAdapter(CollectionAdapter):
    @property
    def contract(self) -> ExtractionContract:
        return ExtractionContract(
            name="exam_zh_question_bank_v1",
            allowed_question_envs=("question", "problem"),
            required_options_by_env={
                "question": ("index",),
                "problem": ("index",),
            },
            optional_options_by_env={
                "question": ("points",),
                "problem": ("points",),
            },
            require_paper_anchor=True,
            require_paper_title=True,
        )

    def expected_subcollection_title(self, subcollection: SubcollectionContext) -> str | None:
        if subcollection.subcollection_id.isdigit():
            return f"{subcollection.subcollection_id} 年高考数学"
        return None


def adapter_for_collection(collection_root: Path) -> CollectionAdapter:
    meta = load_yaml_subset(collection_root / "collection.meta.yaml")
    template = str(meta.get("template") or "")
    if template == "exam-zh":
        return ExamZhCollectionAdapter(collection_root)
    raise ContractViolation(f"未找到模板 {template!r} 对应的解析 adapter")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_yaml_subset(path: Path) -> Any:
    prepared: list[tuple[int, str]] = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        prepared.append((indent, raw_line[indent:]))

    index = 0

    def parse_scalar(text: str) -> Any:
        value = text.strip()
        if not value:
            return ""
        if value in {"null", "~"}:
            return None
        if value in {"true", "True"}:
            return True
        if value in {"false", "False"}:
            return False
        if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
            return value[1:-1]
        return value

    def parse_block(expected_indent: int) -> Any:
        if index >= len(prepared):
            return {}
        _, content = prepared[index]
        if content.startswith("- "):
            return parse_list(expected_indent)
        return parse_dict(expected_indent)

    def parse_dict(expected_indent: int) -> dict[str, Any]:
        nonlocal index
        result: dict[str, Any] = {}
        while index < len(prepared):
            indent, content = prepared[index]
            if indent < expected_indent:
                break
            if indent != expected_indent or content.startswith("- "):
                break
            key, sep, remainder = content.partition(":")
            if not sep:
                raise ValueError(f"无法解析 YAML 行: {content!r}")
            index += 1
            key = key.strip()
            remainder = remainder.strip()
            if remainder:
                result[key] = parse_scalar(remainder)
                continue
            if index < len(prepared) and prepared[index][0] > indent:
                result[key] = parse_block(prepared[index][0])
            else:
                result[key] = None
        return result

    def parse_list(expected_indent: int) -> list[Any]:
        nonlocal index
        result: list[Any] = []
        while index < len(prepared):
            indent, content = prepared[index]
            if indent < expected_indent:
                break
            if indent != expected_indent or not content.startswith("- "):
                break
            item_text = content[2:].strip()
            index += 1
            if not item_text:
                if index < len(prepared) and prepared[index][0] > indent:
                    result.append(parse_block(prepared[index][0]))
                else:
                    result.append(None)
                continue
            if ":" in item_text:
                key, _, remainder = item_text.partition(":")
                item: dict[str, Any] = {}
                key = key.strip()
                remainder = remainder.strip()
                if remainder:
                    item[key] = parse_scalar(remainder)
                elif index < len(prepared) and prepared[index][0] > indent:
                    item[key] = parse_block(prepared[index][0])
                else:
                    item[key] = None
                if index < len(prepared) and prepared[index][0] > indent:
                    extra = parse_dict(prepared[index][0])
                    item.update(extra)
                result.append(item)
                continue
            result.append(parse_scalar(item_text))
        return result

    if not prepared:
        return {}
    return parse_block(prepared[0][0])


def normalize_tex_whitespace(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def parse_optional_args(text: str | None) -> dict[str, str]:
    if not text:
        return {}
    return {match.group(1): match.group(2).strip() for match in OPTION_PAIR_RE.finditer(text)}


def normalize_question_key(question_no: str) -> str:
    sanitized = re.sub(r"[^0-9A-Za-z]+", "_", question_no).strip("_")
    return sanitized or "unknown"


def find_latest_section(sections: list[tuple[int, str]], position: int) -> str | None:
    if not sections:
        return None
    positions = [entry[0] for entry in sections]
    index = bisect_right(positions, position) - 1
    if index < 0:
        return None
    return sections[index][1]


def validate_question_options(adapter: CollectionAdapter, file_path: Path, environment: str, options: dict[str, str]) -> None:
    required = adapter.contract.required_options_by_env.get(environment, ())
    missing = [name for name in required if name not in options]
    if missing:
        joined = ", ".join(missing)
        raise ContractViolation(f"{file_path} 中的 {environment} 缺少必填参数: {joined}")


def extract_question_records(
    adapter: CollectionAdapter,
    profile: CollectionProfile,
    subcollection: SubcollectionContext,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    allowed_envs = set(adapter.contract.allowed_question_envs)
    year_value = adapter.resolve_year(subcollection)

    for paper_meta in subcollection.meta.get("papers", []):
        paper = adapter.parse_paper_context(subcollection, paper_meta)
        for match in QUESTION_BLOCK_RE.finditer(paper.text):
            environment = match.group(1)
            if environment not in allowed_envs:
                raise ContractViolation(f"{paper.file_path} 出现未授权题目环境: {environment}")

            options = parse_optional_args(match.group(2))
            validate_question_options(adapter, paper.file_path, environment, options)

            latex_source = match.group(0).strip() + "\n"
            question_no = str(options["index"])
            section_title = find_latest_section(paper.sections, match.start())
            question_type = adapter.classify_question_type(environment, latex_source, section_title, options)
            asset_refs = sorted(set(INCLUDEGRAPHICS_RE.findall(latex_source)))

            record = {
                "question_id": adapter.build_question_id(profile, subcollection, paper, question_no),
                "collection_id": profile.collection_id,
                "subcollection_id": subcollection.subcollection_id,
                "paper_id": paper.paper_id,
                "question_no": question_no,
                "question_type": question_type,
                "source_file": str(paper.file_path.relative_to(adapter.repo_root)),
                "source_anchor": adapter.build_source_anchor(paper, question_no),
                "latex_source": latex_source,
                "subject": profile.subject,
                "stage": profile.stage,
                "origin_type": profile.origin_type,
                "year": year_value,
                "curriculum": None,
                "paper_title": paper.paper_title,
                "asset_refs": asset_refs,
                "extra_meta": {
                    "environment": environment,
                    "index": options.get("index"),
                    "points": options.get("points"),
                    "section_title": section_title,
                    "paper_anchor": paper.source_anchor_prefix,
                    "paper_display_title": paper.display_title,
                    "paper_subtitle": paper.subtitle,
                },
            }
            records.append(record)
    return records


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.write_text(
        "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records),
        encoding="utf-8",
    )


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        records.append(json.loads(stripped))
    return records


def ensure_database(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def upsert_collection(connection: sqlite3.Connection, profile: CollectionProfile, timestamp: str) -> None:
    connection.execute(
        """
        INSERT INTO collections (
          collection_id, title, subject, stage, template, source_type,
          subcollection_key, root_path, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(collection_id) DO UPDATE SET
          title = excluded.title,
          subject = excluded.subject,
          stage = excluded.stage,
          template = excluded.template,
          source_type = excluded.source_type,
          subcollection_key = excluded.subcollection_key,
          root_path = excluded.root_path,
          updated_at = excluded.updated_at
        """,
        (
            profile.collection_id,
            profile.title,
            profile.subject,
            profile.stage,
            profile.template,
            profile.source_type,
            profile.subcollection_key,
            profile.root_path,
            timestamp,
            timestamp,
        ),
    )


def upsert_subcollection(
    connection: sqlite3.Connection,
    profile: CollectionProfile,
    subcollection: SubcollectionContext,
    sort_order: int,
    timestamp: str,
) -> None:
    connection.execute(
        """
        INSERT INTO subcollections (
          subcollection_pk, collection_id, subcollection_id, title, entry_tex,
          output_pdf, sort_order, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(subcollection_pk) DO UPDATE SET
          title = excluded.title,
          entry_tex = excluded.entry_tex,
          output_pdf = excluded.output_pdf,
          sort_order = excluded.sort_order,
          updated_at = excluded.updated_at
        """,
        (
            f"{profile.collection_id}/{subcollection.subcollection_id}",
            profile.collection_id,
            subcollection.subcollection_id,
            str(subcollection.meta["title"]),
            str(subcollection.meta.get("entry") or ""),
            str(subcollection.meta.get("output_pdf") or ""),
            sort_order,
            timestamp,
            timestamp,
        ),
    )


def upsert_question_core(connection: sqlite3.Connection, record: dict[str, Any], timestamp: str) -> None:
    connection.execute(
        """
        INSERT INTO question_core (
          question_id, collection_id, subcollection_id, paper_id, question_no,
          question_type, source_file, source_anchor, latex_source, subject,
          stage, origin_type, year, curriculum, paper_title, asset_refs_json,
          extra_meta_json, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(question_id) DO UPDATE SET
          collection_id = excluded.collection_id,
          subcollection_id = excluded.subcollection_id,
          paper_id = excluded.paper_id,
          question_no = excluded.question_no,
          question_type = excluded.question_type,
          source_file = excluded.source_file,
          source_anchor = excluded.source_anchor,
          latex_source = excluded.latex_source,
          subject = excluded.subject,
          stage = excluded.stage,
          origin_type = excluded.origin_type,
          year = excluded.year,
          curriculum = excluded.curriculum,
          paper_title = excluded.paper_title,
          asset_refs_json = excluded.asset_refs_json,
          extra_meta_json = excluded.extra_meta_json,
          updated_at = excluded.updated_at
        """,
        (
            record["question_id"],
            record["collection_id"],
            record["subcollection_id"],
            record["paper_id"],
            record["question_no"],
            record["question_type"],
            record["source_file"],
            record["source_anchor"],
            record["latex_source"],
            record["subject"],
            record["stage"],
            record["origin_type"],
            record["year"],
            record["curriculum"],
            record["paper_title"],
            json.dumps(record.get("asset_refs", []), ensure_ascii=False),
            json.dumps(record.get("extra_meta", {}), ensure_ascii=False),
            timestamp,
            timestamp,
        ),
    )


DEFAULT_DB_PATH = REPO_ROOT / "db" / "annotation.sqlite3"


def resolve_collection_root(collection: str | None, collection_root: str | None) -> Path:
    if collection_root:
        path = Path(collection_root)
        return path if path.is_absolute() else (REPO_ROOT / path)
    if collection:
        return REPO_ROOT / "collections" / collection
    raise ValueError("必须提供 --collection 或 --collection-root")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="顶层题目索引与同步 CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    def add_collection_args(target: argparse.ArgumentParser) -> None:
        target.add_argument("--collection", help="collection id，例如 GK_MATH_2026_10YREAL_LXS")
        target.add_argument(
            "--collection-root",
            help="collection 根目录，可为相对仓库路径或绝对路径，例如 collections/GK_MATH_2026_10YREAL_LXS",
        )
        target.add_argument(
            "--subcollection",
            action="append",
            dest="subcollections",
            help="只处理指定子单元，可重复传入，例如 --subcollection 2024",
        )

    index_parser = subparsers.add_parser("index", help="从 paper*.tex 生成 questions.jsonl")
    add_collection_args(index_parser)

    sync_parser = subparsers.add_parser("sync", help="同步 questions.jsonl 到 SQLite")
    add_collection_args(sync_parser)
    sync_parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=f"SQLite 文件路径，默认 {DEFAULT_DB_PATH.relative_to(REPO_ROOT)}",
    )

    return parser


def run_index(collection_root: Path, selected_ids: list[str] | None) -> None:
    adapter = adapter_for_collection(collection_root)
    profile = adapter.load_collection_profile()
    contexts = adapter.iter_subcollections(selected_ids)

    for context in contexts:
        records = extract_question_records(adapter, profile, context)
        output_path = context.directory / str(context.meta.get("question_index") or "questions.jsonl")
        write_jsonl(output_path, records)
        print(
            f"{context.subcollection_id}: wrote {len(records)} questions -> "
            f"{output_path.relative_to(collection_root)}"
        )


def run_sync(collection_root: Path, selected_ids: list[str] | None, db_path: Path) -> None:
    resolved_db = db_path if db_path.is_absolute() else (REPO_ROOT / db_path)
    ensure_database(resolved_db)

    adapter = adapter_for_collection(collection_root)
    profile = adapter.load_collection_profile()
    contexts = adapter.iter_subcollections(selected_ids)
    timestamp = utc_now_iso()

    total_questions = 0
    with sqlite3.connect(resolved_db) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        upsert_collection(connection, profile, timestamp)

        sort_order_map = {
            subcollection_id: index
            for index, subcollection_id in enumerate(profile.subcollections, start=1)
        }

        for context in contexts:
            upsert_subcollection(connection, profile, context, sort_order_map[context.subcollection_id], timestamp)

            question_index = context.directory / str(context.meta.get("question_index") or "questions.jsonl")
            records = load_jsonl(question_index)
            if not records:
                raise ValueError(
                    f"{question_index} 为空，请先运行 "
                    f"`python3 automation/question_indexing.py index --collection {profile.collection_id}`"
                )

            for record in records:
                upsert_question_core(connection, record, timestamp)
            total_questions += len(records)
            print(f"{context.subcollection_id}: synced {len(records)} questions")

        connection.commit()

    relative_db = resolved_db.relative_to(REPO_ROOT) if resolved_db.is_relative_to(REPO_ROOT) else resolved_db
    print(f"done: {len(contexts)} subcollections, {total_questions} questions -> {relative_db}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    collection_root = resolve_collection_root(args.collection, args.collection_root)

    if args.command == "index":
        run_index(collection_root, args.subcollections)
        return
    if args.command == "sync":
        run_sync(collection_root, args.subcollections, args.db)
        return
    raise ValueError(f"未知命令: {args.command}")


if __name__ == "__main__":
    main()
