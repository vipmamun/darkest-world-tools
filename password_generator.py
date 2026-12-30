#!/usr/bin/env python3
"""Darkest World - Strong Password Generator by VIP MAMUN"""
import secrets, string, sys

def generate(length=16):
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    while True:
        pwd = ''.join(secrets.choice(chars) for _ in range(length))
        if (any(c.islower() for c in pwd) and any(c.isupper() for c in pwd)
                and any(c.isdigit() for c in pwd) and any(c in "!@#$%^&*" for c in pwd)):
            return pwd

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    length = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    print("Darkest World Password Generator")
    for i in range(n):
        print(f"{i+1}. {generate(length)}")
