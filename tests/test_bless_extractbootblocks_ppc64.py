"""Source-only guard for bless-71.3 extractBootBlocks PPC64 restoration."""

import difflib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = Path("bless-71.3/bless.xcodeproj/project.pbxproj")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
SOURCE = ROOT / "src/powerpc/bless-71.3/extractBootBlocks.c"
PATCH = ROOT / "patches/bless-71.3-extractBootBlocks-ppc64.patch"
MANIFEST = ROOT / "patches/bless-71.3-extractBootBlocks-ppc64.json"

CONFIGS = (
    "BA4E13EC0C19B1D60049A1EA",
    "BA7EB3E5086BD01A000A41C1",
    "BA7EB489086BDDED000A41C1",
)
ARCHS = """\t\t\t\tARCHS = (
\t\t\t\t\tppc,
\t\t\t\t\tppc64,
\t\t\t\t\ti386,
\t\t\t\t);
"""


def config_block(text, config_id):
    marker = "\t\t" + config_id + " "
    start = text.find(marker)
    if start < 0:
        raise AssertionError("missing configuration " + config_id)
    end = text.find("\n\t\t};", start)
    if end < 0:
        raise AssertionError("missing configuration end " + config_id)
    return text[start:end + len("\n\t\t};")]


class BlessExtractBootBlocksPPC64Tests(unittest.TestCase):
    def test_exact_pristine_delta_and_patch(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()
        expected = pristine

        for config_id in CONFIGS:
            block = config_block(expected, config_id)
            self.assertIn("PRODUCT_NAME = extractBootBlocks;", block)
            self.assertIn('VALID_ARCHS = "ppc ppc64 i386";', block)
            self.assertNotIn("\t\t\t\tARCHS = (", block)
            next_block = block.replace(
                "\t\t\tbuildSettings = {\n",
                "\t\t\tbuildSettings = {\n" + ARCHS,
                1,
            )
            start = expected.find("\t\t" + config_id + " ")
            end = expected.find("\n\t\t};", start) + len("\n\t\t};")
            expected = expected[:start] + next_block + expected[end:]

        self.assertEqual(working, expected)

        generated = "".join(difflib.unified_diff(
            pristine.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), generated)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["source_tree_sha"],
            "f0a0645258d6aeda53d1ac976810646ea47b5d4b",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "c0bab34069d4e230651eaaaa8b6a08a598edcdd5",
        )
        self.assertEqual(
            manifest["predecessor_commit"],
            "58b8f5a42b1c27ac0133a4a0e7f14e4f4d39c1a5",
        )

    def test_target_scope_and_source_width(self):
        working = WORKING.read_text()
        source = SOURCE.read_text()

        for config_id in CONFIGS:
            block = config_block(working, config_id)
            self.assertIn(ARCHS.strip(), block)
            self.assertIn('VALID_ARCHS = "ppc ppc64 i386";', block)

        self.assertIn("Size size;", source)
        self.assertIn("size_t outputsize;", source)
        for token in ("__ppc__", "__ppc64__", "__i386__", "__x86_64__"):
            self.assertNotIn(token, source)

        # The project-wide Snow Leopard list remains intentionally unchanged.
        self.assertIn(
            "\t\t\t\tARCHS = (\n"
            "\t\t\t\t\ti386,\n"
            "\t\t\t\t\tx86_64,\n"
            "\t\t\t\t\tppc,\n"
            "\t\t\t\t);",
            working,
        )


if __name__ == "__main__":
    unittest.main()
