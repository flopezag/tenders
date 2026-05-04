from pathlib import Path

from deepl_folder_translator.scanner import list_files_recursively, output_root_for_selected_folder


def test_list_files_recursively(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested" / "b.pdf").write_text("b", encoding="utf-8")

    files = list_files_recursively(tmp_path)

    assert [path.name for path in files] == ["a.txt", "b.pdf"]


def test_output_root_for_selected_folder(tmp_path: Path) -> None:
    german = tmp_path / "German"
    german.mkdir()

    assert output_root_for_selected_folder(german) == tmp_path / "English"
