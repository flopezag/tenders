from __future__ import annotations

import csv
import re
from pathlib import Path

from .deepl_service import TextTranslator
from .languages import normalize_target_language
from .models import FileNameTranslation
from .scanner import list_files_recursively

_WINDOWS_FORBIDDEN_CHARS = r'<>:"/\\|?*'
_SAFE_NAME_RE = re.compile(f"[{re.escape(_WINDOWS_FORBIDDEN_CHARS)}]")


def sanitize_file_stem(stem: str) -> str:
    """Sanitize translated file stems while keeping them readable."""
    cleaned = _SAFE_NAME_RE.sub("-", stem).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = cleaned.rstrip(". ")
    return cleaned or "translated"


def translate_file_names(
    folder: Path,
    translator: TextTranslator,
    *,
    source_lang: str = "DE",
    target_lang: str = "EN",
) -> list[FileNameTranslation]:
    """Translate file names recursively without renaming original files.

    The function returns a preview/report. This is safer than automatically renaming the user's
    source files, and it still satisfies the discovery/translation requirement.
    """
    target = normalize_target_language(target_lang)
    files = list_files_recursively(folder)
    results: list[FileNameTranslation] = []
    for source_path in files:
        try:
            translated_stem = translator.translate_text(
                source_path.stem,
                source_lang=source_lang,
                target_lang=target.deepl_code,
            )
            safe_stem = sanitize_file_stem(translated_stem)
            translated_name = f"{safe_stem}{source_path.suffix}"
            translated_path_preview = source_path.with_name(translated_name)
            results.append(
                FileNameTranslation(
                    source_path=source_path,
                    translated_name=translated_name,
                    translated_path_preview=translated_path_preview,
                    success=True,
                )
            )
        except Exception as exc:  # noqa: BLE001 - report per-file API failures to UI/user
            results.append(
                FileNameTranslation(
                    source_path=source_path,
                    translated_name=source_path.name,
                    translated_path_preview=source_path,
                    success=False,
                    error=str(exc),
                )
            )
    return results


def write_filename_report(results: list[FileNameTranslation], output_csv: Path) -> None:
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    with output_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["source_path", "translated_name", "translated_path_preview", "success", "error"])
        for item in results:
            writer.writerow([
                str(item.source_path),
                item.translated_name,
                str(item.translated_path_preview),
                item.success,
                item.error or "",
            ])
