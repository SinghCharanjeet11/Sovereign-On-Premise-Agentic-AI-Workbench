"""The structured content a model supplies and a generator renders.

The model never writes a file. It emits JSON matching these schemas, the JSON
is validated, and a deterministic generator turns it into bytes.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Severity = Literal["informational", "minor", "major", "critical"]


class Citation(BaseModel):
    document_name: str
    page: int
    section: str | None = None


class Finding(BaseModel):
    statement: str
    severity: Severity = "informational"
    citations: list[Citation] = Field(default_factory=list)


class ApprovalNoteContent(BaseModel):
    title: str
    summary: str
    findings: list[Finding] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    references: list[Citation] = Field(default_factory=list)


class Sheet(BaseModel):
    name: str
    columns: list[str]
    rows: list[list[Any]] = Field(default_factory=list)


class WorkbookContent(BaseModel):
    title: str
    sheets: list[Sheet] = Field(min_length=1)


class Slide(BaseModel):
    heading: str
    bullets: list[str] = Field(default_factory=list)
    notes: str = ""


class DeckContent(BaseModel):
    title: str
    subtitle: str = ""
    slides: list[Slide] = Field(default_factory=list)


# Handed to the model runtime as the structured-output schema. Only the fields
# the model should produce: references are derived, not drafted.
APPROVAL_NOTE_SCHEMA: dict = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "summary": {"type": "string"},
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "statement": {"type": "string"},
                    "severity": {
                        "type": "string",
                        "enum": ["informational", "minor", "major", "critical"],
                    },
                    "citations": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "document_name": {"type": "string"},
                                "page": {"type": "integer"},
                                "section": {"type": "string"},
                            },
                            "required": ["document_name", "page"],
                        },
                    },
                },
                "required": ["statement", "severity", "citations"],
            },
        },
        "recommendations": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["title", "summary", "findings", "recommendations"],
}
