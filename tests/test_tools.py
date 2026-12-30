"""Non-interactive tests for every Darkest World Toolkit module.

Run:  python3 -m unittest discover -s tests -v
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["DW_DATA_DIR"] = tempfile.mkdtemp(prefix="dw-test-")

from dwtools import (calculator, converter, hashing, nettools, organizer,
                     passwords, qr, storage, sysinfo, texttools)


class TestPasswords(unittest.TestCase):
    def test_length_and_classes(self):
        for pwd in passwords.generate_many(20, 16):
            self.assertEqual(len(pwd), 16)
            self.assertTrue(any(c.islower() for c in pwd))
            self.assertTrue(any(c.isupper() for c in pwd))
            self.assertTrue(any(c.isdigit() for c in pwd))

    def test_strength(self):
        self.assertEqual(passwords.strength("abc")["label"], "Weak")
        self.assertIn(passwords.strength("Xk9#mQ2$vL8pZw4!")["label"],
                      ("Strong", "Excellent"))


class TestHashing(unittest.TestCase):
    def test_known_vectors(self):
        self.assertEqual(hashing.hash_text("hello", "md5"),
                         "5d41402abc4b2a76b9719d911017c592")
        self.assertEqual(hashing.hash_text("hello", "sha256"),
                         "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824")

    def test_file(self):
        with tempfile.NamedTemporaryFile("w", delete=False) as fh:
            fh.write("hello")
            path = fh.name
        try:
            self.assertEqual(hashing.hash_file(path, "md5"),
                             hashing.hash_text("hello", "md5"))
        finally:
            os.unlink(path)


class TestTextTools(unittest.TestCase):
    def test_count(self):
        stats = texttools.count("Hello world. Darkest World rocks!")
        self.assertEqual(stats["words"], 5)
        self.assertEqual(stats["sentences"], 2)

    def test_cases(self):
        self.assertEqual(texttools.convert_case("darkest world tools", "camel"),
                         "darkestWorldTools")
        self.assertEqual(texttools.convert_case("Darkest World", "snake"), "darkest_world")
        self.assertEqual(texttools.slugify("VIP MAMUN WP TOOLS!"), "vip-mamun-wp-tools")
        self.assertEqual(texttools.reverse("abc"), "cba")


class TestCalculator(unittest.TestCase):
    def test_expressions(self):
        self.assertEqual(calculator.calculate("2 + 3 * 4"), 14)
        self.assertEqual(calculator.calculate("sqrt(144) + 2**10"), 1036)
        self.assertAlmostEqual(calculator.calculate("pi * 2"), 6.283185307, places=6)

    def test_rejects_code(self):
        with self.assertRaises(Exception):
            calculator.calculate("__import__('os').system('echo hi')")


class TestConverter(unittest.TestCase):
    def test_conversions(self):
        self.assertAlmostEqual(converter.convert(10, "km", "mi"), 6.2137, places=3)
        self.assertEqual(converter.convert(100, "c", "f"), 212)
        self.assertEqual(converter.convert(1, "gb", "mb"), 1024)
        self.assertEqual(converter.convert(2, "h", "min"), 120)
        with self.assertRaises(ValueError):
            converter.convert(1, "km", "kg")


class TestOrganizer(unittest.TestCase):
    def test_plan_and_apply(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("photo.jpg", "song.mp3", "doc.pdf", "code.py", "mystery.xyz"):
                open(os.path.join(folder, name), "w").close()
            plan = organizer.plan(folder)
            self.assertEqual(plan["Images"], ["photo.jpg"])
            self.assertEqual(plan["Others"], ["mystery.xyz"])
            organizer.organize(folder, apply=True)
            self.assertTrue(os.path.isfile(os.path.join(folder, "Images", "photo.jpg")))
            self.assertTrue(os.path.isfile(os.path.join(folder, "Code", "code.py")))


class TestNetTools(unittest.TestCase):
    def test_localhost_lookup(self):
        info = nettools.lookup("localhost")
        self.assertTrue(any(ip.startswith("127.") for ip in info["ips"]))

    def test_ip_input(self):
        info = nettools.lookup("127.0.0.1")
        self.assertEqual(info["ips"], ["127.0.0.1"])


class TestSysInfo(unittest.TestCase):
    def test_collect(self):
        info = sysinfo.collect()
        self.assertTrue(info["python"])
        self.assertIn("Hostname", sysinfo.format_info(info))


class TestStorage(unittest.TestCase):
    def test_todo_lifecycle(self):
        item = storage.todo_add("learn Python")
        self.assertTrue(any(t["id"] == item["id"] for t in storage.todo_list()))
        self.assertTrue(storage.todo_done(item["id"]))
        self.assertTrue(storage.todo_remove(item["id"]))
        self.assertFalse(storage.todo_remove(999999))

    def test_notes(self):
        note = storage.note_add("Darkest World", "where code becomes creation")
        self.assertEqual(storage.note_get(note["id"])["title"], "Darkest World")
        self.assertTrue(storage.note_search("creation"))
        self.assertTrue(storage.note_remove(note["id"]))


class TestQR(unittest.TestCase):
    def test_matrix_structure(self):
        matrix = qr.encode("https://darkestworldlabsvipmamundev.lovable.app/")
        size = len(matrix)
        self.assertEqual((size - 17) % 4, 0)          # valid QR size
        self.assertTrue(all(len(row) == size for row in matrix))
        # finder pattern corners are dark, separators light
        self.assertTrue(matrix[0][0] and matrix[0][6] and matrix[6][0])
        self.assertFalse(matrix[0][7])
        self.assertTrue(matrix[size - 8][8])           # dark module

    def test_format_bits(self):
        # EC level M + mask 0 format information is a known constant
        self.assertEqual(qr._format_bits(), 0x5412)

    def test_reed_solomon(self):
        # data + ec codewords must have zero RS remainder (valid codeword)
        data = list(range(1, 20))
        ec = qr._rs_remainder(data, 10)
        self.assertEqual(qr._rs_remainder(data + ec, 10), [0] * 10)

    def test_versions_grow(self):
        small = len(qr.encode("hi"))
        big = len(qr.encode("x" * 200))
        self.assertLess(small, big)
        with self.assertRaises(ValueError):
            qr.encode("x" * 300)

    def test_renderers(self):
        matrix = qr.encode("VIP MAMUN")
        self.assertIn("█", qr.to_terminal(matrix))
        self.assertTrue(qr.to_svg(matrix).startswith("<svg"))
        with tempfile.TemporaryDirectory() as folder:
            path = qr.save_pbm(matrix, os.path.join(folder, "qr.pbm"))
            with open(path, "rb") as fh:
                self.assertTrue(fh.read().startswith(b"P4\n"))


if __name__ == "__main__":
    unittest.main()
