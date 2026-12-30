#!/usr/bin/env python3
"""🌑 Darkest World Toolkit — multi-tool CLI by VIP MAMUN.

Runs anywhere Python 3.8+ runs, including Termux on Android.
Standard library only — nothing to pip install.

Usage:
    python3 dw.py                 interactive menu
    python3 dw.py password 5 16   5 passwords, 16 chars each
    python3 dw.py qr "hello"      QR code in the terminal
    python3 dw.py hash sha256 "text"
    python3 dw.py calc "sqrt(144) + 2**10"
    python3 dw.py convert 10 km mi
    python3 dw.py todo list
    python3 dw.py --help          all commands
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dwtools import __version__, calculator, converter, hashing, nettools
from dwtools import organizer, passwords, qr, storage, sysinfo, texttools

BANNER = r"""
╔══════════════════════════════════════════╗
║   🌑  DARKEST WORLD TOOLKIT  v{version}      ║
║   Where Code Becomes Creation            ║
║   by VIP MAMUN                           ║
╚══════════════════════════════════════════╝
""".format(version=__version__)


# ------------------------------------------------------------------ commands
def cmd_password(args):
    count = int(args[0]) if len(args) > 0 else 5
    length = int(args[1]) if len(args) > 1 else 16
    for i, pwd in enumerate(passwords.generate_many(count, length), 1):
        info = passwords.strength(pwd)
        print(f"{i}. {pwd}   [{info['label']}, {info['entropy_bits']} bits]")


def cmd_qr(args):
    if not args:
        raise SystemExit('usage: dw.py qr "text or url" [--svg file.svg] [--pbm file.pbm]')
    text = args[0]
    matrix = qr.encode(text)
    print(qr.to_terminal(matrix))
    print(f"QR for: {text}  ({len(matrix)}x{len(matrix)} modules)")
    if "--svg" in args:
        path = args[args.index("--svg") + 1]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(qr.to_svg(matrix))
        print(f"Saved SVG -> {path}")
    if "--pbm" in args:
        path = args[args.index("--pbm") + 1]
        qr.save_pbm(matrix, path)
        print(f"Saved PBM -> {path}")


def cmd_hash(args):
    if len(args) >= 2 and args[0] == "file":
        path = args[1]
        algo = args[2] if len(args) > 2 else "sha256"
        print(f"{algo}  {hashing.hash_file(path, algo)}  {path} ({hashing.file_size_human(path)})")
    elif len(args) >= 2:
        print(hashing.hash_text(" ".join(args[1:]), args[0]))
    elif len(args) == 1:
        for algo, digest in hashing.hash_all(args[0]).items():
            print(f"{algo:<8} {digest}")
    else:
        raise SystemExit('usage: dw.py hash sha256 "text"  |  dw.py hash file <path> [algo]')


def cmd_text(args):
    if len(args) < 2:
        raise SystemExit("usage: dw.py text count|upper|lower|title|camel|snake|kebab|reverse|freq \"text\"")
    mode, text = args[0], " ".join(args[1:])
    if mode == "count":
        for key, value in texttools.count(text).items():
            print(f"{key:<24} {value}")
    elif mode == "reverse":
        print(texttools.reverse(text))
    elif mode == "freq":
        for word, n in texttools.word_frequency(text):
            print(f"{word:<20} {n}")
    else:
        print(texttools.convert_case(text, mode))


def cmd_calc(args):
    if not args:
        raise SystemExit('usage: dw.py calc "2 + 3 * 4"')
    expr = " ".join(args)
    print(f"{expr} = {calculator.calculate(expr)}")


def cmd_convert(args):
    if len(args) != 3:
        raise SystemExit("usage: dw.py convert <value> <from> <to>   e.g. convert 10 km mi")
    value, src, dst = float(args[0]), args[1], args[2]
    print(f"{value} {src} = {converter.convert(value, src, dst):.6g} {dst}")


def cmd_lookup(args):
    if not args:
        print(f"Local IP: {nettools.local_ip()}")
        return
    host = args[0]
    info = nettools.lookup(host)
    print(f"Host     : {info['host']}")
    print(f"Hostname : {info['hostname'] or '(none)'}")
    for ip in info["ips"]:
        print(f"IP       : {ip}")
    if len(args) > 1:  # optional port check
        port = int(args[1])
        print(f"Port {port}: {'open' if nettools.check_port(host, port) else 'closed/filtered'}")


def cmd_sysinfo(_args):
    print(sysinfo.format_info())


def cmd_organize(args):
    if not args:
        raise SystemExit("usage: dw.py organize <folder> [--apply]   (dry-run by default)")
    folder = args[0]
    apply = "--apply" in args
    moves = organizer.organize(folder, apply=apply)
    total = sum(len(v) for v in moves.values())
    for category, names in sorted(moves.items()):
        print(f"{category}/  ({len(names)} files)")
        for name in names:
            print(f"    {name}")
    print(f"\n{total} files {'moved' if apply else 'would be moved (add --apply to do it)'}.")


def cmd_todo(args):
    action = args[0] if args else "list"
    if action == "add":
        item = storage.todo_add(" ".join(args[1:]))
        print(f"Added #{item['id']}: {item['text']}")
    elif action == "list":
        items = storage.todo_list()
        if not items:
            print("No todos yet. Add one: dw.py todo add \"learn Python\"")
        for item in items:
            mark = "x" if item["done"] else " "
            print(f"[{mark}] #{item['id']} {item['text']}  ({item['created']})")
    elif action == "done":
        print("Done!" if storage.todo_done(int(args[1])) else "No such todo id.")
    elif action == "remove":
        print("Removed." if storage.todo_remove(int(args[1])) else "No such todo id.")
    elif action == "clear":
        print(f"Cleared {storage.todo_clear_done()} finished todos.")
    else:
        raise SystemExit("usage: dw.py todo add|list|done|remove|clear ...")


def cmd_note(args):
    action = args[0] if args else "list"
    if action == "add":
        if len(args) < 2:
            raise SystemExit('usage: dw.py note add "Title" "body text"')
        item = storage.note_add(args[1], " ".join(args[2:]))
        print(f"Saved note #{item['id']}: {item['title']}")
    elif action == "list":
        items = storage.note_list()
        if not items:
            print("No notes yet. Add one: dw.py note add \"Title\" \"body\"")
        for item in items:
            print(f"#{item['id']} {item['title']}  ({item['created']})")
    elif action == "show":
        item = storage.note_get(int(args[1]))
        if item:
            print(f"#{item['id']} {item['title']}\n{item['body']}")
        else:
            print("No such note id.")
    elif action == "search":
        for item in storage.note_search(" ".join(args[1:])):
            print(f"#{item['id']} {item['title']}")
    elif action == "remove":
        print("Removed." if storage.note_remove(int(args[1])) else "No such note id.")
    else:
        raise SystemExit("usage: dw.py note add|list|show|search|remove ...")


COMMANDS = {
    "password": (cmd_password, "password [count] [length]   strong passwords"),
    "qr": (cmd_qr, 'qr "text" [--svg f] [--pbm f]  QR code generator'),
    "hash": (cmd_hash, 'hash <algo> "text" | hash file <path>'),
    "text": (cmd_text, 'text count|upper|camel|... "text"'),
    "calc": (cmd_calc, 'calc "expression"           safe calculator'),
    "convert": (cmd_convert, "convert <value> <from> <to> unit converter"),
    "lookup": (cmd_lookup, "lookup <domain|ip> [port]   IP/domain lookup"),
    "sysinfo": (cmd_sysinfo, "sysinfo                     system information"),
    "organize": (cmd_organize, "organize <folder> [--apply] file organizer"),
    "todo": (cmd_todo, "todo add|list|done|remove   todo list (JSON)"),
    "note": (cmd_note, "note add|list|show|search   notes (JSON)"),
}


def print_help():
    print(BANNER)
    print("Commands:")
    for name, (_fn, desc) in COMMANDS.items():
        print(f"  {desc}")
    print("\nRun with no arguments for the interactive menu.")


# ------------------------------------------------------------------ menu
def _ask(prompt):
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise SystemExit(0)


def menu():
    print(BANNER)
    options = list(COMMANDS.items())
    while True:
        for i, (name, (_fn, desc)) in enumerate(options, 1):
            print(f"  {i:>2}. {name:<10} {desc.split('  ', 1)[-1].strip()}")
        print("   0. exit")
        choice = _ask("\nChoose a tool: ")
        if choice in ("0", "exit", "quit", "q"):
            print("🌑 Darkest World — Code → Creation. Bye!")
            return
        if not choice.isdigit() or not (1 <= int(choice) <= len(options)):
            print("Invalid choice, try again.\n")
            continue
        name, (fn, _desc) = options[int(choice) - 1]
        try:
            if name == "password":
                cmd_password([_ask("How many? [5] ") or "5", _ask("Length? [16] ") or "16"])
            elif name == "qr":
                cmd_qr([_ask("Text or URL: ")])
            elif name == "hash":
                cmd_hash([_ask("Algorithm [sha256]: ") or "sha256", _ask("Text: ")])
            elif name == "text":
                cmd_text([_ask("Mode (count/upper/lower/title/camel/snake/kebab/reverse/freq): "),
                          _ask("Text: ")])
            elif name == "calc":
                cmd_calc([_ask("Expression: ")])
            elif name == "convert":
                cmd_convert([_ask("Value: "), _ask("From unit: "), _ask("To unit: ")])
            elif name == "lookup":
                cmd_lookup([_ask("Domain or IP: ")])
            elif name == "organize":
                folder = _ask("Folder path: ")
                cmd_organize([folder])
                if _ask("Apply these moves? [y/N] ").lower() == "y":
                    cmd_organize([folder, "--apply"])
            elif name == "todo":
                cmd_todo(["list"])
                action = _ask("add <text> / done <id> / remove <id> / Enter to go back: ")
                if action:
                    parts = action.split(maxsplit=1)
                    cmd_todo([parts[0], parts[1] if len(parts) > 1 else ""])
            elif name == "note":
                cmd_note(["list"])
                action = _ask("add / show <id> / search <word> / Enter to go back: ")
                if action == "add":
                    cmd_note(["add", _ask("Title: "), _ask("Body: ")])
                elif action:
                    parts = action.split(maxsplit=1)
                    cmd_note([parts[0], parts[1] if len(parts) > 1 else ""])
            else:
                fn([])
        except (ValueError, OSError) as exc:
            print(f"Error: {exc}")
        print()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        menu()
        return 0
    if argv[0] in ("-h", "--help", "help"):
        print_help()
        return 0
    if argv[0] in ("-v", "--version", "version"):
        print(f"Darkest World Toolkit v{__version__} by VIP MAMUN")
        return 0
    entry = COMMANDS.get(argv[0])
    if entry is None:
        print(f"Unknown command: {argv[0]}\n")
        print_help()
        return 1
    try:
        entry[0](argv[1:])
    except (ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
