import tempfile
import unittest
from pathlib import Path
import dafeiyu_drawing as mod


class DrawingTest(unittest.TestCase):
    def test_svg_is_deterministic_and_escaped(self):
        a = mod.render_svg("鲸鱼 <script>")
        b = mod.render_svg("鲸鱼 <script>")
        self.assertEqual(a, b)
        self.assertIn("<svg", a)
        self.assertNotIn("<script>", a)
        self.assertIn("&lt;script&gt;", a)

    def test_save_svg(self):
        with tempfile.TemporaryDirectory() as td:
            p = mod.save_svg("大肥鱼", Path(td) / "a.svg")
            self.assertTrue(p.exists())
            self.assertIn("大肥鱼", p.read_text(encoding="utf-8"))

    def test_prompt_template(self):
        s = mod.image_prompt_template("一只鲸鱼娘")
        self.assertIn("一只鲸鱼娘", s)
        self.assertIn("9:16", s)


if __name__ == "__main__":
    unittest.main()
