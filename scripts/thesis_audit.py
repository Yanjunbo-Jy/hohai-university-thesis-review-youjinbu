#!/usr/bin/env python3
"""Read-only audit helpers for Chinese master/doctoral thesis DOCX/PDF files."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader


DEFENSIVE_MARKERS = (
    "只作", "仅作", "不用于", "不能据此", "尚不能", "不足以", "难以",
    "仍需", "尚待", "未必", "不代表", "不等于", "不能直接", "不构成",
    "不作", "不将", "不予", "不宜", "尚未", "未计入", "不能单独",
    "不能把", "不以", "不作为", "不能证明", "有待", "并不", "无从",
    "未作", "不能确定", "不作推断", "不能替代",
)


def norm_citation_group(text: str) -> list[int]:
    out: list[int] = []
    for part in text.replace("，", ",").split(","):
        part = part.strip()
        if not part:
            continue
        if any(ch in part for ch in "-‑–—~"):
            a, b = re.split(r"[-‑–—~]", part, 1)
            if a.isdigit() and b.isdigit():
                out.extend(range(int(a), int(b) + 1))
        elif part.isdigit():
            out.append(int(part))
    return out


def count_bookmarks(items) -> int:
    total = 0
    for item in items or []:
        total += count_bookmarks(item) if isinstance(item, list) else 1
    return total


def audit_docx(path: Path) -> dict:
    doc = Document(path)
    ps = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    fig_nums: list[tuple[int, int]] = []
    tab_nums: list[tuple[int, int]] = []
    for text in ps:
        m = re.match(r"^图(\d+)\.(\d+)\s", text)
        if m:
            fig_nums.append((int(m.group(1)), int(m.group(2))))
        m = re.match(r"^表(\d+)\.(\d+)\s", text)
        if m:
            tab_nums.append((int(m.group(1)), int(m.group(2))))

    refs = []
    citations = []
    if "参考文献" in ps:
        ri = ps.index("参考文献")
        end = ps.index("致谢") if "致谢" in ps[ri:] else len(ps)
        refs = ps[ri + 1 : end]
        body_start = ps.index("第一章 绪论") if "第一章 绪论" in ps else 0
        body = ps[body_start:ri]
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    body.append(cell.text)
        seen: set[int] = set()
        for text in body:
            for group in re.findall(r"\[([0-9,，\-‑–—~\s]+)\]", text):
                for n in norm_citation_group(group):
                    if n not in seen:
                        seen.add(n)
                        citations.append(n)

    pre = []
    ab = []
    if "前言" in ps and "摘要" in ps:
        pre = ps[ps.index("前言") + 1 : ps.index("摘要")]
    if "摘要" in ps and "ABSTRACT" in ps:
        ab = ps[ps.index("摘要") + 1 : ps.index("ABSTRACT")]

    return {
        "path": str(path),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "paragraphs_nonempty": len(ps),
        "sections": len(doc.sections),
        "tables": len(doc.tables),
        "inline_shapes": len(doc.inline_shapes),
        "core_title": doc.core_properties.title,
        "core_author": doc.core_properties.author,
        "last_modified_by": doc.core_properties.last_modified_by,
        "comments": len(doc.comments) if hasattr(doc, "comments") else None,
        "tracked_changes": len(doc.element.xpath(".//w:ins|.//w:del")),
        "figures": len(fig_nums),
        "tables_numbered": len(tab_nums),
        "preface_paragraphs": len(pre),
        "preface_chars": sum(map(len, pre)),
        "preface_lengths": [len(x) for x in pre],
        "abstract_paragraphs": len(ab),
        "abstract_chars": sum(len(x) for x in ab[:-1]) if ab else 0,
        "references": len(refs),
        "citations_unique": len(citations),
        "citations_first_order": citations == list(range(1, len(refs) + 1)),
    }


def audit_pdf(path: Path) -> dict:
    reader = PdfReader(path)
    short = []
    for i, page in enumerate(reader.pages, 1):
        text = (page.extract_text() or "").strip()
        if len(text) < 90:
            short.append((i, len(text)))
    return {
        "path": str(path),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "pages": len(reader.pages),
        "metadata": dict(reader.metadata or {}),
        "bookmarks": count_bookmarks(reader.outline or []),
        "short_pages": short,
    }


def compare_docx(a: Path, b: Path, max_ops: int = 30) -> None:
    pa = [p.text.strip() for p in Document(a).paragraphs if p.text.strip()]
    pb = [p.text.strip() for p in Document(b).paragraphs if p.text.strip()]
    matcher = difflib.SequenceMatcher(None, pa, pb, autojunk=False)
    print(f"\nDOCX paragraph diff: {a.name} vs {b.name}")
    shown = 0
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        print(f"\n[{tag}]")
        for text in pa[i1:i2]:
            print("-", text[:500])
        for text in pb[j1:j2]:
            print("+", text[:500])
        shown += 1
        if shown >= max_ops:
            print("\n... additional edits omitted ...")
            break


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("target", help="DOCX/PDF path or directory")
    parser.add_argument("--pdf", help="Optional PDF path when target is DOCX")
    parser.add_argument("--compare", help="Optional second DOCX for paragraph diff")
    args = parser.parse_args()

    target = Path(args.target)
    docx_files = sorted(target.glob("*.docx")) if target.is_dir() else [target]
    for docx in docx_files:
        if docx.suffix.lower() != ".docx":
            continue
        info = audit_docx(docx)
        print("\n=== DOCX ===")
        for key, value in info.items():
            print(f"{key}: {value}")
        pdf = docx.with_suffix(".pdf")
        if args.pdf and docx == target:
            pdf = Path(args.pdf)
        if pdf.exists():
            print(f"\n=== PDF: {pdf.name} ===")
            for key, value in audit_pdf(pdf).items():
                print(f"{key}: {value}")

    if args.compare:
        compare_docx(Path(args.compare), target if target.suffix.lower() == ".docx" else docx_files[0])


if __name__ == "__main__":
    main()
