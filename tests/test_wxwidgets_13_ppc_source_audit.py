"""Static source audit for Apple's unchanged wxWidgets-13 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/wxWidgets-13"
RR = "src/releases/10.6.8/wxWidgets-13"
TREE = "91f0c4e39d1bccd4496e9df3c90a8d191304a86c"
MANIFEST = ROOT / "patches/wxWidgets-13-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "wxWidgets"]
    if len(matches) != 1:
        raise AssertionError("expected one wxWidgets entry in " + version)
    return matches[0]["tag"]

class WxWidgets13PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), "")
        self.assertEqual(len(g("ls-tree", "-r", "HEAD:" + AR).splitlines()), 16)

    def test_pinned_wrapper_and_archive_blobs(self):
        expected = {
            "GNUmakefile": "d74904fb6ac2212c380d84a7f5eed77209dcbe86",
            "Makefile": "5104abe70ddd919fa009fe9587d4342265757e15",
            "Makefile.wxPython": "2f9e234e0fdef61afa2bfe10738cc02e8c108b17",
            "wxPython-src-2.8.8.1.tar.bz2": "fcbccdef44f7ddd28d1602f676c39f40fd687873",
            "fix/configure.ed": "5c2d1e3319a7b2536d6efc9073319c1bd6a8aee6",
            "fix/platform.h.ed": "604130e59d02ef17e78e2c6330062c3e71c185c1",
            "fix/setup.h.ed": "ebe6897e43c33c67a6841a43d6025edac17c0aef",
        }
        for path, sha in expected.items():
            self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + path), sha, path)

    def test_release_lineage(self):
        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.5.{n}"), "wxWidgets-11")
        self.assertEqual(release_tag("10.6"), "wxWidgets-13")
        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.6.{n}"), "wxWidgets-13")

    def test_wrapper_propagates_xbs_architecture_flags(self):
        make = (ROOT / AR / "Makefile").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/GNUSource.make", make)
        self.assertIn('OGLEnvironment += CFLAGS="$(CFLAGS)"', make)
        self.assertIn('OGLEnvironment += CCFLAGS="$(CXXFLAGS)" CXXFLAGS="$(CXXFLAGS) -DwxUSE_DEPRECATED=0"', make)
        self.assertIn('OGLEnvironment += LDFLAGS="$(LDFLAGS)"', make)
        self.assertIn('OGLEnvironment += CPPFLAGS="$(CPPFLAGS)"', make)
        self.assertNotIn("RC_ARCHS = i386", make)
        self.assertNotIn("RC_ARCHS = x86_64", make)

        py = (ROOT / AR / "Makefile.wxPython").read_text(encoding="latin-1")
        self.assertIn("ENV = ARCHFLAGS='$(RC_CFLAGS)'", py)
        self.assertIn("$(ENV) python setup.py build_ext $(OPTIONS)", py)
        self.assertIn("$(ENV) python setup.py install --home=$(EXTRAS) $(OPTIONS)", py)

    def test_apple_fixes_are_multiarchitecture_safe(self):
        setup = (ROOT / AR / "fix/setup.h.ed").read_text(encoding="latin-1")
        self.assertIn("#if defined(__ppc__) || defined(__ppc64__)", setup)
        self.assertIn("#define __POWERPC__ 1", setup)
        self.assertIn("#elif defined(__i386__) || defined(__x86_64__)", setup)
        self.assertIn("#ifdef __BIG_ENDIAN__", setup)
        self.assertIn("#ifdef __LP64__", setup)
        self.assertGreaterEqual(setup.count("#ifdef __LP64__"), 3)

        platform = (ROOT / AR / "fix/platform.h.ed").read_text(encoding="latin-1")
        self.assertIn("/defined(__ppc__)/s//& || defined(__ppc64__)/", platform)
        self.assertIn("/defined(__i386__)/s//& || defined(__x86_64__)/", platform)

        configure = (ROOT / AR / "fix/configure.ed").read_text(encoding="latin-1")
        self.assertIn(r"g/powerpc-\*-darwin\*/s//xxx-xxx-xxx/", configure)
        self.assertIn("DEPSMODE=disabled", configure)

        noarch = (ROOT / AR / "fix/no-arch.ed").read_text(encoding="latin-1")
        self.assertIn("-arch", noarch)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertTrue(m["architecture_review"]["ppc32_macro"])
        self.assertTrue(m["architecture_review"]["ppc64_macro"])
        self.assertTrue(m["architecture_review"]["big_endian_is_per_architecture"])
        self.assertTrue(m["architecture_review"]["pointer_and_long_width_are_lp64_conditional"])
        self.assertFalse(m["architecture_review"]["intel_only_selector"])

if __name__ == "__main__":
    unittest.main()
