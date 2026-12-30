"""Text tools: counting, case conversion, slugify, reversal."""
import re
from collections import Counter


def count(text: str) -> dict:
    words = text.split()
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    return {
        "characters": len(text),
        "characters_no_spaces": len(text.replace(" ", "")),
        "words": len(words),
        "sentences": len(sentences),
        "lines": text.count("\n") + 1 if text else 0,
        "reading_time_min": round(len(words) / 200, 2),
    }


def convert_case(text: str, mode: str) -> str:
    mode = mode.lower()
    if mode == "upper":
        return text.upper()
    if mode == "lower":
        return text.lower()
    if mode == "title":
        return text.title()
    if mode == "sentence":
        return text[:1].upper() + text[1:].lower() if text else text
    if mode == "swap":
        return text.swapcase()
    if mode == "camel":
        parts = re.split(r"[^A-Za-z0-9]+", text.strip())
        parts = [p for p in parts if p]
        if not parts:
            return ""
        return parts[0].lower() + "".join(p.capitalize() for p in parts[1:])
    if mode == "snake":
        return re.sub(r"[^A-Za-z0-9]+", "_", text.strip()).strip("_").lower()
    if mode == "kebab":
        return re.sub(r"[^A-Za-z0-9]+", "-", text.strip()).strip("-").lower()
    raise ValueError(f"unknown case mode: {mode} (upper/lower/title/sentence/swap/camel/snake/kebab)")


def slugify(text: str) -> str:
    return convert_case(text, "kebab")


def reverse(text: str) -> str:
    return text[::-1]


def word_frequency(text: str, top: int = 10) -> list:
    words = re.findall(r"[A-Za-z0-9']+", text.lower())
    return Counter(words).most_common(top)
