import pytest

from deepl_folder_translator.languages import normalize_target_language


def test_normalize_target_language_english() -> None:
    target = normalize_target_language("EN")
    assert target.deepl_code == "EN-US"
    assert target.folder_name == "English"


def test_normalize_target_language_spanish() -> None:
    target = normalize_target_language("es")
    assert target.deepl_code == "ES"
    assert target.folder_name == "Spanish"


def test_normalize_target_language_rejects_unsupported() -> None:
    with pytest.raises(ValueError):
        normalize_target_language("FR")
