"""Source-only regression guard for configd desktop PowerPC target policy."""

import difflib
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
SOURCE = "src/releases/10.6.8/configd-293.8"
ACTIVE = "src/powerpc/configd-293.8"
PROJECT = "configd.xcodeproj/project.pbxproj"
PATCH = ROOT / "patches/configd-293.8-ppc32-desktop-targets.patch"


def files_under(path):
    return {p.relative_to(path): p.read_bytes() for p in path.rglob("*") if p.is_file()}


def native_configurations(project):
    pattern = re.compile(
        r'^\s*[A-F0-9]{24} /\* Build configuration list for PBXNativeTarget "([^"]+)" \*/ = \{(.*?)^\s*\};',
        re.S | re.M,
    )
    result = {}
    for match in pattern.finditer(project):
        pairs = re.findall(r'([A-F0-9]{24}) /\* (Debug|Release) \*/', match.group(2))
        result[match.group(1)] = dict((name, identifier) for identifier, name in pairs)
    return result


def config_settings(project, identifier):
    match = re.search(
        r'^\s*' + identifier + r' /\* (?:Debug|Release) \*/ = \{\n'
        r'\s*isa = XCBuildConfiguration;\n'
        r'(?:\s*baseConfigurationReference = [^\n]+\n)?'
        r'\s*buildSettings = \{\n(.*?)^\s*\};',
        project,
        re.S | re.M,
    )
    if match is None:
        raise AssertionError("missing build configuration " + identifier)
    return match.group(1)


class ConfigdPPC32DesktopTargets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = (ROOT / SOURCE / PROJECT).read_text(encoding="latin-1")
        cls.active = (ROOT / ACTIVE / PROJECT).read_text(encoding="latin-1")

    def test_only_project_metadata_changes(self):
        original = files_under(ROOT / SOURCE)
        active = files_under(ROOT / ACTIVE)
        self.assertEqual(len(original), 245)
        self.assertEqual(set(original), set(active))
        self.assertEqual(
            {p for p in original if original[p] != active[p]},
            {Path(PROJECT)},
        )

    def test_every_desktop_native_target_selects_ppc32(self):
        original = native_configurations(self.original)
        active = native_configurations(self.active)
        self.assertEqual(original, active)
        desktop = {name: pairs for name, pairs in active.items() if "-Embedded" not in name}
        self.assertEqual(len(desktop), 23)
        for name, pairs in desktop.items():
            self.assertEqual(set(pairs), {"Debug", "Release"}, name)
            for identifier in pairs.values():
                settings = config_settings(self.active, identifier)
                self.assertEqual(settings.count("ARCHS = ppc;"), 2, name)
                self.assertIn("\n\t\t\t\tARCHS = ppc;\n", "\n" + settings, name)
                self.assertIn("\n\t\t\t\tVALID_ARCHS = ppc;\n", "\n" + settings, name)

    def test_exact_delta_and_embedded_configs_preserved(self):
        removed = re.sub(r'^\t{4}(?:ARCHS|VALID_ARCHS) = ppc;\n', "", self.active, flags=re.M)
        self.assertEqual(removed, self.original)
        patch = "".join(difflib.unified_diff(
            self.original.splitlines(True), self.active.splitlines(True),
            fromfile="a/" + ACTIVE + "/" + PROJECT,
            tofile="b/" + ACTIVE + "/" + PROJECT,
        ))
        self.assertEqual(patch, PATCH.read_text(encoding="latin-1"))


if __name__ == "__main__":
    unittest.main()
