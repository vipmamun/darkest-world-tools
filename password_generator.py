#!/usr/bin/env python3
"""Darkest World - Strong Password Generator by VIP MAMUN.

Standalone entry point; the full toolkit lives in dw.py.
Usage: python3 password_generator.py [count] [length]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dwtools.passwords import generate, strength  # noqa: E402

if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    length = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    print("🌑 Darkest World Password Generator")
    for i in range(count):
        pwd = generate(length)
        print(f"{i + 1}. {pwd}   [{strength(pwd)['label']}]")
