"""Run with python -m unittest -v. Only the model tests need the pinned MiniLM weights."""
from io import BytesIO
import unittest
from urllib.parse import parse_qs, urlparse

from docx import Document
from pypdf import PdfWriter

from examples import NO, OTHER, ROLE, YES
from forge import MAX_BYTES, MAX_CHARS, band, compare, encoder, extract, search_link


class InputTests(unittest.TestCase):
    def test_text(self):
        self.assertEqual(extract("Example.TXT", b"\xef\xbb\xbfHello"), "Hello")

    def test_docx(self):
        stream = BytesIO()
        doc = Document()
        doc.add_paragraph("Product")
        doc.add_paragraph("Analyst")
        doc.save(stream)
        self.assertEqual(extract("sample.docx", stream.getvalue()), "Product Analyst")

    def test_no_text_in_pdf(self):
        stream = BytesIO()
        pdf = PdfWriter()
        pdf.add_blank_page(300, 300)
        pdf.write(stream)
        with self.assertRaises(ValueError):
            extract("scan.pdf", stream.getvalue())

    def test_bad_or_oversized_inputs(self):
        for name, content in [("x.txt", b" "), ("x.csv", b"foo"), ("x.txt", b"\xff"),
                              ("x.txt", b"a" * (MAX_CHARS+1)), ("x.txt", b"a" * (MAX_BYTES+1))]:
            with self.subTest(name=name, size=len(content)), self.assertRaises(ValueError):
                extract(name, content)

    def test_validate_before_encoding(self):
        for role, docs in [(" ", [("x", YES)]), (ROLE, []), (ROLE, [("x", " ")]),
                           (ROLE, [("x", YES)] * 21)]:
            with self.assertRaises(ValueError):
                compare(None, role, docs)

    def test_no_boundary_hole(self):
        values = [-0.2, 0.1999, 0.20, 0.3399, 0.34, 0.3499, 0.35, 1.0]
        self.assertEqual(list(map(band, values)), ["Lower"]*2 + ["Middle"]*4 + ["Higher"]*2)

    def test_search_only_includes_first_line_and_location(self):
        q = parse_qs(urlparse(search_link("R&D Python + SQL\nprivate detail")).query)
        self.assertEqual(q, {"keywords": ["R&D Python + SQL"], "location": ["India"]})


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = encoder()

    def test_guided_example(self):
        docs = [("claim", YES), ("denial", NO), ("alternative", OTHER)]
        rows = {r.name: r for r in compare(self.model, ROLE, docs)}
        for name, expected in [("claim", 0.7892), ("denial", 0.7261), ("alternative", 0.3555)]:
            self.assertAlmostEqual(rows[name].mean, expected, delta=0.001)
        self.assertGreater(rows["denial"].mean, rows["alternative"].mean)

    def test_passage_and_mean_are_different_signals(self):
        first = "Catalogued books at a community library. " * 13
        r = compare(self.model, ROLE, [("x", first[:500]+YES)])[0]
        self.assertEqual(len(r.scores), 2)
        self.assertEqual((r.passage, r.position), (YES, 2))
        self.assertAlmostEqual(r.mean, sum(r.scores)/2, places=6)
        self.assertGreater(r.scores[1], r.mean)

    def test_twenty_and_stable_order(self):
        docs = [(str(i), NO if i % 2 == 0 else YES) for i in range(20)]
        self.assertEqual([r.name for r in compare(self.model, ROLE, docs)], [n for n, _ in docs])

    def test_long_role(self):
        with self.assertRaises(ValueError):
            compare(self.model, "analyst " * 300, [("x", YES)])

    def test_truncation_flag(self):
        r = compare(self.model, ROLE, [("x", "!" * 320)])[0]
        self.assertTrue(r.truncated)


if __name__ == "__main__":
    unittest.main()
