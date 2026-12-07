"""Static source audit for Apple's unchanged msdosfs-168.2 PowerPC path."""
import json, subprocess, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/msdosfs-168.2"
RR="src/releases/10.6.8/msdosfs-168.2"
TREE="7c5f6e18fe3024c1b238d499b6c04b8d3b94db42"
PROJ="msdosfs.xcodeproj/project.pbxproj"
BPB="msdosfs.kextproj/msdosfs.kmodproj/bpb.h"
MANIFEST=ROOT/"patches/msdosfs-168.2-ppc-source-audit.json"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class MSDOSFS1682PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          PROJ:"dc51b7704585853427884f0c0b98ebc6e13c1cfa",
          BPB:"bd9757e0335ecac13957f9d99eb850cc96847462",
          "msdosfs.kextproj/msdosfs.kmodproj/msdosfs_vnops.c":"7e5de18fdef4f0a8f876e52daf755d24eaac4aae",
          "newfs_msdos.tproj/newfs_msdos.c":"9f75546d80308f5619c98209871580aaffccedd6",
        }
        for p,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)

    def test_project_explicitly_includes_ppc(self):
        s=(ROOT/AR/PROJ).read_text(encoding="latin-1")
        arch_blocks=[]
        marker="ARCHS = ("
        pos=0
        while True:
            pos=s.find(marker,pos)
            if pos < 0: break
            end=s.find(");",pos)
            arch_blocks.append(s[pos:end])
            pos=end+2
        self.assertEqual(len(arch_blocks),3)
        for b in arch_blocks:
            self.assertIn("ppc,",b)
            self.assertIn("i386,",b)
            self.assertIn("x86_64,",b)

    def test_big_endian_fat_accessors(self):
        s=(ROOT/AR/BPB).read_text(encoding="latin-1")
        self.assertIn("#include <machine/endian.h>",s)
        self.assertIn("#if (BYTE_ORDER == LITTLE_ENDIAN)",s)
        self.assertIn("#else",s)
        self.assertIn("#define getuint16(x)",s)
        self.assertIn("#define getuint32(x)",s)
        self.assertIn("#define putuint16(p, v)",s)
        self.assertIn("#define putuint32(p, v)",s)
        self.assertIn("((u_int8_t *)(x))[0]",s)
        self.assertIn("((u_int8_t *)(p))[3]",s)

    def test_manifest_records_reviewed_snow_delta(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["upstream_commit_count"],1)
        self.assertEqual(len(m["upstream_changed_files"]),5)
        self.assertEqual(m["architecture_review"]["project_archs"],["ppc","i386","x86_64"])
        self.assertTrue(m["architecture_review"]["big_endian_fat_accessors"])
        self.assertFalse(m["architecture_review"]["delta_removes_ppc"])

if __name__=="__main__":
    unittest.main()
