# 🌑 Darkest World Tools

**Where Code Becomes Creation** — a big multi-tool CLI toolkit by **VIP MAMUN**.

Pure Python 3 standard library. **Nothing to pip install.** Runs on
Termux (Android), Linux, macOS and Windows.

- 🌐 Darkest World: https://darkestworldlabsvipmamundev.lovable.app/
- 🛠️ VIP MAMUN WP TOOLS: https://vipmamunwptools.lovable.app

## Quick start

```bash
git clone https://github.com/vipmamun/darkest-world-tools.git
cd darkest-world-tools
python3 dw.py            # interactive menu
python3 dw.py --help     # all commands
```

In Termux: `pkg install python git` first, then the same commands.

## Tools

| Command | What it does |
|---|---|
| `password [count] [length]` | Strong password generator + strength rating |
| `qr "text" [--svg f] [--pbm f]` | QR code generator (from-scratch encoder, no deps) |
| `hash <algo> "text"` / `hash file <path>` | MD5 / SHA1 / SHA256 / SHA512 for text & files |
| `text count\|upper\|camel\|snake\|kebab\|reverse\|freq "text"` | Word counter & case converter |
| `calc "expression"` | Safe calculator (`sqrt`, `sin`, `log`, `pi`, `2**10`…) |
| `convert <value> <from> <to>` | Length, mass, temperature, data, time, speed |
| `lookup <domain\|ip> [port]` | IP/domain lookup + port check |
| `sysinfo` | OS, CPU, RAM, disk, Python, Termux detection |
| `organize <folder> [--apply]` | Sort files into Images/Videos/Audio/Code/… folders |
| `todo add\|list\|done\|remove\|clear` | Todo list saved to JSON |
| `note add\|list\|show\|search\|remove` | Notes saved to JSON |

## Examples

```bash
python3 dw.py password 5 16
python3 dw.py qr "https://darkestworldlabsvipmamundev.lovable.app/" --svg site.svg
python3 dw.py hash sha256 "Darkest World"
python3 dw.py hash file photo.jpg
python3 dw.py text count "Code becomes creation"
python3 dw.py text camel "darkest world tools"
python3 dw.py calc "sqrt(144) + 2**10"
python3 dw.py convert 10 km mi
python3 dw.py convert 100 c f
python3 dw.py lookup example.com 443
python3 dw.py organize ~/Downloads            # dry-run preview
python3 dw.py organize ~/Downloads --apply    # actually move files
python3 dw.py todo add "Learn Python basics"
python3 dw.py todo list
python3 dw.py note add "Idea" "Build a Termux bot"
python3 dw.py sysinfo
```

Todos and notes are stored in `~/.darkest_world/` as JSON
(override with the `DW_DATA_DIR` environment variable).

## Project structure

```
darkest-world-tools/
├── dw.py                  # main CLI + interactive menu
├── password_generator.py  # standalone password generator
├── dwtools/
│   ├── passwords.py       # password generation + strength
│   ├── qr.py              # QR encoder from scratch (byte mode, EC-M, v1–10)
│   ├── organizer.py       # file organizer
│   ├── texttools.py       # counting, case conversion, slugify
│   ├── hashing.py         # md5/sha1/sha256/sha512
│   ├── nettools.py        # IP/domain lookup, port check
│   ├── sysinfo.py         # system information
│   ├── calculator.py      # safe AST calculator (no eval)
│   ├── converter.py       # unit converter
│   └── storage.py         # todo + notes JSON storage
└── tests/
    └── test_tools.py      # 20 unit tests
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — free to use, learn from, and build on.

> Code → Creation 🌑
