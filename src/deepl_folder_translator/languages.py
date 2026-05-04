from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TargetLanguage:
    ui_code: str
    deepl_code: str
    folder_name: str
    label: str


SUPPORTED_TARGET_LANGUAGES: dict[str, TargetLanguage] = {
    "EN": TargetLanguage(ui_code="EN", deepl_code="EN-US", folder_name="English", label="English"),
    "ES": TargetLanguage(ui_code="ES", deepl_code="ES", folder_name="Spanish", label="Spanish"),
}


def normalize_target_language(value: str) -> TargetLanguage:
    """Return supported target-language settings from a UI/CLI value.

    The user-facing values are EN and ES. DeepL requires a more specific English
    variant, so EN maps to EN-US by default.
    """
    key = value.strip().upper()
    if key not in SUPPORTED_TARGET_LANGUAGES:
        allowed = ", ".join(sorted(SUPPORTED_TARGET_LANGUAGES))
        raise ValueError(f"Unsupported target language '{value}'. Allowed values: {allowed}.")
    return SUPPORTED_TARGET_LANGUAGES[key]
