"""File organizer: sort a folder's files into category subfolders."""
import os
import shutil

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".ico"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".webm", ".3gp"},
    "Audio": {".mp3", ".wav", ".ogg", ".m4a", ".flac", ".aac"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".xls", ".xlsx", ".ppt", ".pptx", ".csv"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".java", ".c", ".cpp", ".sh", ".json", ".xml"},
    "Apps": {".apk", ".exe", ".msi", ".deb", ".dmg"},
}
_EXT_TO_CATEGORY = {ext: cat for cat, exts in CATEGORIES.items() for ext in exts}


def category_for(filename: str) -> str:
    return _EXT_TO_CATEGORY.get(os.path.splitext(filename)[1].lower(), "Others")


def plan(directory: str) -> dict:
    """Return {category: [filenames]} for files directly inside directory."""
    result = {}
    for name in sorted(os.listdir(directory)):
        full = os.path.join(directory, name)
        if os.path.isfile(full):
            result.setdefault(category_for(name), []).append(name)
    return result


def organize(directory: str, apply: bool = False) -> dict:
    """Move files into category subfolders. Dry-run unless apply=True.

    Never overwrites: if a name already exists in the target folder,
    a numeric suffix is added (file_1.txt, file_2.txt, ...).
    """
    moves = plan(directory)
    if not apply:
        return moves
    for category, names in moves.items():
        target_dir = os.path.join(directory, category)
        os.makedirs(target_dir, exist_ok=True)
        for name in names:
            src = os.path.join(directory, name)
            dst = os.path.join(target_dir, name)
            if os.path.exists(dst):
                stem, ext = os.path.splitext(name)
                counter = 1
                while os.path.exists(dst):
                    dst = os.path.join(target_dir, f"{stem}_{counter}{ext}")
                    counter += 1
            shutil.move(src, dst)
    return moves
