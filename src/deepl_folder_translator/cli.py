from __future__ import annotations

import argparse
from pathlib import Path

from .config import load_config
from .deepl_service import DeepLTranslator
from .document_translator import translate_documents_in_folder, write_document_report
from .filename_translator import translate_file_names, write_filename_report
from .languages import normalize_target_language

# Predefined variable requested in the requirements. Change this value for your default folder.
PREDEFINED_FILE_NAME_FOLDER = Path("./German")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Translate German file names and documents to English or Spanish using DeepL."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    names = subparsers.add_parser(
        "names", help="Translate all file names recursively and write a CSV preview report."
    )
    names.add_argument("--folder", type=Path, default=PREDEFINED_FILE_NAME_FOLDER)
    names.add_argument("--report", type=Path, default=Path("translation_report_names.csv"))
    names.add_argument(
        "--target-lang",
        choices=["EN", "ES"],
        default="EN",
        help="Destination language: EN for English or ES for Spanish.",
    )

    docs = subparsers.add_parser(
        "documents", help="Translate supported documents recursively into ../English or ../Spanish."
    )
    docs.add_argument("--folder", type=Path, required=True)
    docs.add_argument("--report", type=Path, default=Path("translation_report_documents.csv"))
    docs.add_argument(
        "--target-lang",
        choices=["EN", "ES"],
        default="EN",
        help="Destination language: EN for English or ES for Spanish.",
    )

    subparsers.add_parser("ui", help="Open the graphical UI.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "ui":
        from .ui import main as ui_main

        ui_main()
        return

    config = load_config()
    translator = DeepLTranslator(config.deepl_auth_key)

    if args.command == "names":
        target = normalize_target_language(args.target_lang)
        results = translate_file_names(
            args.folder, translator, source_lang=config.source_lang, target_lang=target.ui_code
        )
        write_filename_report(results, args.report)
        print(f"Wrote file-name report: {args.report}")
        print(f"Successful: {sum(item.success for item in results)} / {len(results)}")
    elif args.command == "documents":
        target = normalize_target_language(args.target_lang)
        results = translate_documents_in_folder(
            args.folder, translator, source_lang=config.source_lang, target_lang=target.ui_code
        )
        write_document_report(results, args.report)
        print(f"Wrote document report: {args.report}")
        print(f"Successful: {sum(item.success for item in results)} / {len(results)}")
