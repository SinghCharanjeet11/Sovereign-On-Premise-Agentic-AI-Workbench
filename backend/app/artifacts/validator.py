"""Reopen a generated file and check it says only what the evidence supports.

A citation to a document or page that was never retrieved is the most
damaging thing this system could ship, so it fails validation outright.
"""

from __future__ import annotations

import io
from dataclasses import dataclass, field

from app.artifacts.content import ApprovalNoteContent
from app.schemas.shared import Evidence


@dataclass
class ValidationReport:
    checks: list[dict] = field(default_factory=list)

    def check(self, name: str, ok: bool, message: str = "") -> None:
        self.checks.append(
            {"check": name, "result": "passed" if ok else "failed", "message": message}
        )

    @property
    def failures(self) -> list[str]:
        return [
            c["message"] or c["check"] for c in self.checks if c["result"] == "failed"
        ]

    @property
    def passed(self) -> bool:
        return bool(self.checks) and not self.failures

    def as_dict(self) -> dict:
        return {"passed": self.passed, "failures": self.failures, "checks": self.checks}


def _open(payload: bytes, artifact_type: str):
    if artifact_type == "docx":
        from docx import Document

        return Document(io.BytesIO(payload))
    if artifact_type == "xlsx":
        from openpyxl import load_workbook

        return load_workbook(io.BytesIO(payload))
    if artifact_type == "pptx":
        from pptx import Presentation

        return Presentation(io.BytesIO(payload))
    if artifact_type == "pdf":
        import fitz

        return fitz.open(stream=payload, filetype="pdf")
    if not payload:
        raise ValueError("empty file")
    return payload


def validate_opens(payload: bytes, artifact_type: str) -> ValidationReport:
    report = ValidationReport()
    try:
        _open(payload, artifact_type)
        report.check("opens", True)
    except Exception as exc:
        report.check("opens", False, f"the {artifact_type} file does not open: {exc}")
    return report


def _norm(name: str) -> str:
    return name.strip().lower()


def validate_docx(
    payload: bytes, content: ApprovalNoteContent, evidence: list[Evidence]
) -> ValidationReport:
    report = ValidationReport()
    try:
        document = _open(payload, "docx")
    except Exception as exc:
        report.check("opens", False, f"the document does not open: {exc}")
        return report
    report.check("opens", True)

    text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    report.check(
        "title_present",
        content.title in text,
        "" if content.title in text else "the title is missing from the document",
    )

    report.check(
        "has_findings",
        bool(content.findings),
        "" if content.findings else "the note contains no findings",
    )

    retrieved: dict[str, set[int]] = {}
    for item in evidence:
        retrieved.setdefault(_norm(item.document_name), set()).add(item.page)

    for index, finding in enumerate(content.findings, start=1):
        for citation in finding.citations:
            pages = retrieved.get(_norm(citation.document_name))
            if pages is None:
                report.check(
                    "citation_document",
                    False,
                    f"finding {index} cites {citation.document_name!r}, "
                    "which was never retrieved",
                )
            elif citation.page not in pages:
                report.check(
                    "citation_page",
                    False,
                    f"finding {index} cites {citation.document_name} "
                    f"p.{citation.page}, a page that was never retrieved",
                )

    if content.findings and not any(f.citations for f in content.findings):
        report.check("citations", False, "all findings cite nothing")
    else:
        report.check("citations", True)

    return report
