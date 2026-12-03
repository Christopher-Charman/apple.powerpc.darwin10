"""Static guard for modemccl-25 Snow Leopard PPC32 project policy."""

import difflib
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/modemccl-25/modemccl.xcodeproj/project.pbxproj"
RELEASE = ROOT / "src/releases/10.6.8/modemccl-25/modemccl.xcodeproj/project.pbxproj"
PPP = ROOT / "src/powerpc/ppp-412.5/ppp.pbproj/project.pbxproj"
PATCH = ROOT / "patches/modemccl-25-ppc32-project.patch"
RELEASE_TREE = "f4235867227329590f33fa91a9024ddb7623edb6"
RELEASE_PROJECT_BLOB = "ad407f4f9539bcdaa89a211cb10dd241a2becc04"

PROJECT_CONFIGS = (
    ("0284172109E580260060E31A", "Development"),
    ("0284172209E580260060E31A", "Deployment"),
    ("0284172309E580260060E31A", "Default"),
)
TARGET_CONFIGS = (
    ("0284171D09E580260060E31A", "Development", "CCLEngine"),
    ("0284171E09E580260060E31A", "Deployment", "CCLEngine"),
    ("0284171F09E580260060E31A", "Default", "CCLEngine"),
    ("0CA08B230B6E78890041EB29", "Development", "ccl"),
    ("0CA08B240B6E78890041EB29", "Deployment", "ccl"),
    ("0CA08B250B6E78890041EB29", "Default", "ccl"),
)


def git_output(*args):
    return subprocess.check_output(["git"] + list(args), cwd=str(ROOT), universal_newlines=True).strip()


def block(source, ident, name):
    marker = "\t\t" + ident + " /* " + name + " */ = {"
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]


class ModemCCLPPC32ProjectTests(unittest.TestCase):
    def test_release_identity_and_exact_three_line_delta(self):
        self.assertEqual(git_output("rev-parse", "HEAD:src/releases/10.6.8/modemccl-25"), RELEASE_TREE)
        self.assertEqual(git_output("rev-parse", "HEAD:src/releases/10.6.8/modemccl-25/modemccl.xcodeproj/project.pbxproj"), RELEASE_PROJECT_BLOB)
        release = RELEASE.read_text(encoding="latin-1")
        active = ACTIVE.read_text(encoding="latin-1")
        expected = release
        old = "\t\t\t\tARCHS = (\n\t\t\t\t\ti386,\n\t\t\t\t\tx86_64,\n\t\t\t\t);"
        new = "\t\t\t\tARCHS = (\n\t\t\t\t\ti386,\n\t\t\t\t\tx86_64,\n\t\t\t\t\tppc,\n\t\t\t\t);"
        self.assertEqual(release.count(old), 3)
        self.assertEqual(release.count(new), 0)
        expected = expected.replace(old, new)
        self.assertEqual(active, expected)
        expected_patch = "".join(difflib.unified_diff(
            release.splitlines(keepends=True),
            active.splitlines(keepends=True),
            fromfile="a/src/powerpc/modemccl-25/modemccl.xcodeproj/project.pbxproj",
            tofile="b/src/powerpc/modemccl-25/modemccl.xcodeproj/project.pbxproj",
        ))
        self.assertEqual(PATCH.read_text(encoding="utf-8"), expected_patch)

    def test_all_project_configurations_restore_ppc_without_ppc64(self):
        project = ACTIVE.read_text(encoding="latin-1")
        for ident, name in PROJECT_CONFIGS:
            cfg = block(project, ident, name)
            self.assertIn("\n\t\t\t\t\ti386,", cfg)
            self.assertIn("\n\t\t\t\t\tx86_64,", cfg)
            self.assertIn("\n\t\t\t\t\tppc,", cfg)
            self.assertNotIn("ppc64", cfg)

    def test_cclengine_and_libccl_inherit_project_architecture(self):
        project = ACTIVE.read_text(encoding="latin-1")
        for ident, name, product in TARGET_CONFIGS:
            cfg = block(project, ident, name)
            self.assertIn("PRODUCT_NAME = " + product + ";", cfg)
            self.assertNotIn("ARCHS =", cfg)
            self.assertNotIn("VALID_ARCHS =", cfg)

    def test_pppserial_host_project_has_no_intel_only_architecture_override(self):
        ppp = PPP.read_text(encoding="latin-1")
        self.assertIn("PPPSerial.ppp", ppp)
        self.assertNotIn("ARCHS = i386;", ppp)
        self.assertNotIn('ARCHS = "i386 x86_64";', ppp)
        self.assertNotIn('VALID_ARCHS = "i386 x86_64";', ppp)


if __name__ == "__main__":
    unittest.main()
