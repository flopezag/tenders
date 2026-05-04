from __future__ import annotations

import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

from .config import load_config
from .deepl_service import DeepLTranslator
from .document_translator import translate_documents_in_folder, write_document_report
from .filename_translator import translate_file_names, write_filename_report
from .languages import normalize_target_language, SUPPORTED_TARGET_LANGUAGES


class TranslatorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("DeepL German Folder Translator")
        self.geometry("980x680")
        self.selected_folder = tk.StringVar()
        self.target_language = tk.StringVar(value="EN")
        self.status = tk.StringVar(value="Ready")
        self._queue: queue.Queue[str] = queue.Queue()
        self._build_widgets()
        self.after(150, self._drain_queue)

    def _build_widgets(self) -> None:
        root = ttk.Frame(self, padding=16)
        root.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(root, text="DeepL Folder Translator", font=("TkDefaultFont", 18, "bold"))
        title.pack(anchor="w")

        description = ttk.Label(
            root,
            text=(
                "Select a German folder, choose English or Spanish, preview translated "
                "file names, or translate supported documents into the corresponding sibling folder."
            ),
        )
        description.pack(anchor="w", pady=(4, 16))

        folder_row = ttk.Frame(root)
        folder_row.pack(fill=tk.X)
        ttk.Entry(folder_row, textvariable=self.selected_folder).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(folder_row, text="Browse...", command=self._browse).pack(side=tk.LEFT, padx=(8, 0))

        language_row = ttk.Frame(root)
        language_row.pack(fill=tk.X, pady=(10, 0))
        ttk.Label(language_row, text="Target language:").pack(side=tk.LEFT)
        language_options = [f"{code} - {lang.label}" for code, lang in SUPPORTED_TARGET_LANGUAGES.items()]
        self.language_combo = ttk.Combobox(language_row, values=language_options, state="readonly", width=18)
        self.language_combo.current(0)
        self.language_combo.pack(side=tk.LEFT, padx=(8, 0))
        self.language_combo.bind("<<ComboboxSelected>>", self._on_language_changed)

        button_row = ttk.Frame(root)
        button_row.pack(fill=tk.X, pady=12)
        ttk.Button(button_row, text="Translate File Names Report", command=self._start_names).pack(side=tk.LEFT)
        ttk.Button(button_row, text="Translate Documents", command=self._start_documents).pack(side=tk.LEFT, padx=8)
        ttk.Button(button_row, text="Clear Output", command=self._clear_output).pack(side=tk.LEFT)

        ttk.Label(root, textvariable=self.status).pack(anchor="w", pady=(4, 4))
        self.output = scrolledtext.ScrolledText(root, wrap=tk.WORD, height=30)
        self.output.pack(fill=tk.BOTH, expand=True)


    def _on_language_changed(self, _event=None) -> None:  # type: ignore[no-untyped-def]
        selected = self.language_combo.get().split(" - ", maxsplit=1)[0]
        self.target_language.set(selected)

    def _target_language(self):  # type: ignore[no-untyped-def]
        return normalize_target_language(self.target_language.get())

    def _browse(self) -> None:
        folder = filedialog.askdirectory(title="Select German folder")
        if folder:
            self.selected_folder.set(folder)

    def _selected_path(self) -> Path | None:
        value = self.selected_folder.get().strip()
        if not value:
            messagebox.showerror("Folder missing", "Please select a folder first.")
            return None
        path = Path(value)
        if not path.exists() or not path.is_dir():
            messagebox.showerror("Invalid folder", f"The selected path is not a folder:\n{path}")
            return None
        return path

    def _translator(self) -> DeepLTranslator:
        config = load_config()
        return DeepLTranslator(config.deepl_auth_key)

    def _start_names(self) -> None:
        folder = self._selected_path()
        if folder is None:
            return
        self._run_in_thread(lambda: self._translate_names(folder))

    def _start_documents(self) -> None:
        folder = self._selected_path()
        if folder is None:
            return
        self._run_in_thread(lambda: self._translate_documents(folder))

    def _run_in_thread(self, target) -> None:  # type: ignore[no-untyped-def]
        self.status.set("Running...")
        threading.Thread(target=target, daemon=True).start()

    def _translate_names(self, folder: Path) -> None:
        try:
            target = self._target_language()
            self._queue.put(f"Translating file names under: {folder} to {target.label}\n")
            translator = self._translator()
            config = load_config()
            results = translate_file_names(
                folder, translator, source_lang=config.source_lang, target_lang=target.ui_code
            )
            report = folder / "translation_report_names.csv"
            write_filename_report(results, report)
            for item in results:
                if item.success:
                    self._queue.put(f"OK name: {item.source_path.name} -> {item.translated_name}\n")
                else:
                    self._queue.put(f"ERROR name: {item.source_path} | {item.error}\n")
            self._queue.put(f"\nReport written: {report}\n")
        except Exception as exc:  # noqa: BLE001
            self._queue.put(f"FATAL: {exc}\n")
        finally:
            self._queue.put("__DONE__")

    def _translate_documents(self, folder: Path) -> None:
        try:
            target = self._target_language()
            self._queue.put(f"Translating documents under: {folder} to {target.label}\n")
            self._queue.put(f"Output folder: {folder.parent / target.folder_name}\n\n")
            translator = self._translator()
            config = load_config()
            results = translate_documents_in_folder(
                folder, translator, source_lang=config.source_lang, target_lang=target.ui_code
            )
            report = folder / "translation_report_documents.csv"
            write_document_report(results, report)
            for item in results:
                if item.success:
                    self._queue.put(f"OK document: {item.source_path} -> {item.output_path}\n")
                else:
                    self._queue.put(
                        "MANUAL ACTION REQUIRED: "
                        f"{item.source_path}\nReason: {item.error}\n"
                        "Suggestion: check format, file size, password protection, API quota, or translate manually in DeepL.\n\n"
                    )
            self._queue.put(f"\nReport written: {report}\n")
        except Exception as exc:  # noqa: BLE001
            self._queue.put(f"FATAL: {exc}\n")
        finally:
            self._queue.put("__DONE__")

    def _drain_queue(self) -> None:
        while True:
            try:
                message = self._queue.get_nowait()
            except queue.Empty:
                break
            if message == "__DONE__":
                self.status.set("Finished")
            else:
                self.output.insert(tk.END, message)
                self.output.see(tk.END)
        self.after(150, self._drain_queue)

    def _clear_output(self) -> None:
        self.output.delete("1.0", tk.END)
        self.status.set("Ready")


def main() -> None:
    app = TranslatorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
