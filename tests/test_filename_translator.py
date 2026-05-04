from pathlib import Path

from deepl_folder_translator.filename_translator import sanitize_file_stem, translate_file_names


class FakeTranslator:
    def translate_text(self, text: str, *, source_lang: str, target_lang: str) -> str:
        translations = {
            ("Rechnung Januar", "EN-US"): "Invoice January",
            ("Rechnung Januar", "ES"): "Factura Enero",
            ("bad", "EN-US"): "bad:name",
        }
        return translations.get((text, target_lang), text)

    def translate_document(self, input_path: Path, output_path: Path, *, source_lang: str, target_lang: str) -> None:
        output_path.write_text(input_path.read_text(encoding="utf-8"), encoding="utf-8")


def test_sanitize_file_stem() -> None:
    assert sanitize_file_stem("bad:name?") == "bad-name-"


def test_translate_file_names_to_english(tmp_path: Path) -> None:
    (tmp_path / "Rechnung Januar.pdf").write_text("x", encoding="utf-8")

    results = translate_file_names(tmp_path, FakeTranslator(), target_lang="EN")

    assert len(results) == 1
    assert results[0].success is True
    assert results[0].translated_name == "Invoice January.pdf"


def test_translate_file_names_to_spanish(tmp_path: Path) -> None:
    (tmp_path / "Rechnung Januar.pdf").write_text("x", encoding="utf-8")

    results = translate_file_names(tmp_path, FakeTranslator(), target_lang="ES")

    assert len(results) == 1
    assert results[0].success is True
    assert results[0].translated_name == "Factura Enero.pdf"
