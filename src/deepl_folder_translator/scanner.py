from __future__ import annotations

from pathlib import Path


def list_files_recursively(folder: Path) -> list[Path]:
    """Return all files below folder, sorted for deterministic output."""
    folder = Path(folder).expanduser().resolve()
    if not folder.exists():
        raise FileNotFoundError(f"Folder does not exist: {folder}")
    if not folder.is_dir():
        raise NotADirectoryError(f"Path is not a folder: {folder}")
    return sorted(path for path in folder.rglob("*") if path.is_file())


def output_root_for_selected_folder(selected_folder: Path, output_folder_name: str = "English") -> Path:
    """Return ../<language-folder> relative to the selected folder."""
    selected_folder = Path(selected_folder).expanduser().resolve()
    return selected_folder.parent / output_folder_name
