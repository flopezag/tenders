from __future__ import annotations

import csv
from pathlib import Path

from .deepl_service import TextTranslator
from .filename_translator import sanitize_file_stem
from .languages import normalize_target_language
from .models import DocumentTranslationResult
from .scanner import list_files_recursively, output_root_for_selected_folder

SUPPORTED_DOCUMENT_EXTENSIONS = {
    ".doc",
    ".docx",
    ".pptx",
    ".xlsx",
    ".pdf",
    ".htm",
    ".html",
    ".txt",
    ".xlf",
    ".xliff",
    ".srt",
    ".jpg",
    ".jpeg",
    ".png",
}


def is_supported_document(path: Path) -> bool:
    return path.suffix.lower() in SUPPORTED_DOCUMENT_EXTENSIONS


def translated_output_path(
    source_path: Path,
    selected_folder: Path,
    output_root: Path,
    translator: TextTranslator,
    *,
    source_lang: str,
    target_lang: str,
) -> Path:
    relative_parent = source_path.relative_to(selected_folder).parent
    translated_stem = translator.translate_text(source_path.stem, source_lang=source_lang, target_lang=target_lang)
    safe_stem = sanitize_file_stem(translated_stem)
    return output_root / relative_parent / f"{safe_stem}{source_path.suffix}"


def translate_documents_in_folder(
    selected_folder: Path,
    translator: TextTranslator,
    *,
    source_lang: str = "DE",
    target_lang: str = "EN",
    output_root: Path | None = None,
) -> list[DocumentTranslationResult]:
    """Translate supported documents under selected_folder into ../English or ../Spanish.

    Relative subfolder structure is preserved. Unsupported file types are reported as failures
    with a manual-action error message. The public target_lang parameter accepts EN or ES; EN
    is mapped to DeepL's EN-US target code.
    """
    selected_folder = Path(selected_folder).expanduser().resolve()
    target = normalize_target_language(target_lang)
    deepl_target_lang = target.deepl_code
    output_root = (
        Path(output_root).expanduser().resolve()
        if output_root
        else output_root_for_selected_folder(selected_folder, target.folder_name)
    )

    results: list[DocumentTranslationResult] = []
    for source_path in list_files_recursively(selected_folder):
        if not is_supported_document(source_path):
            results.append(
                DocumentTranslationResult(
                    source_path=source_path,
                    output_path=None,
                    success=False,
                    error=(
                        f"Unsupported file extension '{source_path.suffix}'. "
                        "Translate manually or convert to a DeepL-supported format."
                    ),
                )
            )
            continue

        try:
            output_path = translated_output_path(
                source_path,
                selected_folder,
                output_root,
                translator,
                source_lang=source_lang,
                target_lang=deepl_target_lang,
            )
            translator.translate_document(
                source_path,
                output_path,
                source_lang=source_lang,
                target_lang=deepl_target_lang,
            )
            results.append(DocumentTranslationResult(source_path=source_path, output_path=output_path, success=True))
        except Exception as exc:  # noqa: BLE001 - UI needs actionable per-file error details
            results.append(
                DocumentTranslationResult(
                    source_path=source_path,
                    output_path=None,
                    success=False,
                    error=str(exc),
                )
            )
    return results


def write_document_report(results: list[DocumentTranslationResult], output_csv: Path) -> None:
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    with output_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["source_path", "output_path", "success", "error"])
        for item in results:
            writer.writerow([
                str(item.source_path),
                str(item.output_path or ""),
                item.success,
                item.error or "",
            ])
