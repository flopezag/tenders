from pathlib import Path

from deepl_folder_translator.document_translator import is_supported_document, translate_documents_in_folder


class FakeTranslator:
    def translate_text(self, text: str, *, source_lang: str, target_lang: str) -> str:
        translations = {
            ("Bericht", "EN-US"): "Report",
            ("Unterlage", "EN-US"): "Document",
            ("Bericht", "ES"): "Informe",
            ("Unterlage", "ES"): "Documento",
        }
        return translations.get((text, target_lang), text)

    def translate_document(self, input_path: Path, output_path: Path, *, source_lang: str, target_lang: str) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(input_path.read_bytes())


def test_is_supported_document() -> None:
    assert is_supported_document(Path("file.docx"))
    assert is_supported_document(Path("file.pdf"))
    assert not is_supported_document(Path("file.exe"))


def test_translate_documents_in_folder_preserves_subfolders_to_english(tmp_path: Path) -> None:
    german = tmp_path / "German"
    nested = german / "Sub"
    nested.mkdir(parents=True)
    (nested / "Bericht.txt").write_text("Hallo", encoding="utf-8")

    results = translate_documents_in_folder(german, FakeTranslator(), target_lang="EN")

    assert len(results) == 1
    assert results[0].success is True
    assert results[0].output_path == tmp_path / "English" / "Sub" / "Report.txt"
    assert results[0].output_path.read_text(encoding="utf-8") == "Hallo"


def test_translate_documents_in_folder_preserves_subfolders_to_spanish(tmp_path: Path) -> None:
    german = tmp_path / "German"
    nested = german / "Sub"
    nested.mkdir(parents=True)
    (nested / "Bericht.txt").write_text("Hallo", encoding="utf-8")

    results = translate_documents_in_folder(german, FakeTranslator(), target_lang="ES")

    assert len(results) == 1
    assert results[0].success is True
    assert results[0].output_path == tmp_path / "Spanish" / "Sub" / "Informe.txt"


def test_translate_documents_reports_unsupported_files(tmp_path: Path) -> None:
    german = tmp_path / "German"
    german.mkdir()
    (german / "app.exe").write_text("binary", encoding="utf-8")

    results = translate_documents_in_folder(german, FakeTranslator())

    assert len(results) == 1
    assert results[0].success is False
    assert "Unsupported file extension" in str(results[0].error)
