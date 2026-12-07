"""Source-only guard for llvmgcc42-2118 Darwin 10 PPC64 multilib restoration."""
import difflib
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/llvmgcc42-2118"
RR="src/releases/10.6.8/llvmgcc42-2118"
P="gcc/config.gcc"
RELEASE_TREE="27ca0b6f5232f349777a1db57f99fc0e38cd834a"
ACTIVE_TREE="b4faf227fa75db78c8f1faea1aae4dd98031b49c"
RELEASE_BLOB="60c489740dc2cab78acd6a23365183eec48553e6"
ACTIVE_BLOB="1dbff06576c0471197fd021874af97dd2ff737f8"
PATCH=ROOT/"patches/llvmgcc42-2118-darwin10-ppc64-multilib.patch"
MANIFEST=ROOT/"patches/llvmgcc42-2118-darwin10-ppc64-multilib.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class LLVMGCC42Darwin10PPC64(unittest.TestCase):
    def test_exact_tree_and_blob_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),RELEASE_TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),ACTIVE_TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RELEASE_BLOB)
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+P),ACTIVE_BLOB)

    def test_only_config_gcc_changes(self):
        names=g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR).splitlines()
        self.assertEqual(names,[P])

    def test_exact_one_line_correction(self):
        r=(ROOT/RR/P).read_text(encoding="latin-1")
        a=(ROOT/AR/P).read_text(encoding="latin-1")
        old='\t  *-darwin1[0-9]*)\n\t    tm_file="${tm_file} rs6000/darwin8.h"'
        new='\t  *-darwin1[0-9]*)\n\t    tmake_file="${tmake_file} rs6000/t-darwin8"\n\t    tm_file="${tm_file} rs6000/darwin8.h"'
        self.assertIn(old,r)
        self.assertNotIn(new,r)
        expected=r.replace(old,new,1)
        self.assertEqual(a,expected)
        p="".join(difflib.unified_diff(
            r.splitlines(keepends=True),a.splitlines(keepends=True),
            fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
        self.assertEqual(PATCH.read_text(encoding="utf-8"),p)
        self.assertEqual(len([x for x in p.splitlines() if x.startswith("+") and not x.startswith("+++ ")]),1)

    def test_multilib_fragment_is_ppc64(self):
        s=(ROOT/AR/"gcc/config/rs6000/t-darwin8").read_text(encoding="latin-1")
        self.assertIn("MULTILIB_OPTIONS = m64",s)
        self.assertIn("MULTILIB_DIRNAMES = ppc64",s)

    def test_wrapper_still_selects_ppc_and_expects_ppc64_output(self):
        mk=(ROOT/AR/"GNUmakefile").read_text(encoding="latin-1")
        bg=(ROOT/AR/"build_gcc").read_text(encoding="latin-1")
        self.assertIn("RC_ARCHS := ppc i386",mk)
        self.assertIn("s/ppc/powerpc/",bg)
        self.assertIn("if [ $h = 'powerpc' ] ; then",bg)
        self.assertIn("$DEST_ROOT/lib/ppc64/libgomp.a",bg)
        self.assertIn("$DEST_ROOT/lib/ppc64/libgomp.spec",bg)

    def test_target_boundary_preserves_direct_powerpc64_case(self):
        s=(ROOT/AR/P).read_text(encoding="latin-1")
        ppc=s[s.index("powerpc-*-darwin*)"):s.index("powerpc64-*-darwin*)")]
        ppc64=s[s.index("powerpc64-*-darwin*)"):s.index("powerpc*-*-freebsd*)")]
        self.assertIn('*-darwin1[0-9]*)',ppc)
        self.assertEqual(ppc.count('tmake_file="${tmake_file} rs6000/t-darwin8"'),2)
        self.assertNotIn('tmake_file="${tmake_file} rs6000/t-darwin8"',ppc64)
        self.assertIn("omitting t-darwin8 to avoid building any multilibs",ppc64)

    def test_manifest_records_selective_mutation(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"restore-darwin10-powerpc-m64-multilib-fragment")
        self.assertEqual(m["changed_paths"],[P])
        self.assertTrue(m["architecture_review"]["build_wrapper_expects_ppc64_libgomp"])
        self.assertTrue(m["architecture_review"]["separate_powerpc64_target_remains_non_multilib"])

if __name__=="__main__":
    unittest.main()
