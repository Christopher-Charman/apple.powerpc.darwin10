"""Static source audit for Apple's unchanged ntfs-65.5 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/ntfs-65.5"
RR="src/releases/10.6.8/ntfs-65.5"
TREE="8e3b091e75255e0a7be61c651e781393505a2b1f"
PROJ="ntfs.xcodeproj/project.pbxproj"
ENDIAN="kext/ntfs_endian.h"
MANIFEST=ROOT/"patches/ntfs-65.5-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class NTFS655PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          PROJ:"1a288a34b22f2e1a303cb1650744e7ec0b36baa6",
          ENDIAN:"a87b57869fcfb9e4cbf8b8e924a371516fc793f8",
          "kext/ntfs_dir.c":"477aa8e7fdcf28f0bab9d699e1f4049aa913b184",
          "kext/ntfs_vfsops.c":"bf02598f15ea0f45fbf42f0e30dc5e74d5b0e372",
          "kext/ntfs_vnops.c":"56171af9abc8b7fbcd304a89ee2300707535b9c3",
        }
        for p,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)

    def test_project_explicitly_includes_ppc(self):
        p=(ROOT/AR/PROJ).read_text(encoding="latin-1")
        self.assertGreaterEqual(
            p.count('ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";'),2)
        self.assertGreaterEqual(
            p.count('ARCHS = "$(ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1)";'),2)
        for name in ("ntfs.kext","ntfs.util","ntfs.fs","mount_ntfs"):
            self.assertIn('PBXNativeTarget "'+name+'"',p)
        self.assertIn("GCC_MODEL_TUNING = G4;",p)

    def test_disk_endian_layer_is_explicit(self):
        e=(ROOT/AR/ENDIAN).read_text(encoding="latin-1")
        self.assertIn("OSSwapLittleToHostInt16",e)
        self.assertIn("OSSwapLittleToHostInt32",e)
        self.assertIn("OSSwapLittleToHostInt64",e)
        self.assertIn("OSSwapHostToLittleInt16",e)
        self.assertIn("OSSwapHostToLittleInt32",e)
        self.assertIn("OSSwapHostToLittleInt64",e)
        attr=(ROOT/AR/"kext/ntfs_attr.c").read_text(encoding="latin-1")
        self.assertIn("le32_to_cpu",attr)
        self.assertIn("cpu_to_le32",attr)
        self.assertIn("sle64_to_cpu",attr)
        self.assertIn("cpu_to_sle64",attr)

    def test_manifest_records_final_delta_as_architecture_neutral(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["upstream_commit_count"],1)
        self.assertEqual(len(m["upstream_changed_files"]),7)
        self.assertIn("ppc",m["architecture_review"]["project_archs"])
        self.assertTrue(m["architecture_review"]["explicit_little_endian_conversion_layer"])
        self.assertFalse(m["architecture_review"]["final_delta_changes_architecture_policy"])

if __name__=="__main__":
    unittest.main()
