import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECKER = Path(__file__).resolve().parents[1] / "skills/stream-deck-plugin-development/scripts/bundle_self_containment.py"


class InspectorResourceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "manifest.json").write_text('{"PropertyInspectorPath":"inspector.html"}', encoding="utf-8")

    def test_duplicate_attributes_use_the_first_value_like_the_browser(self):
        (self.root / "ok.js").write_text("void 0;", encoding="utf-8")
        self.check('<script src="missing.js" SRC="ok.js"></script>', 1)
        self.check('<script src="ok.js" SRC="missing.js"></script>', 0)

    def check(self, html, expected_exit):
        (self.root / "inspector.html").write_text(html, encoding="utf-8")
        result = subprocess.run([sys.executable, str(CHECKER), str(self.root)], capture_output=True, text=True)
        self.assertEqual(result.returncode, expected_exit, result.stderr or result.stdout)
        return json.loads(result.stdout)

    def test_preloaded_module_still_checks_its_imports(self):
        (self.root / "view.js").write_text('import "./format.js";', encoding="utf-8")
        script = '<script type="module" src="view.js"></script>'
        for preload in ('rel="modulepreload"', 'rel="preload" as="script"'):
            with self.subTest(preload=preload):
                result = self.check(f'<link {preload} href="view.js">{script}', 1)
                self.assertEqual([(f["code"], f["reference"]) for f in result["findings"]],
                                 [("MISSING_RESOURCE", "./format.js")])
        (self.root / "format.js").write_text("export {};", encoding="utf-8")
        result = self.check(f'<link rel="modulepreload" href="view.js">{script}', 0)
        self.assertIn("format.js", result["inspected_resources"])

    def test_icon_and_help_links_are_not_stylesheets(self):
        (self.root / "icon.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        html = '<link rel="icon" href="icon.png"><link rel="help" href="https://example.org/help">'
        result = self.check(html, 0)
        self.assertIn("icon.png", result["inspected_resources"])
        (self.root / "icon.png").unlink()
        result = self.check(html, 1)
        self.assertEqual([f["code"] for f in result["findings"]], ["MISSING_RESOURCE"])

    def test_prefetch_of_extensionless_file_does_not_mask_later_script(self):
        (self.root / "view").write_text('import "./format.js";', encoding="utf-8")
        result = self.check('<link rel="prefetch" href="view"><script type="module" src="view"></script>', 1)
        self.assertEqual([f["reference"] for f in result["findings"]], ["./format.js"])

    def test_preload_responsive_images_and_stylesheet_dependencies(self):
        (self.root / "low.png").write_bytes(b"image")
        (self.root / "theme.css").write_text('body { background: url("paper.png") }', encoding="utf-8")
        result = self.check(
            '<link rel="preload" as="image" imagesrcset="low.png 1x, high.png 2x">'
            '<link rel="alternate stylesheet" title="paper" href="theme.css">', 1,
        )
        self.assertEqual({f["reference"] for f in result["findings"]}, {"high.png", "paper.png"})

    def test_stylesheet_image_set_quoted_candidates(self):
        stylesheet = """
        .modern {
          --label: custom-image-set("display label");
          background-image: image-set(
            linear-gradient(90deg, rgba(0, 0, 0, 0), #000) 1x,
            /* high density */ "modern.png" 2x type('image/png'),
            url("large.png") 3x
          );
        }
        .legacy {
          background-image: -webkit-image-set(
            'legacy.png' 1x,
            linear-gradient(45deg, #000, #fff) 2x
          );
        }
        """
        (self.root / "theme.css").write_text(stylesheet, encoding="utf-8")
        html = '<link rel="stylesheet" href="theme.css">'

        result = self.check(html, 1)
        self.assertEqual(
            {(finding["code"], finding["reference"]) for finding in result["findings"]},
            {("MISSING_RESOURCE", name) for name in ("modern.png", "legacy.png", "large.png")},
        )

        for name in ("modern.png", "legacy.png", "large.png"):
            (self.root / name).write_bytes(b"image")
        result = self.check(html, 0)
        self.assertTrue({"modern.png", "legacy.png"}.issubset(result["inspected_resources"]))

    def test_responsive_candidate_after_inline_default(self):
        srcset = "data:image/png;base64,AA==, meter.png 2x"
        for element in (f'<img srcset="{srcset}">', f'<source srcset="{srcset}">',
                        f'<link rel="preload" as="image" imagesrcset="{srcset}">'):
            with self.subTest(element=element):
                result = self.check(element, 1)
                self.assertEqual([(f["code"], f["reference"]) for f in result["findings"]],
                                 [("MISSING_RESOURCE", "meter.png")])

    def test_supports_probe_does_not_load_an_image(self):
        html = '''<style>@supports (background-image: image-set("probe{.png" 1x))
            and (display: grid) /* { */ {
                .meter { background-image: image-set("actual.png" 1x) }
            }</style>'''
        report = self.check(html, 1)
        self.assertEqual([f["reference"] for f in report["findings"]], ["actual.png"])
        (self.root / "actual.png").write_bytes(b"image")
        self.check(html, 0)

    def test_quoted_image_set_uses_css_filename_escapes(self):
        (self.root / "preview.png").write_bytes(b"image")
        report = self.check(r'<style>.meter { background: image-set("p\72 eview.png" 1x) }</style>', 0)
        self.assertIn("preview.png", report["inspected_resources"])

    def test_responsive_filename_with_a_comma(self):
        srcset = "meter,blue.png 2x"
        (self.root / "meter,blue.png").write_bytes(b"image")
        self.assertIn("meter,blue.png", self.check(f'<img srcset="{srcset}">', 0)["inspected_resources"])

    def test_ambiguous_asset_directories(self):
        for name, alias in (("Icons", "icons"), ("caf\u00e9", "cafe\u0301")):
            with self.subTest(name=name):
                folder = self.root / name
                folder.mkdir()
                (folder / "meter.png").write_bytes(b"image")
                html = f'<img src="{name}/meter.png">'
                self.check(html, 0)
                if (self.root / alias).exists():
                    # This filesystem aliases the two spellings. Require the stored spelling.
                    self.check(f'<img src="{alias}/meter.png">', 1)
                    continue
                (self.root / alias).mkdir()
                (self.root / alias / "meter.png").write_bytes(b"other image")
                report = self.check(html, 1)
                self.assertEqual([f["code"] for f in report["findings"]], ["AMBIGUOUS_RESOURCE"])

    def test_nonbreaking_space_is_part_of_the_image_filename(self):
        (self.root / "meter.png").write_bytes(b"image")
        html = ('<img srcset="meter.png 1x, &nbsp;meter.png 2x">'
                '<div style="background-image:url(&nbsp;meter.png)"></div>')
        report = self.check(html, 1)
        self.assertEqual([f["reference"] for f in report["findings"]], ["\u00a0meter.png"] * 2)
        (self.root / "\u00a0meter.png").write_bytes(b"image")
        self.check(html, 0)

    def test_unquoted_css_import_escapes_and_nested_dependency(self):
        themes = self.root / "themes"
        themes.mkdir()
        (themes / "paper).css").write_text('@import "accent.css";', encoding="utf-8")
        html = r'<style>@import url(themes/p\61 per\).css);</style>'
        result = self.check(html, 1)
        self.assertEqual([(f["code"], f["source"], f["reference"]) for f in result["findings"]],
                         [("MISSING_RESOURCE", "themes/paper).css", "accent.css")])
        (themes / "accent.css").write_text("body { color: red }", encoding="utf-8")
        self.assertIn("themes/accent.css", self.check(html, 0)["inspected_resources"])

    def test_dot_prefixed_module_requires_relative_prefix(self):
        (self.root / ".view.js").write_text("export {};", encoding="utf-8")
        for specifier in (".view.js", "."):
            with self.subTest(specifier=specifier):
                result = self.check(f'<script type="module">import "{specifier}"</script>', 1)
                self.assertEqual([f["code"] for f in result["findings"]], ["BARE_MODULE_SPECIFIER"])
        self.check('<script type="module">import "./.view.js"</script>', 0)
