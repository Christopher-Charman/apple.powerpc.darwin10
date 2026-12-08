"""Static source audit for Apple's unchanged pyobjc-26 PowerPC path."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/pyobjc-26"
RR="src/releases/10.6.8/pyobjc-26"
TREE="831484b9d6ad1bd6b000d8dcb2317c4aea42e540"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class PyObjC26PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_apple_wrapper_propagates_powerpc_archflags(self):
        outer=(ROOT/AR/"GNUmakefile").read_text(encoding="latin-1")
        inner=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A))",outer)
        self.assertIn("RC_ARCHS='$(RC_ARCHS) -g'",outer)
        self.assertIn('ARCHFLAGS="$(RC_CFLAGS) -D_FORTIFY_SOURCE=0"',inner)

    def test_libffi_contains_ppc32_ppc64_and_big_endian_paths(self):
        setup=(ROOT/AR/"pyobjc/pyobjc-core/setup.py").read_text(encoding="latin-1")
        cfg=(ROOT/AR/"pyobjc/pyobjc-core/libffi-src/include/fficonfig.h").read_text(encoding="latin-1")
        ffi=(ROOT/AR/"pyobjc/pyobjc-core/libffi-src/include/ffi.h").read_text(encoding="latin-1")
        for path in (
          "libffi-src/powerpc/ppc-darwin.S",
          "libffi-src/powerpc/ppc-darwin_closure.S",
          "libffi-src/powerpc/ppc-ffi_darwin.c",
          "libffi-src/powerpc/ppc64-darwin_closure.S",
        ):
            self.assertIn(path,setup)
        self.assertIn("#elif defined(__ppc__)",cfg)
        self.assertIn("#elif defined(__ppc64__)",cfg)
        self.assertGreaterEqual(cfg.count("BYTEORDER 4321"),2)
        self.assertGreaterEqual(cfg.count("WORDS_BIGENDIAN 1"),2)
        self.assertIn("defined(__ppc__) || defined(__ppc64__)",ffi)
        self.assertIn("POWERPC_DARWIN",ffi)

    def test_objc_bridge_has_explicit_powerpc_abi_handling(self):
        libffi=(ROOT/AR/"pyobjc/pyobjc-core/Modules/objc/libffi_support.m").read_text(encoding="latin-1")
        objc=(ROOT/AR/"pyobjc/pyobjc-core/Modules/objc/objc_support.m").read_text(encoding="latin-1")
        self.assertIn("#ifdef __ppc64__",libffi)
        self.assertIn("#if defined(__ppc__)",libffi)
        self.assertIn("Passing floats to variadic functions on darwin/ppc",libffi)
        self.assertIn("On PowerPC short and char return values are returned",objc)

    def test_pinned_blobs_and_manifest(self):
        expected={
          "GNUmakefile":"36b49125c709c087cf089eae899c4d76913f7499",
          "Makefile":"0a25765d7f0882ef6c5ffef6e53c432daec0db8c",
          "pyobjc/pyobjc-core/setup.py":"460d97fab11132d0224f7212c4ddd8af623fd445",
          "pyobjc/pyobjc-core/libffi-src/include/fficonfig.h":"217249071dcf48672199140a17805c387d5ee05a",
          "pyobjc/pyobjc-core/libffi-src/include/ffi.h":"3d39064350e9d4dc918a7f99cdf6a72dfe5684c1",
          "pyobjc/pyobjc-core/Modules/objc/libffi_support.m":"6d973014aa86bb13ce9d06077017d5082df39668",
          "pyobjc/pyobjc-core/Modules/objc/objc_support.m":"57d742e264b4d2bb2cecd46b2dd63ade4cda8c32",
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)
        m=json.loads((ROOT/"patches/pyobjc-26-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["powerpc32_libffi"])
        self.assertTrue(m["architecture_review"]["powerpc64_libffi"])
        self.assertTrue(m["architecture_review"]["big_endian_config"])

if __name__=="__main__":
    unittest.main()
