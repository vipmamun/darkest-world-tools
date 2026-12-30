"""Hash generation for text and files (md5 / sha1 / sha256 / sha512)."""
import hashlib
import os

ALGORITHMS = ("md5", "sha1", "sha224", "sha256", "sha384", "sha512")


def hash_text(text: str, algorithm: str = "sha256") -> str:
    algorithm = algorithm.lower()
    if algorithm not in ALGORITHMS:
        raise ValueError(f"unsupported algorithm: {algorithm} (choose from {', '.join(ALGORITHMS)})")
    return hashlib.new(algorithm, text.encode("utf-8")).hexdigest()


def hash_file(path: str, algorithm: str = "sha256", chunk_size: int = 65536) -> str:
    algorithm = algorithm.lower()
    if algorithm not in ALGORITHMS:
        raise ValueError(f"unsupported algorithm: {algorithm}")
    digest = hashlib.new(algorithm)
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hash_all(text: str) -> dict:
    return {algo: hash_text(text, algo) for algo in ("md5", "sha1", "sha256", "sha512")}


def file_size_human(path: str) -> str:
    size = os.path.getsize(path)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"
