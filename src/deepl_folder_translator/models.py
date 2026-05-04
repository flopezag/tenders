from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileNameTranslation:
    source_path: Path
    translated_name: str
    translated_path_preview: Path
    success: bool
    error: str | None = None


@dataclass(frozen=True)
class DocumentTranslationResult:
    source_path: Path
    output_path: Path | None
    success: bool
    error: str | None = None
