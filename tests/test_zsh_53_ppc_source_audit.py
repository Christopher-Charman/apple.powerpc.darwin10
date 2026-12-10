"""Static source audit for Apple\'s unchanged zsh-53 PowerPC path."""
import hashlib
import json
import plistlib
import subprocess
import tarfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/zsh-53"
RR = "src/releases/10.6.8/zsh-53"
TREE = "b8e07e488ab78708a41886e2ac896474955b2c5f"
MANIFEST = ROOT / "patches/zsh-53-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"] + list(args), cwd=str(ROOT), universal_newlines=True).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "zsh"]
    if len(matches) != 1:
        raise AssertionError("expected one zsh entry in " + version)
    return matches[0]["tag"]

class Zsh53PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), "")
        self.assertEqual(len(g("ls-tree", "-r", "-t", "HEAD:" + AR).splitlines()), 1319)
        self.assertEqual(len(g("ls-tree", "-r", "HEAD:" + AR).splitlines()), 1250)

    def test_published_archive_and_plist(self):
        archive = ROOT / AR / "zsh-4.3.9.tar.bz2"
        self.assertEqual(g("rev-parse", "HEAD:" + AR + "/zsh-4.3.9.tar.bz2"), "7a647275f908c310948e2076cbf910e536f49ce2")
        self.assertEqual(hashlib.sha1(archive.read_bytes()).hexdigest(), "7c80e1ad6b311ee5877172a1a7e0161a9a60da70")
        plist = plistlib.loads((ROOT / AR / "zsh.plist").read_bytes())
        self.assertEqual(plist["OpenSourceVersion"], "4.3.9")
        self.assertEqual(plist["OpenSourceSHA1"], "7c80e1ad6b311ee5877172a1a7e0161a9a60da70")
        with tarfile.open(archive, "r:bz2") as tf:
            names = set(tf.getnames())
        self.assertIn("zsh-4.3.9/config.guess", names)
        self.assertIn("zsh-4.3.9/config.sub", names)
        self.assertIn("zsh-4.3.9/configure", names)

    def test_release_lineage(self):
        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.5.{n}"), "zsh-48")
        self.assertEqual(release_tag("10.6"), "zsh-53")
        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.6.{n}"), "zsh-53")

    def test_wrapper_preserves_xbs_architecture_route(self):
        make = (ROOT / AR / "Makefile").read_text()
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/GNUSource.make", make)
        self.assertNotIn("ARCHS = i386", make)
        self.assertNotIn("ARCHS = x86_64", make)
        self.assertNotIn("lipo -remove ppc", make)
        self.assertIn("$(STRIP) -x $(DSTROOT)/bin/zsh", make)

    def test_darwin_configuration_preserves_powerpc(self):
        guess = (ROOT / AR / "zsh/config.guess").read_text()
        self.assertIn("*:Darwin:*:*)", guess)
        self.assertIn("UNAME_PROCESSOR=powerpc", guess)
        self.assertIn("apple-darwin${UNAME_RELEASE}", guess)
        sub = (ROOT / AR / "zsh/config.sub").read_text()
        self.assertIn("powerpc | powerpc64", sub)
        self.assertIn("ppc64)", sub)
        self.assertIn("-darwin*", sub)
        configure = (ROOT / AR / "zsh/configure").read_text()
        self.assertIn("*darwin*)", configure)
        self.assertIn('DLLD="${DLLD=$CC}"', configure)
        self.assertIn("-bundle -flat_namespace -undefined suppress", configure)

    def test_apple_patch_set_is_cpu_neutral(self):
        patch_names = ["utmpx_ut_user.patch","no_strip.patch","arg_zero.patch","zsh-Doc.patch","svn-zsh-complete.patch","configure-traditional-cpp.patch","utils.c.patch","PR-6370391.patch","config.h.ed"]
        forbidden = ("__i386__", "__x86_64__", "__ppc__", "__ppc64__", "ARCHS =")
        for name in patch_names:
            data = (ROOT / AR / "patches" / name).read_text(errors="replace")
            for token in forbidden:
                self.assertNotIn(token, data, name + " contains " + token)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["apple_tag"]["tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["gnusource_xbs_architecture_route"])
        self.assertTrue(m["architecture_review"]["darwin_config_guess_preserves_powerpc"])
        self.assertTrue(m["architecture_review"]["config_sub_accepts_powerpc64"])
        self.assertFalse(m["architecture_review"]["intel_only_selector"])

if __name__ == "__main__":
    unittest.main()
