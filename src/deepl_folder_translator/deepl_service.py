from __future__ import annotations

from pathlib import Path
from typing import Protocol


class TextTranslator(Protocol):
    def translate_text(self, text: str, *, source_lang: str, target_lang: str) -> str:
        ...

    def translate_document(self, input_path: Path, output_path: Path, *, source_lang: str, target_lang: str) -> None:
        ...


class DeepLTranslator:
    """Small wrapper around the official DeepL Python library.

    The import is intentionally lazy so unit tests can run without installing or calling DeepL.
    """

    def __init__(self, auth_key: str) -> None:
        import deepl

        self._client = deepl.Translator(auth_key)

    def translate_text(self, text: str, *, source_lang: str = "DE", target_lang: str = "EN-US") -> str:
        result = self._client.translate_text(text, source_lang=source_lang, target_lang=target_lang)
        return str(result.text)

    def translate_document(
        self,
        input_path: Path,
        output_path: Path,
        *,
        source_lang: str = "DE",
        target_lang: str = "EN-US",
    ) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self._client.translate_document_from_filepath(
            str(input_path),
            str(output_path),
            source_lang=source_lang,
            target_lang=target_lang,
        )
